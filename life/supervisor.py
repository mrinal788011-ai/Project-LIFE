"""External supervisor for a trusted single-process worker."""
import subprocess
import sys
from pathlib import Path
import threading
import time
from datetime import datetime, timezone

class Supervisor:
    def __init__(self):
        self._control = threading.Lock()
        self.worker = None
        self.latched = True  # Every supervisor lifetime requires an operator reset.
        self.audit = []

    def start(self, command):
        with self._control:
            if self.latched or (self.worker and self.worker.poll() is None):
                raise RuntimeError('Start blocked')
            if sys.platform == "win32":
                if self.worker is not None:
                    self.worker.stdin.close()
                owner = Path(__file__).with_name("windows_owner.py")
                if isinstance(command, str):
                    arguments = ["--supervised-string", command]
                else:
                    arguments = ["--supervised", *command]
                self.worker = subprocess.Popen([sys.executable, "-I", owner, *arguments],
                                               stdin=subprocess.PIPE, close_fds=True)
                try:
                    self.worker.stdin.write(b"G")
                    self.worker.stdin.flush()
                except OSError:
                    self.latched = True
                    self.worker.stdin.close()
                    raise
            else:
                self.worker = subprocess.Popen(command, stdin=subprocess.DEVNULL)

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
            self.latched = False

