"""POSIX lifetime-guard prototype for a trusted worker in a dedicated session."""
import os
import select
import signal
import subprocess
import sys


def run(command, status_fd=None, ready_fd=None):
    # The caller supplies a private pipe as stdin and starts a new session.
    if os.getsid(0) != os.getpid() or os.getpgrp() != os.getpid():
        raise RuntimeError("dedicated session required")
    if os.read(0, 1) != b"G":
        return 125
    if status_fd is not None:
        os.set_blocking(status_fd, False)
    if not command:
        return 126
    try:
        worker = subprocess.Popen(command, stdin=subprocess.DEVNULL, close_fds=True)
    except FileNotFoundError:
        return 127
    except OSError:
        return 126
    if ready_fd is not None:
        # The controller owns a fresh pipe. Never wait for a reader to drain it.
        try:
            os.set_blocking(ready_fd, False)
            os.write(ready_fd, b"R")
        except OSError:
            os.killpg(0, signal.SIGKILL)
            raise
        finally:
            os.close(ready_fd)
    while True:
        ready, _, _ = select.select([0], [], [], 0.05)
        if ready:
            # Signal our own live group, never a stored numeric group ID.
            try:
                if status_fd is not None:
                    os.write(status_fd, b"ST")
            finally:
                os.killpg(0, signal.SIGKILL)
        status = worker.poll()
        if status is not None:
            code = status if status >= 0 else 128 - status
            if status_fd is None:
                return code
            # A dedicated empty pipe carries exactly one byte to the controller.
            # Even a closed reader must never prevent group cleanup.
            try:
                os.write(status_fd, bytes([code]))
            finally:
                os.killpg(0, signal.SIGKILL)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--status-fd', type=int)
    parser.add_argument('--ready-fd', type=int)
    parser.add_argument('command', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    sys.exit(run(command, args.status_fd, args.ready_fd))
