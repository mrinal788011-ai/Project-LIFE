"""Measure explicit finite CLI resume at every interior boundary of a seeded trial."""
import argparse
import json
from pathlib import Path
import statistics
import subprocess
import sys
import tempfile
import time


def run_segment(*args):
    command = [sys.executable, "-m", "life.finite_demo", "--reset", *map(str, args)]
    result = subprocess.run(command, cwd=Path(__file__).resolve().parents[1],
                            capture_output=True, timeout=10, check=True)
    return json.loads(result.stdout)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=3108)
    seed = parser.parse_args().seed
    whole = run_segment("--seed", seed)
    if len(whole["events"]) != 32:
        raise ValueError("Expected a complete 32-tick reference")
    rows = []
    with tempfile.TemporaryDirectory() as directory:
        cursor = Path(directory) / "cursor.json"
        for split in range(1, 32):
            prefix = run_segment("--seed", seed, "--steps", split)
            if prefix["checkpoint"]["next_tick"] != split or prefix["events"] != whole["events"][:split]:
                raise ValueError(f"Prefix mismatch at tick {split}")
            cursor.write_text(json.dumps(prefix["checkpoint"]), encoding="utf-8")
            began = time.perf_counter()
            suffix = run_segment("--resume-from", cursor)
            elapsed = (time.perf_counter() - began) * 1000
            if suffix["events"] != whole["events"][split:] or suffix["checkpoint"] != whole["checkpoint"]:
                raise ValueError(f"Resume mismatch at tick {split}")
            rows.append({"split": split, "resume_ms": round(elapsed, 3)})
    times = [row["resume_ms"] for row in rows]
    print(json.dumps({"seed": seed, "verified_splits": len(rows),
                      "median_resume_ms": statistics.median(times),
                      "max_resume_ms": max(times), "runs": rows}, indent=2))


if __name__ == "__main__":
    main()
