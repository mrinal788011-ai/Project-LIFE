"""POSIX lifetime-guard prototype for a trusted worker in a dedicated session."""
import os
import select
import signal
import subprocess
import sys


def run(command):
    # The caller supplies a private pipe as stdin and starts a new session.
    if os.getsid(0) != os.getpid() or os.getpgrp() != os.getpid():
        raise RuntimeError("dedicated session required")
    if os.read(0, 1) != b"G":
        return 125
    worker = subprocess.Popen(command, stdin=subprocess.DEVNULL, close_fds=True)
    while True:
        ready, _, _ = select.select([0], [], [], 0.05)
        if ready:
            # Signal our own live group, never a stored numeric group ID.
            os.killpg(0, signal.SIGKILL)
        status = worker.poll()
        if status is not None:
            return status if status >= 0 else 128 - status


if __name__ == "__main__":
    sys.exit(run(sys.argv[1:]))
