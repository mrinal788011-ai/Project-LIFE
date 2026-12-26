"""Finite deterministic retry checkpoint. The caller owns storage and explicitly advances it."""
from itertools import islice

if __package__:
    from .eden_social_trial import _trial_events
else:
    # Isolated script mode omits the trusted sibling module directory.
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from eden_social_trial import _trial_events


def advance(checkpoint, steps):
    """Rebuild at most 32 ticks of the seeded demo and return only newly requested events."""
    if type(checkpoint) is not dict or set(checkpoint) != {"schema", "seed", "next_tick"}:
        raise ValueError("invalid checkpoint fields")
    if checkpoint["schema"] != "eden.retry-two-bursts.v1":
        raise ValueError("unknown scenario")
    seed, start = checkpoint["seed"], checkpoint["next_tick"]
    if type(seed) is not int or not 0 <= seed < 2**32:
        raise ValueError("invalid seed")
    if type(start) is not int or not 0 <= start <= 32:
        raise ValueError("invalid checkpoint tick")
    if type(steps) is not int or not 0 <= steps <= 32 - start:
        raise ValueError("step budget exceeds scenario")
    stream = _trial_events(seed, "feedback-retry", 32, message_cost=30,
                           inverted_ticks=(8, 9, 10, 11, 24, 25, 26, 27))
    events = list(islice(stream, start, start + steps)) if steps else []
    return events, {**checkpoint, "next_tick": start + steps}

if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description="Render a finite retry checkpoint segment")
    parser.add_argument("seed", type=int)
    parser.add_argument("next_tick", type=int)
    parser.add_argument("steps", type=int)
    args = parser.parse_args()
    events, end = advance({"schema": "eden.retry-two-bursts.v1", "seed": args.seed,
                           "next_tick": args.next_tick}, args.steps)
    print(json.dumps({"events": events, "checkpoint": end}))
