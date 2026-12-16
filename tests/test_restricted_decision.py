"""Run the scripted EDEN receiver through the Linux restricted worker."""
import ctypes.util
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from life.eden_social_trial import trial
from life.restricted_decision import choose_cell
from life.supervisor import Supervisor


@unittest.skipUnless(sys.platform == "linux" and ctypes.util.find_library("seccomp"),
                     "requires Linux and libseccomp")
class RestrictedDecisionTest(unittest.TestCase):
    def test_scripted_actions_and_stop_latch(self):
        control = Supervisor()
        with self.assertRaises(RuntimeError):
            choose_cell(control, 0, "resource")
        control.reset()
        try:
            for event in trial(17, "honest", 8):
                claim = event["claim"]
                self.assertEqual(choose_cell(control, claim["cell"], claim["kind"]),
                                 event["action"])
        finally:
            control.emergency_stop()
        with self.assertRaises(RuntimeError):
            choose_cell(control, 1, "hazard")


if __name__ == "__main__":
    unittest.main()
