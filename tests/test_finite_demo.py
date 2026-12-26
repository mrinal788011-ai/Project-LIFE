import json
from pathlib import Path
import subprocess
import sys
import unittest

from life.retry_checkpoint import advance


class FiniteDemo(unittest.TestCase):
    def invoke(self, *args):
        return subprocess.run([sys.executable, "-m", "life.finite_demo", *args],
                              cwd=Path(__file__).resolve().parents[1],
                              capture_output=True, timeout=10)

    def test_public_command_matches_reference(self):
        for seed, steps in [(1800, 32), (42, 1), (4294967295, 17)]:
            with self.subTest(seed=seed, steps=steps):
                run = self.invoke("--reset", "--seed", str(seed), "--steps", str(steps))
                self.assertEqual(run.returncode, 0, run.stderr)
                start = {"schema": "eden.retry-two-bursts.v1", "seed": seed, "next_tick": 0}
                events, end = advance(start, steps)
                expected = json.loads(json.dumps({"events": events, "checkpoint": end}))
                self.assertEqual(json.loads(run.stdout), expected)

    def test_invalid_requests_emit_no_record(self):
        for args in [(), ("--reset", "--seed", "-1"), ("--reset", "--steps", "33")]:
            with self.subTest(args=args):
                run = self.invoke(*args)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, b"")
