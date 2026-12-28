import os
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from unittest.mock import patch

from life import finite_demo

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

    def test_output_uses_bytes_checked_before_shutdown(self):
        accept = finite_demo.accept_supervised_segment

        def replace_capture(supervisor, receipt, path, start, steps, capture, **kwargs):
            result = accept(supervisor, receipt, path, start, steps, capture, **kwargs)
            capture.seek(0)
            capture.write(b"changed")
            capture.truncate()
            return result

        with patch.object(finite_demo, "accept_supervised_segment", replace_capture), \
                patch.object(sys, "argv", ["finite_demo", "--reset", "--steps", "1"]), \
                patch.object(sys, "stdout") as output:
            finite_demo.main()
            record = json.loads(output.buffer.write.call_args.args[0])
            self.assertEqual(record["checkpoint"]["next_tick"], 1)

    def test_invalid_requests_emit_no_record(self):
        for args in [(), ("--reset", "--seed", "-1"), ("--reset", "--steps", "33")]:
            with self.subTest(args=args):
                run = self.invoke(*args)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, b"")

    def test_unconfirmed_shutdown_withholds_record(self):
        stop = finite_demo.Supervisor.emergency_stop

        def unconfirmed(supervisor):
            return {**stop(supervisor), "outcome": "unconfirmed"}

        with patch.object(finite_demo.Supervisor, "emergency_stop", unconfirmed), \
                patch.object(sys, "argv", ["finite_demo", "--reset", "--steps", "1"]), \
                patch.object(sys, "stdout") as output:
            with self.assertRaisesRegex(RuntimeError, "shutdown unconfirmed"):
                finite_demo.main()
            output.buffer.write.assert_not_called()

    def test_launch_failure_calls_stop_and_withholds_record(self):
        control = finite_demo.Supervisor()
        with patch.object(finite_demo, "Supervisor", return_value=control), \
                patch.object(finite_demo, "launch_segment", side_effect=OSError("launch failed")), \
                patch.object(sys, "argv", ["finite_demo", "--reset"]), patch.object(sys, "stdout") as output:
            with self.assertRaisesRegex(OSError, "launch failed"):
                finite_demo.main()
            self.assertTrue(control.latched)
            self.assertEqual(len(control.audit), 1)
            output.buffer.write.assert_not_called()

    def test_resume_replays_only_remaining_ticks(self):
        first = self.invoke("--reset", "--steps", "11")
        self.assertEqual(first.returncode, 0, first.stderr)
        prefix = json.loads(first.stdout)
        with tempfile.TemporaryDirectory() as directory:
            cursor = Path(directory) / "cursor.json"
            original = json.dumps(prefix["checkpoint"]).encode()
            cursor.write_bytes(original)
            resumed = self.invoke("--reset", "--resume-from", str(cursor))
            self.assertEqual(resumed.returncode, 0, resumed.stderr)
            suffix = json.loads(resumed.stdout)
            whole = json.loads(self.invoke("--reset").stdout)
            self.assertEqual(prefix["events"] + suffix["events"], whole["events"])
            self.assertEqual(suffix["checkpoint"], whole["checkpoint"])
            self.assertEqual(cursor.read_bytes(), original)
            cursor.write_text(json.dumps(suffix["checkpoint"]))
            exhausted = self.invoke("--reset", "--resume-from", str(cursor))
            self.assertEqual((exhausted.returncode, exhausted.stdout), (2, b""))

    def test_checkpoint_stdout_is_directly_resumable(self):
        first = self.invoke("--reset", "--seed", "3110", "--steps", "7", "--checkpoint-only")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(json.loads(first.stdout), {
            "schema": "eden.retry-two-bursts.v1", "seed": 3110, "next_tick": 7})
        with tempfile.TemporaryDirectory() as directory:
            cursor = Path(directory) / "cursor.json"
            cursor.write_bytes(first.stdout)
            resumed = self.invoke("--reset", "--resume-from", str(cursor))
            self.assertEqual(resumed.returncode, 0, resumed.stderr)
            whole = json.loads(self.invoke("--reset", "--seed", "3110").stdout)
            self.assertEqual(json.loads(resumed.stdout), {
                "events": whole["events"][7:], "checkpoint": whole["checkpoint"]})

    def test_ambiguous_checkpoint_rejected_before_launch(self):
        with tempfile.TemporaryDirectory() as directory:
            cursor = Path(directory) / "cursor.json"
            cursor.write_bytes(b'{"schema":"eden.retry-two-bursts.v1","seed":0,"next_tick":2,"next_tick":3}')
            with patch.object(finite_demo, "Supervisor") as supervisor, \
                    patch.object(sys, "argv", ["finite_demo", "--reset", "--resume-from", str(cursor)]), \
                    patch.object(sys, "stderr"), patch.object(sys, "stdout") as output:
                with self.assertRaises(SystemExit) as error:
                    finite_demo.main()
                self.assertEqual(error.exception.code, 2)
                supervisor.assert_not_called()
                output.buffer.write.assert_not_called()

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires a POSIX FIFO")
    def test_resume_refuses_fifo_without_a_writer(self):
        with tempfile.TemporaryDirectory() as directory:
            cursor = Path(directory) / "cursor"
            os.mkfifo(cursor)
            result = self.invoke("--reset", "--resume-from", str(cursor))
            self.assertEqual((result.returncode, result.stdout), (2, b""))
            self.assertIn(b"regular file", result.stderr)

    def test_resumed_html_renders_only_verified_segment(self):
        from life.eden_social_trial import replay

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cursor.json"
            saved = self.invoke("--reset", "--steps", "12", "--checkpoint-only")
            self.assertEqual(saved.returncode, 0, saved.stderr)
            path.write_bytes(saved.stdout)
            args = ["--reset", "--resume-from", str(path), "--steps", "5"]
            rendered = self.invoke(*args, "--html")
            self.assertEqual(rendered.returncode, 0, rendered.stderr)
            events = json.loads(self.invoke(*args).stdout)["events"]
            self.assertEqual([e["tick"] for e in events], list(range(12, 17)))
            self.assertEqual(rendered.stdout.decode("utf-8"), replay(events))
