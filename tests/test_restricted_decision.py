"""Run the scripted EDEN receiver through the Linux restricted worker."""
import ctypes.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from life.eden_social_trial import trial
from life.restricted_decision import choose_cell, choose_cells
from life.supervisor import Supervisor


@unittest.skipUnless(sys.platform == "linux" and ctypes.util.find_library("seccomp"),
                     "requires Linux and libseccomp")
class RestrictedDecisionTest(unittest.TestCase):
    def test_bounded_batch(self):
        control = Supervisor()
        control.reset()
        try:
            for size in range(1, 7):
                events = trial(29, "honest", size)
                reports = [(e["claim"]["cell"], e["claim"]["kind"]) for e in events]
                self.assertEqual(choose_cells(control, reports), [e["action"] for e in events])
            for invalid in ([], [(0, "resource")] * 7, [(True, "hazard")]):
                with self.assertRaises(ValueError):
                    choose_cells(control, invalid)
        finally:
            control.emergency_stop()
        with self.assertRaises(RuntimeError):
            choose_cells(control, [(0, "hazard")] * 6)

    def test_stopped_decision_cannot_publish_after_replacement(self):
        control = Supervisor()
        control.reset()
        start = control.start

        def replace_before_accept(command):
            receipt = start(command)
            self.assertEqual(receipt[0].wait(timeout=2), 40)
            control.emergency_stop()
            control.reset()
            replacement, _ = start(command[:-2] + ["1", "resource"])
            self.assertEqual(replacement.wait(timeout=2), 41)
            return receipt

        try:
            with patch.object(control, "start", side_effect=replace_before_accept):
                with self.assertRaisesRegex(RuntimeError, "invalidated"):
                    choose_cell(control, 0, "resource")
            self.assertFalse(control.latched)
        finally:
            control.emergency_stop()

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
