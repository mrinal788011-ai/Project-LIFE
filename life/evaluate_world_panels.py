"""Compare the same frozen senders on two disjoint eight-world panels."""
from .evaluate_training_budget import score


def main():
    print("first_world,cost,always_report,silent,below,tied,above,mean_deficit")
    for first in (200, 300):
        worlds = range(first, first + 8)
        for cost in (30, 40, 50, 60, 70):
            honest = score("honest", cost, worlds=worlds)
            silent = score("silent", cost, worlds=worlds)
            gaps = [max(honest, silent) - score("learned", cost, worlds=worlds,
                    training_seed=seed, training_ticks=64) for seed in range(8)]
            print(first, cost, honest, silent, sum(g > 0 for g in gaps),
                  gaps.count(0), sum(g < 0 for g in gaps), sum(gaps) / len(gaps), sep=",")


if __name__ == "__main__":
    main()
