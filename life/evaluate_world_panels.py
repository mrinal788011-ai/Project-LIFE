"""Compare the same frozen senders on two disjoint eight-world panels."""
import argparse

from .evaluate_training_budget import score


def paired_worlds():
    """Match each control to one frozen training configuration on each world."""
    print("world,learned,silent,honest,shuffled,resource_only")
    for world in range(2400, 2432):
        worlds = (world,)
        learned = score("learned", 10, worlds=worlds, training_seed=42, training_ticks=16)
        controls = [score(mode, 10, worlds=worlds)
                    for mode in ("silent", "honest", "shuffled", "resource-only")]
        print(world, learned, *controls, sep=",")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired", action="store_true",
                        help="emit net scores on worlds 2400–2431 at ten points per message")
    if parser.parse_args().paired:
        paired_worlds()
        return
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
