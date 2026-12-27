"""Run one operator-authorized finite EDEN segment and print its validated events."""
import argparse
from pathlib import Path
import sys
import tempfile

from .retry_checkpoint_store import accept_supervised_segment, launch_segment, save
from .supervisor import Supervisor


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reset", action="store_true", required=True,
                        help="explicitly reset the fresh supervisor for this run")
    parser.add_argument("--seed", type=int, default=1800)
    parser.add_argument("--steps", type=int, choices=range(1, 33), default=32)
    args = parser.parse_args()
    if not 0 <= args.seed < 2**32:
        parser.error("seed must be an unsigned 32-bit integer")
    start = {"schema": "eden.retry-two-bursts.v1", "seed": args.seed, "next_tick": 0}
    with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryFile() as capture:
        path = Path(directory) / "cursor.json"
        save(path, start)
        supervisor = Supervisor()
        supervisor.reset()
        try:
            receipt = launch_segment(supervisor, path, args.steps, stdout=capture)
            receipt[0].wait(timeout=5)
            capture.seek(0)
            accept_supervised_segment(supervisor, receipt, path, start, args.steps, capture)
        finally:
            shutdown = supervisor.emergency_stop()
        if shutdown["outcome"] not in {"already stopped", "terminated", "killed"}:
            raise RuntimeError("Worker shutdown unconfirmed")
        capture.seek(0)
        sys.stdout.buffer.write(capture.read())


if __name__ == "__main__":
    main()
