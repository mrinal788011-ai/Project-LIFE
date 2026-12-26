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


def practice_utility():
    """Score every post-transfer tick, including the cost of balanced practice."""
    def literal(cell, kind):
        return cell if kind == "resource" else 1 - cell

    def inverted(cell, kind):
        return 1 - literal(cell, kind)

    for train in (literal, inverted):
        for receive in (literal, inverted):
            for practice, retained in ((0, None), (32, 64), (32, 16), (32, 0)):
                points = messages = successes = 0
                for seed in range(1200, 1264):
                    events = trial(seed, "learned", 64, message_cost=30, training_seed=seed + 1000,
                                   training_ticks=64, training_receive=train, receive=receive,
                                   practice_ticks=practice, retained_training_ticks=retained)
                    points += sum(event["net_points"] for event in events)
                    successes += sum(event["success"] for event in events)
                    messages += sum(event["sent"] is not None for event in events)
                assert points == 100 * successes - 30 * messages
                yield dict(training=train.__name__, receiver=receive.__name__, practice=practice,
                           retained=retained, worlds=64, points=points, messages=messages)


def temporary_errors(repeated=False, world_ticks=False):
    """Hold the number of mistaken deliveries fixed and vary their spacing."""
    patterns = (("isolated", {8, 9, 16, 17}), ("clustered", {8, 9, 10, 11}))
    seeds = range(1400, 1464)
    if repeated:
        seeds = range(1800, 1864)
        first = set(range(8, 12))
        patterns = (("one-burst", first), ("two-bursts", first | set(range(24, 28))))
    for pattern, mistakes in patterns:
        for mode in ("feedback-stop", "feedback-retry", "cost-aware", "silent"):
            messages = points = 0
            for seed in seeds:
                deliveries = 0

                def receive(cell, kind):
                    nonlocal deliveries
                    literal = cell if kind == "resource" else 1 - cell
                    wrong = not world_ticks and deliveries in mistakes
                    deliveries += 1
                    return 1 - literal if wrong else literal

                events = trial(seed, mode, 64, message_cost=30, receive=receive,
                               inverted_ticks=mistakes if world_ticks else ())
                messages += deliveries
                points += sum(event["net_points"] for event in events)
            yield dict(pattern=pattern, mode=mode, worlds=64, messages=messages, points=points)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--paired", action="store_true", help="repeat the 64-world comparison")
    group.add_argument("--receivers", action="store_true", help="compare literal and inverted receivers")
    group.add_argument("--practice-utility", action="store_true", help="include practice in post-transfer scores")
    group.add_argument("--temporary-errors", action="store_true", help="compare isolated and clustered errors")
    group.add_argument("--repeated-errors", action="store_true", help="test a second delivery burst on new seeds")
    group.add_argument("--world-tick-errors", action="store_true", help="anchor repeated bursts to world time")
    args = parser.parse_args()
    if args.temporary_errors or args.repeated_errors or args.world_tick_errors:
        for row in temporary_errors(repeated=args.repeated_errors or args.world_tick_errors, world_ticks=args.world_tick_errors):
            print(json.dumps(row))
        raise SystemExit(0)
    if args.practice_utility:
        for row in practice_utility():
            print(json.dumps(row))
        raise SystemExit(0)
    if args.receivers:
        for row in receiver_comparison():
            print(json.dumps(row))
        raise SystemExit(0)
    if args.paired:
        print(json.dumps(paired_comparison()))
        raise SystemExit(0)
    for row in evaluate():
        print(json.dumps(row))
