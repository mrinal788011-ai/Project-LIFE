"""Run one operator-authorized finite EDEN segment and print its validated events."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from .eden_social_trial import replay
from .retry_checkpoint_store import accept_supervised_segment, launch_segment, load, save
from .supervisor import Supervisor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", required=True,
                        help="explicitly reset the fresh supervisor for this run")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--resume-from", type=Path, metavar="CURSOR",
                        help="read the checkpoint object from an earlier demo result")
    source.add_argument("--seed", type=int, default=1800)
    parser.add_argument("--steps", type=int, choices=range(1, 33))
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--html", action="store_true",
                        help="render this verified segment as an offline HTML event table")
    output.add_argument("--checkpoint-only", action="store_true",
                        help="emit only the validated cursor for a later --resume-from run")
    args = parser.parse_args()
    if not 0 <= args.seed < 2**32:
        parser.error("seed must be an unsigned 32-bit integer")
    start = {"schema": "eden.retry-two-bursts.v1", "seed": args.seed, "next_tick": 0}
    if args.resume_from is not None:
        try:
            start = load(args.resume_from)
        except (OSError, ValueError) as error:
            parser.error(str(error))
    remaining = 32 - start["next_tick"]
    steps = remaining if args.steps is None else args.steps
    if not 1 <= steps <= remaining:
        parser.error("segment must fit the remaining trial")
    with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile() as capture:
        path = Path(directory) / "cursor.json"
        save(path, start)
        supervisor = Supervisor()
        supervisor.reset()
        try:
            receipt = launch_segment(supervisor, path, steps, stdout=capture)
            receipt[0].wait(timeout=5)
            capture.seek(0)
            end, record = accept_supervised_segment(
                supervisor, receipt, path, start, steps, capture, return_record=True)
        finally:
            shutdown = supervisor.emergency_stop()
        if shutdown["outcome"] not in {"already stopped", "terminated", "killed"}:
            raise RuntimeError("Worker shutdown unconfirmed")
        if args.checkpoint_only:
            sys.stdout.buffer.write(json.dumps(end).encode("ascii") + b"\n")
        else:
            if args.html:
                record = replay(json.loads(record)["events"]).encode("utf-8")
            sys.stdout.buffer.write(record)


if __name__ == "__main__":
    main()
