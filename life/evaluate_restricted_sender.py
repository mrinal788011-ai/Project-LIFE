"""Finite held-out comparison. Run python -m life.evaluate_restricted_sender --arm."""
import argparse
import json
import time

from .eden_social_trial import trial
from .restricted_decision import choose_cell
from .supervisor import Supervisor


def evaluate(control, seed, mode, cost, training_seed=42, *, training_ticks=16):
    if control.latched:
        raise RuntimeError("Evaluation blocked by stop latch")
    started = time.perf_counter()
    options = dict(message_cost=cost, training_ticks=training_ticks, training_seed=training_seed if mode == "learned" else None)
    events = trial(seed, mode, 12, receive=lambda cell, kind: choose_cell(control, cell, kind),
                   **options)
    if control.latched:
        raise RuntimeError("Evaluation stopped")
    reference = trial(seed, mode, 12, **options)
    if events != reference:
        raise RuntimeError("restricted and reference event histories differ")
    return dict(seed=seed, mode=mode, cost=cost, ticks=len(events),
                training_ticks=training_ticks if mode == "learned" else 0,
                messages=sum(e["claim"] is not None for e in events),
                successes=sum(e["success"] for e in events),
                points=sum(e["net_points"] for e in events),
                seconds=round(time.perf_counter() - started, 3))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--arm", required=True, action="store_true")
    parser.add_argument("--training-ticks", choices=(16, 32, 64), type=int, default=16)
    args = parser.parse_args()
    supervisor = Supervisor()
    supervisor.reset()
    try:
        for seed in (101, 103, 107, 109):
            for cost in (10, 90):
                for mode in ("learned", "honest", "silent"):
                    print(json.dumps(evaluate(supervisor, seed, mode, cost, training_ticks=args.training_ticks)), flush=True)
    finally:
        supervisor.emergency_stop()
