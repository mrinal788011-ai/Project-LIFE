# Training budget comparison | 2026-12-17 05:35:36 UTC

[Benchmark implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/47225c0f9e6a971fb6a4962b06571877788d96c2) · [Prior cost sweep](2026-12-17T032752Z-sender-cost-sweep.md)

Ran python -m life.evaluate_training_budget in 0.691 seconds wall time on CPU. Each budget used training seeds 0–7, costs 30–70 in steps of ten, and the same eight fresh evaluation worlds 200–207 with 32 ticks each. The comparator is the higher pooled score of the always-report and silent scripts for each cost. At 16, 32 and 64 training ticks, respectively, 19, 18 and 14 of 40 comparisons fell short. Mean learned score minus comparator was −1123.5, −600 and −361 points per 256 evaluation ticks. Verified that each agent sampled each action exactly one quarter of the training budget. Default training stays at 16 ticks.

Longer training narrowed the average deficit on this finite panel. Runs used the trusted CPU reference. Native Windows isolation and persistent release remain gated. Next inspect per-cost losses and verify a longer-budget case with the restricted receiver.
