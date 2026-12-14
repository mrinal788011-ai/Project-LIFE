"""Concurrent operator commands during trusted-worker process creation."""
import subprocess
import sys
import threading
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from supervisor import Supervisor


class StopDuringLaunch(unittest.TestCase):
    def test_pending_launch_is_stopped_and_stays_latched(self):
        control = Supervisor()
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
                launch.result(timeout=4)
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
