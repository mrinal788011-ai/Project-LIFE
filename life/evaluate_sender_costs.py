"""CPU-only finite reference benchmark. Run python -m life.evaluate_sender_costs."""
import argparse
import json

from .eden_social_trial import trial


def pooled_score(mode, cost, training_seed=None):
    return sum(event["net_points"]
               for seed in range(110, 118)
               for event in trial(seed, mode, 32, message_cost=cost, training_seed=training_seed))


def evaluate():
    for cost in (30, 40, 50, 60, 70):
        honest = pooled_score("honest", cost)
        silent = pooled_score("silent", cost)
        scores = [pooled_score("learned", cost, seed) for seed in range(8)]
        yield dict(cost=cost, honest=honest, silent=silent, cost_aware=pooled_score("cost-aware", cost), learned=scores,
                   below_best=sum(score < max(honest, silent) for score in scores))


def paired_comparison():
    """Repeat the fixed 64-world, 50-point comparison with matched world seeds."""
    totals = dict.fromkeys(("learned", "honest", "silent", "resource-only"), 0)
    comparisons = {mode: dict(win=0, tie=0, loss=0) for mode in totals if mode != "learned"}
    for seed in range(300, 364):
        scores = {}
        for mode in totals:
            training = {"training_seed": seed + 1000, "training_ticks": 64} if mode == "learned" else {}
            events = trial(seed, mode, 32, message_cost=50, **training)
            scores[mode] = sum(event["net_points"] for event in events)
            totals[mode] += scores[mode]
        for mode, counts in comparisons.items():
            difference = scores["learned"] - scores[mode]
            outcome = "win" if difference > 0 else "loss" if difference < 0 else "tie"
            counts[outcome] += 1
    return dict(worlds=64, cost=50, totals=totals, learned_vs=comparisons)


def receiver_comparison():
    """Compare held-out sender decisions under two fixed message interpretations."""
    def inverted(cell, kind):
        return 1 - cell if kind == "resource" else cell

    for receiver, interpret in (("literal", None), ("inverted", inverted)):
        for mode in ("learned", "cost-aware", "silent"):
            points = messages = successes = 0
            for seed in range(900, 964):
                training = seed + 1000 if mode == "learned" else None
                events = trial(seed, mode, 32, message_cost=30, receive=interpret,
                               training_seed=training, training_ticks=64)
                points += sum(event["net_points"] for event in events)
                messages += sum(event["sent"] is not None for event in events)
                successes += sum(event["success"] for event in events)
            yield dict(receiver=receiver, mode=mode, worlds=64, cost=30,
                       points=points, messages=messages, successes=successes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--paired", action="store_true", help="repeat the 64-world comparison")
    group.add_argument("--receivers", action="store_true", help="compare literal and inverted receivers")
    args = parser.parse_args()
    if args.receivers:
        for row in receiver_comparison():
            print(json.dumps(row))
        raise SystemExit(0)
    if args.paired:
        print(json.dumps(paired_comparison()))
        raise SystemExit(0)
    for row in evaluate():
        print(json.dumps(row))
