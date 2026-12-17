"""Run python -m life.evaluate_training_budget for a paired finite CPU benchmark."""
from .eden_social_trial import trial


def score(mode, cost, *, worlds=range(200, 208), **options):
    return sum(e["net_points"] for world in worlds
               for e in trial(world, mode, 32, message_cost=cost, **options))


def main():
    for ticks in (16, 32, 64):
        gaps = []
        for cost in (30, 40, 50, 60, 70):
            baseline = max(score(mode, cost) for mode in ("honest", "silent"))
            for seed in range(8):
                points = score("learned", cost, training_seed=seed, training_ticks=ticks)
                gaps.append(points - baseline)
        print(ticks, "ticks:", sum(g < 0 for g in gaps), "below best script of", len(gaps),
              "| mean signed point difference:", sum(gaps) / len(gaps))


if __name__ == "__main__":
    main()
