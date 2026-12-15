"""External supervisor for a trusted single-process worker."""
import subprocess
import tempfile
import sys
from pathlib import Path
import threading
import time
from datetime import datetime, timezone

class Supervisor:
    def __init__(self):
        self._control = threading.Lock()
        self._job = None
        self.worker = None
        self.latched = True  # Every supervisor lifetime requires an operator reset.
        self.audit = []

    def _finish_job(self):
        if self._job is not None:
            self._job.drain()
            self._job.close()
            self._job = None

    def start(self, command):
        receipt_dir = None
        with self._control:
            if self.latched or (self.worker and self.worker.poll() is None):
                raise RuntimeError('Start blocked')
            if sys.platform == "win32":
                if __package__:
                    from .windows_drain import DrainJob
                else:
                    from windows_drain import DrainJob
                self._finish_job()
                if self.worker is not None:
                    self.worker.stdin.close()
                owner = Path(__file__).with_name("windows_owner.py")
                if isinstance(command, str):
                    arguments = ["--supervised-string", command]
                else:
                    arguments = ["--supervised", *command]
                receipt_dir = tempfile.TemporaryDirectory(prefix="life-start-")
                receipt = Path(receipt_dir.name) / "started"
                try:
                    self.worker = subprocess.Popen([sys.executable, "-I", owner, "--outer-job",
                                                    str(receipt), *arguments],
                                                   stdin=subprocess.PIPE, close_fds=True)
                    launched = self.worker
                    self._job = launch_job = DrainJob(self.worker.pid)
                    self.worker.stdin.write(b"AG")
                    self.worker.stdin.flush()
                except OSError:
                    self.latched = True
                    receipt_dir.cleanup()
                    if self.worker and self.worker.stdin:
                        self.worker.stdin.close()
                    raise
            else:
                try:
                    self.worker = subprocess.Popen(command, stdin=subprocess.DEVNULL)
                except (OSError, ValueError, TypeError, IndexError):
                    self.latched = True
                    raise

        if receipt_dir is not None:
            # Wait outside the control lock so an emergency stop can interrupt startup.
            try:
                deadline = time.perf_counter() + 2
                while not receipt.is_file():
                    code = launched.poll()
                    if code is not None:
                        if receipt.is_file():
                            break
                        raise OSError(f"Worker startup failed (owner exit {code})")
                    if time.perf_counter() >= deadline:
                        raise TimeoutError("Worker launch acknowledgment timed out")
                    time.sleep(0.005)
                with self._control:
                    if self._job is not launch_job or self.latched:
                        raise OSError("Worker startup failed (launch canceled)")
            except OSError:
                with self._control:
                    if self._job is launch_job:
                        self.latched = True
                        launched.stdin.close()
                        self._finish_job()
                        launched.wait(timeout=1.5)
                raise
            finally:
                receipt_dir.cleanup()

    def emergency_stop(self):
        start = time.perf_counter()
        with self._control:
            self.latched = True
            outcome = 'already stopped'
            try:
                if self.worker and self.worker.poll() is None:
                    self.worker.terminate()
                    try:
                        self.worker.wait(timeout=.25)
                        outcome = 'terminated'
                    except subprocess.TimeoutExpired:
                        self.worker.kill()
                        self.worker.wait(timeout=1.5)
                        outcome = 'killed'
                outcome_before_drain = outcome
                outcome = "unconfirmed"
                self._finish_job()
                outcome = outcome_before_drain
            finally:
                if self.worker and self.worker.stdin and self.worker.poll() is not None:
                    self.worker.stdin.close()
                self.audit.append({'utc': datetime.now(timezone.utc).isoformat(),
                                   'outcome': outcome if not self.worker or self.worker.poll() is not None else 'unconfirmed',
                                   'seconds': time.perf_counter()-start})
            return self.audit[-1]

    def reset(self):
        with self._control:
            if self.worker and self.worker.poll() is None:
                raise RuntimeError('Worker still running')
            self._finish_job()
            self.latched = False

