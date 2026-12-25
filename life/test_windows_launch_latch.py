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
