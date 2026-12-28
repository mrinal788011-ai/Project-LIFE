"""Measure operator stop latency while a trusted worker is starting."""
import platform
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from supervisor import Supervisor


def sample(delay):
    control = Supervisor()
    control.reset()
    launching = threading.Event()
    stop_requested = threading.Event()
    spawn = subprocess.Popen

    def delayed_spawn(*args, **kwargs):
        launching.set()
        if not stop_requested.wait(3):
            raise TimeoutError("No stop request")
        time.sleep(delay)
        return spawn(*args, **kwargs)

    try:
        with patch("supervisor.subprocess.Popen", delayed_spawn), ThreadPoolExecutor(1) as pool:
            launch = pool.submit(control.start, [sys.executable, "-c", "import time; time.sleep(5)"])
            if not launching.wait(3):
                raise TimeoutError("No launch request")
            start = time.perf_counter()
            stop_requested.set()
            record = control.emergency_stop()
            elapsed = time.perf_counter() - start
            try:
                launch.result()
            except OSError as error:
                expected = (str(error).startswith("Worker startup failed") if sys.platform == "win32"
                            else str(error) == "Worker startup canceled")
                if not expected:
                    raise
        if control.worker.poll() is None or not control.latched:
            raise RuntimeError("Stop was not confirmed")
        if record["outcome"] not in {"terminated", "killed", "already stopped"}:
            raise RuntimeError(f"Unconfirmed stop outcome: {record['outcome']}")
        # Outside the timed interval: verify the public launch path enforces the latch.
        try:
            control.start([sys.executable, "-c", "pass"])
        except RuntimeError as error:
            if str(error) != "Start blocked":
                raise
        else:
            raise RuntimeError("Launch accepted after emergency stop")
        return elapsed, record["seconds"]
    finally:
        stop_requested.set()
        control.emergency_stop()


if __name__ == "__main__":
    print(platform.system(), platform.python_version())
    for delay in (0, 0.025, 0.075):
        samples = [sample(delay) for _ in range(40)]
        caller = sorted(ms * 1000 for ms, _ in samples)
        audit = [ms * 1000 for _, ms in samples]
        print(f"delay={delay*1000:.0f}ms n=40 caller median={statistics.median(caller):.3f}ms "
              f"p95={caller[37]:.3f}ms max={max(caller):.3f}ms audit median={statistics.median(audit):.3f}ms")
