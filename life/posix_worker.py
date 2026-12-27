"""Controller side of the dedicated POSIX owner protocol."""
import contextlib
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import threading


class OwnedWorker:
    def __init__(self, command, *, stdout=None):
        args = [command] if isinstance(command, (str, bytes, os.PathLike)) else list(command)
        if not args:
            raise ValueError("empty worker command")
        with contextlib.ExitStack() as cleanup:
            ready, ready_writer = os.pipe()
            cleanup.callback(os.close, ready_writer)
            self.ready = cleanup.enter_context(os.fdopen(ready, "rb", buffering=0))
            status, status_writer = os.pipe()
            cleanup.callback(os.close, status_writer)
            self.status = cleanup.enter_context(os.fdopen(status, "rb", buffering=0))
            owner = Path(__file__).with_name("posix_owner.py")
            self.process = subprocess.Popen(
                [sys.executable, "-I", owner, "--ready-fd", str(ready_writer),
                 "--status-fd", str(status_writer), "--", *args],
                stdin=subprocess.PIPE, bufsize=0, stdout=stdout, start_new_session=True,
                pass_fds=(ready_writer, status_writer))
            cleanup.pop_all()
        os.close(ready_writer)
        os.close(status_writer)
        self.stdin = self.process.stdin
        self.pid = self.process.pid
        self.exit_unconfirmed = False
        self.returncode = None
        self._lock = threading.Lock()

    def grant(self):
        try:
            if self.stdin.write(b"G") != 1:
                raise OSError("Worker launch grant was not delivered")
        except (OSError, ValueError):
            self.ready.close()
            self.stop()
            self.wait(timeout=1.5)
            raise

    def acknowledge(self):
        try:
            if not select.select([self.ready], [], [], 2)[0]:
                raise TimeoutError("worker startup timed out")
            if self.ready.read(1) != b"R":
                raise OSError("worker startup failed")
        finally:
            self.ready.close()

    def stop(self):
        self.stdin.close()

    def _result(self, code):
        if code is None:
            return None
        with self._lock:
            if self.returncode is None:
                report = self.status.read(2)
                self.status.close()
                self.stdin.close()
                worker_exit = len(report) == 1 and code == -signal.SIGKILL
                owner_stop = report == b"ST" and code == -signal.SIGKILL
                launch_refused = not report and code in (125, 126, 127)
                self.exit_unconfirmed = not (worker_exit or owner_stop or launch_refused)
                self.returncode = report[0] if worker_exit else code
            return self.returncode

    def wait(self, timeout=None):
        return self._result(self.process.wait(timeout=timeout))

    def poll(self):
        return self._result(self.process.poll())
