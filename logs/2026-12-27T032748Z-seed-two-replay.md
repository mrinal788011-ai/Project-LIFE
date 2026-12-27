# Reproduce the seed 2 silent policy in offline replay

2026-12-27 03:27:48 UTC. The trial CLI now accepts `--counterbalance-training` in learned mode. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/319daa0570bec73eb39af425b5b18e44a697f0d4).

Executed the JSON CLI for seed 2 training and world 2400 evaluation with cost 10, with and without the flag. For each sender, summed the first 16 training ticks by action and checked the totals against every evaluation event. All four sender/schedule comparisons passed. Under default ordering Adam and Eve each scored 300 silent and 360 sending and sent 16/16 evaluation messages. Under alternate ordering both scored 400 silent and 360 sending and sent 0/16. Each sender's four silent training choices succeeded by chance on this seed. The replay reproduces the prior benchmark failure. Keep the default. Reproduce evaluation with `python life/eden_social_trial.py --mode learned --seed 2400 --training-seed 2 --message-cost 10 --counterbalance-training`.

Next compare estimates across held-out worlds within the same training budget. Native Windows outbound isolation remains open before persistent release. [Windows verification record](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/51997283905/job/160769022741).
