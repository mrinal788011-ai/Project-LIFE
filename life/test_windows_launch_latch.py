"""Exercise pre-grant failures without requiring native process creation."""
import unittest
from unittest.mock import patch

from supervisor import Supervisor


class WindowsLaunchLatch(unittest.TestCase):
    def test_pregrant_failures_require_operator_reset(self):
        cases = [
            ("tempfile.TemporaryDirectory", OSError("receipt unavailable"), ["demo"]),
            ("subprocess.Popen", ValueError("invalid command"), ["bad\0command"]),
        ]
        for target, failure, command in cases:
            with self.subTest(target=target), patch("supervisor.sys.platform", "win32"):
                supervisor = Supervisor()
                supervisor.reset()
                with patch("supervisor." + target, side_effect=failure):
                    with self.assertRaises(type(failure)):
                        supervisor.start(command)
                with self.assertRaisesRegex(RuntimeError, "Start blocked"):
                    supervisor.start(["demo"])
                supervisor.reset()
                self.assertFalse(supervisor.latched)

    def test_incomplete_grant_drains_owned_job_before_returning(self):
        supervisor = Supervisor()
        supervisor.reset()
        with patch("supervisor.sys.platform", "win32"), patch("supervisor.subprocess.Popen") as launch, patch("windows_drain.DrainJob") as job:
            owner = launch.return_value
            owner.stdin.write.return_value = 1
            with self.assertRaisesRegex(OSError, "incomplete grant"):
                supervisor.start(["demo"])
            self.assertTrue(supervisor.latched)
            job.return_value.drain.assert_called_once_with()
            owner.wait.assert_called_once_with(timeout=1.5)
            self.assertIsNone(supervisor._job)
            with self.assertRaisesRegex(RuntimeError, "Start blocked"):
                supervisor.start(["demo"])
