# Restricted receiver with 64 training ticks | 2026-12-17 06:27:11 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/6744edf9e7c4cc251dcf3f862eb2e410053b2a6d) · [Paired benchmark](https://github.com/mrinal788011-ai/Project-LIFE/commit/47225c0f9e6a971fb6a4962b06571877788d96c2)

The restricted evaluation accepts --training-ticks 16, 32 or 64. After explicit arming on Linux, evaluate(control, 211, "learned", 40, 1, training_ticks=64) matched every reference event. All 12 reports produced correct decisions for 720 net points in 1.917 seconds. The supervisor then latched with the worker already exited. Training ran in the trusted harness.

Across training seeds 0–7 and worlds 200–207, each with 32 evaluation ticks, the 64-tick learned policy fell below the better fixed script for 0, 3, 7, 4 and 0 seeds at costs 30, 40, 50, 60 and 70 respectively. Mean signed deficits per 256 ticks were 0, 705, 625, 475 and 0 points. Cost 50 gave the most frequent misses, while cost 40 had the largest mean penalty. Next check if these intermediate-cost losses recur on a second disjoint panel. Native Windows denial and full isolation remain release gates.
