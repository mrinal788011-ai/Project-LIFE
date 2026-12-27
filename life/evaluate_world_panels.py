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


def training_seed_panel(counterbalance=False):
    worlds = range(2400, 2432)
    silent = [score("silent", 10, worlds=(world,)) for world in worlds]
    honest = [score("honest", 10, worlds=(world,)) for world in worlds]
    print("training_seed,mean_net,worlds_above_silence,worlds_equal_honest")
    for seed in range(32):
        learned = [score("learned", 10, worlds=(world,), training_seed=seed, training_ticks=16,
                         counterbalance_training=counterbalance)
                   for world in worlds]
        print(seed, sum(learned) / len(worlds),
              sum(a > b for a, b in zip(learned, silent)),
              sum(a == b for a, b in zip(learned, honest)), sep=",")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--paired", action="store_true",
                        help="emit net scores on worlds 2400–2431 at ten points per message")
    modes.add_argument("--training-seeds", action="store_true",
                       help="compare 32 training seeds on the fixed paired evaluation worlds")
    modes.add_argument("--counterbalanced-seeds", action="store_true",
                       help="reverse practice order in alternate four-tick training blocks")
    args = parser.parse_args()
    if args.training_seeds or args.counterbalanced_seeds:
        training_seed_panel(args.counterbalanced_seeds)
        return
    if args.paired:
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
