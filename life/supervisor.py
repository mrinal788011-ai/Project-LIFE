"""External supervisor for a trusted single-process worker."""
import subprocess
import tempfile
import sys
from pathlib import Path
import threading
import time
from datetime import datetime, timezone

class Supervisor:
    AUDIT_CAPACITY = 1024

    def __init__(self):
        self._control = threading.Lock()
        self._epoch = 0
        self._job = None
        self.worker = None
        self.latched = True  # Every supervisor lifetime requires an operator reset.
        self.audit = []
        self.audit_evicted = 0

    def _finish_job(self):
        if self._job is not None:
            self._job.drain()
            self._job.close()
            self._job = None

    def _require_known_exit(self):
        if getattr(self.worker, "exit_unconfirmed", False):
            self.latched = True
            raise RuntimeError("Owner exit unconfirmed")

    def start(self, command, *, stdout=None):
        receipt_dir = None
        with self._control:
            if self.latched or (self.worker and self.worker.poll() is None):
                raise RuntimeError('Start blocked')
            self._require_known_exit()
            epoch = self._epoch
            if sys.platform == "win32":
                # Keep every pre-grant failure latched, including receipt setup.
                self.latched = True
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
                                                   stdin=subprocess.PIPE, stdout=stdout, close_fds=True)
                    launched = self.worker
                    self._job = launch_job = DrainJob(self.worker.pid)
                    if self.worker.stdin.write(b"AG") != 2:
                        raise OSError("Worker startup failed (incomplete grant)")
                    self.worker.stdin.flush()
                    self.latched = False
                except (OSError, ValueError, TypeError):
                    self.latched = True
                    receipt_dir.cleanup()
                    try:
                        if self.worker and self.worker.stdin:
                            self.worker.stdin.close()
                    finally:
                        if self._job is not None:
                            self._finish_job()
                            self.worker.wait(timeout=1.5)
                    raise
            else:
                try:
                    if __package__:
                        from .posix_worker import OwnedWorker
                    else:
                        from posix_worker import OwnedWorker
                    self.worker = launched = OwnedWorker(command) if stdout is None else OwnedWorker(command, stdout=stdout)
                    launched.grant()
                except (OSError, ValueError, TypeError, IndexError):
                    self.latched = True
                    raise

        if sys.platform != "win32":
            try:
                launched.acknowledge()
                with self._control:
                    if self.worker is not launched or self._epoch != epoch or self.latched:
                        raise OSError("Worker startup canceled")
            except OSError:
                with self._control:
                    if self.worker is launched and self._epoch == epoch:
                        self.latched = True
                        launched.stop()
                        launched.wait(timeout=1.5)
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

        return launched, epoch

    def commit_if_current(self, receipt, commit, *, expected_returncode=0):
        """Serialize only the final publication with stop and new launches."""
        worker, epoch = receipt
        with self._control:
            if self.latched or self._epoch != epoch or self.worker is not worker:
                raise RuntimeError("Segment launch invalidated")
            self._require_known_exit()
            if worker.poll() != expected_returncode:
                raise RuntimeError("Segment completion unconfirmed")
            self._require_known_exit()
            return commit()

    def emergency_stop(self, *, only_if_current=None):
        start = time.perf_counter()
        with self._control:
            if only_if_current is not None:
                worker, epoch = only_if_current
                if self.worker is not worker or self._epoch != epoch:
                    return
            self._epoch += 1
            self.latched = True
            outcome = 'unconfirmed'
            try:
                confirmed = 'already stopped'
                if self.worker and self.worker.poll() is None:
                    if sys.platform != "win32":
                        self.worker.stop()
                        self.worker.wait(timeout=1.5)
                        confirmed = 'terminated'
                    else:
                        self.worker.terminate()
                        try:
                            self.worker.wait(timeout=.25)
                            confirmed = 'terminated'
                        except subprocess.TimeoutExpired:
                            self.worker.kill()
                            self.worker.wait(timeout=1.5)
                            confirmed = 'killed'
                self._finish_job()
                if self.worker and self.worker.stdin:
                    self.worker.stdin.close()
                outcome = 'unconfirmed' if getattr(self.worker, 'exit_unconfirmed', False) else confirmed
            finally:
                if len(self.audit) >= self.AUDIT_CAPACITY:
                    del self.audit[0]
                    self.audit_evicted += 1
                self.audit.append({'sequence': self.audit_evicted + len(self.audit) + 1,
                                   'utc': datetime.now(timezone.utc).isoformat(),
                                   'outcome': outcome,
                                   'seconds': time.perf_counter()-start})
            return self.audit[-1]

    def reset(self):
        with self._control:
            was_latched = self.latched
            self.latched = True
            try:
                running = self.worker is not None and self.worker.poll() is None
            except BaseException:
                self._epoch += 1
                raise
            if running:
                self.latched = was_latched
                raise RuntimeError('Worker still running')
            self._epoch += 1
            self._finish_job()
            self._require_known_exit()
            self.latched = False
