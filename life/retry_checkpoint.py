"""Finite deterministic retry checkpoint. The caller owns storage and explicitly advances it."""
from itertools import islice

from .eden_social_trial import _trial_events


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
