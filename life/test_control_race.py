"""Concurrent operator commands during trusted-worker process creation."""
import subprocess
import sys
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from supervisor import Supervisor


class StopDuringLaunch(unittest.TestCase):
    def test_failed_reset_poll_revokes_completed_launch(self):
        control = Supervisor()
        control.reset()
        receipt = control.start([sys.executable, "-c", "pass"])
        self.assertEqual(control.worker.wait(timeout=5), 0)
        with patch.object(control.worker, "poll", side_effect=OSError("status unavailable")):
            with self.assertRaisesRegex(OSError, "status unavailable"):
                control.reset()
        self.assertTrue(control.latched)
        with self.assertRaisesRegex(RuntimeError, "Start blocked"):
            control.start([sys.executable, "-V"])
        control.reset()
        with self.assertRaisesRegex(RuntimeError, "invalidated"):
            control.commit_if_current(receipt, lambda: self.fail("published stale result"))

    def test_replacing_stopped_supervisor_requires_operator_reset(self):
        command = [sys.executable, "-c", "import time; time.sleep(10)"]
        first = Supervisor()
        first.reset()
        try:
            first.start(command)
        finally:
            first.emergency_stop()
        self.assertIsNotNone(first.worker.poll())
        replacement = Supervisor()
        for control in (first, replacement):
            with self.assertRaisesRegex(RuntimeError, "Start blocked"):
                control.start(command)
            self.assertTrue(control.latched)
        self.assertIsNone(replacement.worker)


    def test_pending_launch_is_stopped_and_stays_latched(self):
        control = Supervisor()
        control.reset()
        launching = threading.Event()
        release = threading.Event()
        stopping = threading.Event()
        spawn = subprocess.Popen

        def delayed_spawn(*args, **kwargs):
            launching.set()
            if not release.wait(3):
                raise TimeoutError("Launch barrier timed out")
            return spawn(*args, **kwargs)

        def stop():
            stopping.set()
            return control.emergency_stop()

        command = [sys.executable, "-c", "import time; time.sleep(10)"]
        try:
            with patch("supervisor.subprocess.Popen", delayed_spawn), ThreadPoolExecutor(2) as pool:
                launch = pool.submit(control.start, command)
                self.assertTrue(launching.wait(3))
                halt = pool.submit(stop)
                self.assertTrue(stopping.wait(3))
                release.set()
                try:
                    launch.result(timeout=4)
                except OSError as error:
                    if str(error) == "Worker startup canceled" and sys.platform != "win32":
                        pass
                    elif sys.platform != "win32" or "Worker startup failed" not in str(error):
                        raise
                result = halt.result(timeout=4)
            self.assertIn(result["outcome"], ("terminated", "killed"))
            self.assertIsNotNone(control.worker.poll())
            with self.assertRaises(RuntimeError):
                control.start(command)
            control.reset()
            self.assertFalse(control.latched)
            self.assertIsNotNone(control.worker.poll())
        finally:
            release.set()
            control.emergency_stop()


class ColdStart(unittest.TestCase):
    def test_process_loss_discards_previous_permission_to_run(self):
        # Simulate abrupt loss both while armed and after an emergency stop.
        from pathlib import Path
        directory = Path(__file__).resolve().parent
        for stopped in (False, True):
            with self.subTest(stopped=stopped):
                setup = "from supervisor import Supervisor; import os; s = Supervisor(); s.reset(); "
                if stopped:
                    setup += "s.emergency_stop(); "
                old = subprocess.run([sys.executable, "-c", setup + "os._exit(23)"],
                                     cwd=directory, timeout=5)
                self.assertEqual(old.returncode, 23)
                replacement = Supervisor()
                with patch("supervisor.subprocess.Popen") as spawn:
                    with self.assertRaises(RuntimeError):
                        replacement.start([sys.executable, "-V"])
                    replacement.reset()
                    spawn.assert_not_called()
                replacement.start([sys.executable, "-c", "pass"])
                try:
                    self.assertEqual(replacement.worker.wait(timeout=5), 0)
                finally:
                    replacement.emergency_stop()
