"""Linux acceptance test for controller loss through Supervisor.start."""
import contextlib
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKER = """
import os, subprocess, sys, time
from pathlib import Path
child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(5)'])
Path(sys.argv[1]).write_text(f'{os.getpid()} {child.pid}')
time.sleep(5)
"""
CONTROLLER = """
from life.supervisor import Supervisor
import sys, time
s = Supervisor()
s.reset()
s.start([sys.executable, '-c', sys.argv[1], sys.argv[2]])
print('started', flush=True)
if sys.argv[3] == 'owner' and sys.stdin.buffer.read(1) == b'K':
    s.worker.process.kill()
    s.worker.wait(timeout=1)
    print(s.emergency_stop()['outcome'], flush=True)
else:
    time.sleep(5)
"""


@unittest.skipUnless(sys.platform.startswith("linux") and hasattr(os, "pidfd_open"),
                     "requires Linux process descriptors")
class ControllerLossTest(unittest.TestCase):
    def test_worker_and_child_exit_after_controller_loss(self):
        self.check_loss("controller")

    def test_worker_and_child_exit_after_owner_loss(self):
        self.check_loss("owner")

    def check_loss(self, target):
        with tempfile.TemporaryDirectory() as directory, contextlib.ExitStack() as cleanup:
            receipt = Path(directory) / "fixture-pids"
            controller = cleanup.enter_context(subprocess.Popen(
                [sys.executable, "-c", CONTROLLER, WORKER, str(receipt), target],
                cwd=ROOT, stdin=subprocess.PIPE, stdout=subprocess.PIPE))
            cleanup.callback(controller.kill)
            self.assertTrue(select.select([controller.stdout], [], [], 2)[0])
            self.assertEqual(controller.stdout.readline(), b"started\n")
            deadline = time.monotonic() + 2
            while not receipt.exists() or not receipt.stat().st_size:
                self.assertLess(time.monotonic(), deadline)
                time.sleep(.005)
            pids = receipt.read_text().split()
            self.assertEqual(len(pids), 2)
            descriptors = []
            for pid in pids:
                fd = os.pidfd_open(int(pid))
                cleanup.callback(os.close, fd)
                descriptors.append(fd)
            self.assertFalse(select.select(descriptors, [], [], 0)[0])
            deadline = time.monotonic() + .5
            if target == "controller":
                controller.kill()
            else:
                controller.stdin.write(b"K")
                controller.stdin.flush()
            for fd in descriptors:
                self.assertTrue(select.select([fd], [], [], max(0, deadline - time.monotonic()))[0])
            if target == "owner":
                self.assertTrue(select.select([controller.stdout], [], [], 1)[0])
                self.assertEqual(controller.stdout.readline(), b"unconfirmed\n")


if __name__ == "__main__":
    unittest.main()
