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
                from life.retry_checkpoint_store import accept_supervised_segment
                with tempfile.TemporaryFile() as output:
                    receipt = launch_segment(supervisor, path, 4, stdout=output)
                    self.assertEqual(receipt[0].wait(timeout=5), 0)
                    supervisor.emergency_stop()
                    supervisor.reset()
                    output.seek(0)
                    with self.assertRaisesRegex(RuntimeError, "invalidated"):
                        accept_supervised_segment(supervisor, receipt, path, state, 4, output)
                    self.assertEqual(path.read_bytes(), previous)
                with tempfile.TemporaryFile() as output:
                    receipt = launch_segment(supervisor, path, 4, stdout=output)
                    self.assertEqual(receipt[0].wait(timeout=5), 0)
                    output.seek(0)
                    accept_supervised_segment(supervisor, receipt, path, state, 4, output)
                self.assertEqual(load(path)["next_tick"], 20)
            finally:
                supervisor.emergency_stop()

    def test_accept_only_complete_matching_segment(self):
        import io
        from life import retry_checkpoint
        from life.retry_checkpoint_store import accept_segment

        start = {"schema": "eden.retry-two-bursts.v1", "seed": 1800, "next_tick": 16}
        child = subprocess.run([sys.executable, "-I", "-B", retry_checkpoint.__file__,
                                "1800", "16", "4"], capture_output=True, check=True, timeout=5)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cursor.json"
            save(path, start)
            previous = path.read_bytes()
            for record, status in ((child.stdout, 1), (child.stdout, None),
                                   (child.stdout[:-3], 0), (child.stdout + b"x", 0),
                                   (child.stdout.replace(b'"next_tick": 20', b'"next_tick": 21'), 0)):
                with self.assertRaises(ValueError):
                    accept_segment(path, start, 4, io.BytesIO(record), status)
                self.assertEqual(path.read_bytes(), previous)
            self.assertEqual(accept_segment(path, start, 4, io.BytesIO(child.stdout),
                                            child.returncode)["next_tick"], 20)
            with self.assertRaisesRegex(ValueError, "saved cursor changed"):
                accept_segment(path, start, 4, io.BytesIO(child.stdout), 0)
            self.assertEqual(load(path)["next_tick"], 20)

    def test_stop_during_validation_discards_staged_checkpoint(self):
        from life.retry_checkpoint_store import accept_supervised_segment

        start = {"schema": "eden.retry-two-bursts.v1", "seed": 1800, "next_tick": 16}
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile() as output:
            path = Path(directory) / "cursor.json"
            save(path, start)
            previous = path.read_bytes()
            supervisor = Supervisor()
            supervisor.reset()
            try:
                receipt = launch_segment(supervisor, path, 4, stdout=output)
                self.assertEqual(receipt[0].wait(timeout=5), 0)
                output.seek(0)

                class StopOnRead:
                    def read(self, limit):
                        record = output.read(limit)
                        supervisor.emergency_stop()
                        supervisor.reset()
                        return record

                with self.assertRaisesRegex(RuntimeError, "invalidated"):
                    accept_supervised_segment(supervisor, receipt, path, start, 4, StopOnRead())
                self.assertEqual(path.read_bytes(), previous)
                self.assertEqual(list(path.parent.iterdir()), [path])
                self.assertIs(supervisor.worker, receipt[0])
            finally:
                supervisor.emergency_stop()

    def test_stop_after_first_new_tick_preserves_cursor(self):
        import time
        from life.retry_checkpoint_store import accept_supervised_segment

        # Stretch one real tick boundary so even a slow controller can observe it.
        probe = """import sys, time
sys.path.insert(0, sys.argv[1])
import retry_checkpoint as trial
original = trial._trial_events
def observed(*args, **kwargs):
    for index, event in enumerate(original(*args, **kwargs)):
        if index == 16:
            print("first new tick", flush=True)
            time.sleep(10)
        yield event
trial._trial_events = observed
trial.advance({"schema": "eden.retry-two-bursts.v1", "seed": 1800, "next_tick": 16}, 4)
"""
        state = {"schema": "eden.retry-two-bursts.v1", "seed": 1800, "next_tick": 16}
        source = Path(__file__).resolve().parents[1] / "life"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cursor.json"
            capture = path.with_suffix(".out")
            save(path, state)
            previous = path.read_bytes()
            supervisor = Supervisor()
            supervisor.reset()
            with capture.open("wb") as output:
                try:
                    receipt = supervisor.start([sys.executable, "-I", "-B", "-c", probe,
                                                str(source)], stdout=output)
                    deadline = time.monotonic() + 5
                    while capture.stat().st_size == 0 and time.monotonic() < deadline:
                        time.sleep(0.01)
                    self.assertEqual(capture.read_bytes().strip(), b"first new tick")
                    self.assertIsNone(receipt[0].poll())
                    supervisor.emergency_stop()
                    self.assertIsNotNone(receipt[0].poll())
                    with capture.open("rb") as record, self.assertRaises(ValueError):
                        accept_supervised_segment(supervisor, receipt, path, state, 4, record)
                    with self.assertRaisesRegex(RuntimeError, "Start blocked"):
                        launch_segment(supervisor, path, 4)
                    self.assertEqual(path.read_bytes(), previous)
                    self.assertIs(supervisor.worker, receipt[0])
                finally:
                    supervisor.emergency_stop()
