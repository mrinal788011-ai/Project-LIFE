"""CPU-only finite reference benchmark. Run python -m life.evaluate_sender_costs."""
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
        yield dict(cost=cost, honest=honest, silent=silent, learned=scores,
                   below_best=sum(score < max(honest, silent) for score in scores))


if __name__ == "__main__":
    for row in evaluate():
        print(json.dumps(row))
