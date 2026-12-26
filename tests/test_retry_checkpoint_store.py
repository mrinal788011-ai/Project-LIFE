import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from life.retry_checkpoint import advance
from life.retry_checkpoint_store import load, save, launch_segment


from life.supervisor import Supervisor


class CheckpointStorage(unittest.TestCase):
    def test_interrupted_writer_and_fresh_reader(self):
        state = {"schema": "eden.retry-two-bursts.v1", "seed": 1800, "next_tick": 16}
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cursor.json"
            save(path, state)
            previous = path.read_bytes()
            crash = """import os, sys
from unittest.mock import patch
from life.retry_checkpoint_store import load, save
path = sys.argv[1]
with patch('os.replace', side_effect=lambda *args: os._exit(77)):
    save(path, {**load(path), 'next_tick': 22})
"""
            def run(script):
                return subprocess.run([sys.executable, "-c", script, str(path)], cwd=root,
                                      capture_output=True, text=True, timeout=5)
            self.assertEqual(run(crash).returncode, 77)
            self.assertEqual(path.read_bytes(), previous)
            reader = """import json, sys
from life.retry_checkpoint import advance
from life.retry_checkpoint_store import load
print(json.dumps(advance(load(sys.argv[1]), 16)))
"""
            resumed = run(reader)
            self.assertEqual(resumed.returncode, 0, resumed.stderr)
            reference, end = advance({**state, "next_tick": 0}, 32)
            self.assertEqual(json.loads(resumed.stdout), json.loads(json.dumps([reference[16:], end])))
            save(path, end)
            self.assertEqual(load(path), end)

    def test_checkpoint_load_after_emergency_stop_requires_manual_reset(self):
        state = {"schema": "eden.retry-two-bursts.v1", "seed": 1800, "next_tick": 16}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cursor.json"
            save(path, state)
            supervisor = Supervisor()
            supervisor.reset()
            try:
                supervisor.start([sys.executable, "-I", "-c", "import time; time.sleep(8)"])
                stopped = supervisor.worker
                supervisor.emergency_stop()
                self.assertIsNotNone(stopped.poll())
                self.assertEqual(load(path), state)
                previous = path.read_bytes()
                with self.assertRaisesRegex(RuntimeError, "Start blocked"):
                    launch_segment(supervisor, path, 4)
                self.assertIs(supervisor.worker, stopped)
                self.assertEqual(path.read_bytes(), previous)
                supervisor.reset()
                self.assertIs(supervisor.worker, stopped)
                launch_segment(supervisor, path, 4)
                self.assertEqual(supervisor.worker.wait(timeout=5), 0)
            finally:
                supervisor.emergency_stop()
