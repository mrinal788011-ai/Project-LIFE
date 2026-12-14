"""External supervisor for a trusted single-process worker."""
import subprocess
import time
from datetime import datetime, timezone

class Supervisor:
    def __init__(self):
        self.worker = None
        self.latched = False
        self.audit = []

    def start(self, command):
        if self.latched or (self.worker and self.worker.poll() is None):
            raise RuntimeError('Start blocked')
        self.worker = subprocess.Popen(command, stdin=subprocess.DEVNULL)

    def emergency_stop(self):
        self.latched = True
        start = time.monotonic()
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
            self.audit.append({'utc': datetime.now(timezone.utc).isoformat(),
                               'outcome': outcome if not self.worker or self.worker.poll() is not None else 'unconfirmed',
                               'seconds': time.monotonic()-start})
        return self.audit[-1]

    def reset(self):
        if self.worker and self.worker.poll() is None:
            raise RuntimeError('Worker still running')
        self.latched = False
