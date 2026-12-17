"""Inspect frozen reporting decisions at the 50-point message cost."""
from .eden_social_trial import trial


def main():
    print("training_seed,first_world,adam_reports,eve_reports,points")
    for seed in range(8, 24):
        for first in (200, 300):
            reports = {"Adam": 0, "Eve": 0}
            points = 0
            for world in range(first, first + 8):
                for event in trial(world, "learned", 32, message_cost=50,
                                   training_seed=seed, training_ticks=64):
                    reports[event["sender"]] += int(event["sent"] is not None)
                    points += event["net_points"]
            print(seed, first, reports["Adam"], reports["Eve"], points, sep=",")


if __name__ == "__main__":
    main()
