"""Measure end-to-end latency of explicit finite CLI runs on eight fixed seeds."""
import hashlib
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import time

from .retry_checkpoint import advance


def main():
    rows = []
    for seed in range(3100, 3108):
        start = {"schema": "eden.retry-two-bursts.v1", "seed": seed, "next_tick": 0}
        events, checkpoint = advance(start, 32)
        expected = json.loads(json.dumps({"events": events, "checkpoint": checkpoint}))
        command = [sys.executable, "-m", "life.finite_demo", "--reset", "--seed", str(seed)]
        began = time.perf_counter()
        run = subprocess.run(command, cwd=Path(__file__).resolve().parents[1],
                             capture_output=True, check=True, timeout=10)
        elapsed = (time.perf_counter() - began) * 1000
        if json.loads(run.stdout) != expected:
            raise ValueError(f"Reference mismatch on seed {seed}")
        rows.append({"seed": seed, "milliseconds": round(elapsed, 3),
                     "bytes": len(run.stdout), "sha256": hashlib.sha256(run.stdout).hexdigest()})
    times = [row["milliseconds"] for row in rows]
    print(json.dumps({"platform": platform.system(), "python": platform.python_version(),
                      "ticks_per_run": 32, "median_ms": statistics.median(times),
                      "max_ms": max(times), "runs": rows}, indent=2))


if __name__ == "__main__":
    main()
