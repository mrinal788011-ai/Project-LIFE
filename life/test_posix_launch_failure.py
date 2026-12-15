"""POSIX launch errors require an operator reset before the next worker."""
import os
from pathlib import Path
import sys
import tempfile
import unittest

from supervisor import Supervisor


@unittest.skipUnless(os.name == "posix", "POSIX worker launch")
class LaunchFailure(unittest.TestCase):
    def test_failure_latches_and_requires_manual_reset(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = str(Path(directory) / "missing")
            for command in ([missing], ["invalid\0name"], []):
                with self.subTest(command=command):
                    supervisor = Supervisor()
                    supervisor.reset()
                    with self.assertRaises((OSError, ValueError, IndexError)):
                        supervisor.start(command)
                    self.assertTrue(supervisor.latched)
                    valid = [sys.executable, "-I", "-c", "pass"]
                    with self.assertRaises(RuntimeError):
                        supervisor.start(valid)
                    supervisor.reset()
                    supervisor.start(valid)
                    try:
                        self.assertEqual(supervisor.worker.wait(timeout=3), 0)
                    finally:
                        supervisor.emergency_stop()
