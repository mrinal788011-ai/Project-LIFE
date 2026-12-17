# Held-out restricted receiver evaluation | 2026-12-17 00:27:42 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/a110892517baba4aeec5dc9c5a0a7e811bc49ac7) · [Finite receiver baseline](https://github.com/mrinal788011-ai/Project-LIFE/commit/2d498722c242a175274d6d0dcde0f6553ff3759e)

Run python -m life.evaluate_restricted_sender --arm on Linux with libseccomp. Training uses seed 42. Evaluation uses seeds 101, 103, 107 and 109, twelve ticks each. Every received report went through the restricted worker before the trusted world scored the action. Silent fallback, sender training and world accounting ran in the trusted harness. All 288 tick histories matched the reference, with 144 restricted launches. Two existing restricted receiver regressions passed in 1.865 s.

| Cost | Policy | Messages | Correct / 48 | Net points |
|---|---|---:|---:|---:|
| 10 | Learned | 48 | 48 | 4320 |
| 10 | Always report | 48 | 48 | 4320 |
| 10 | Silent | 0 | 23 | 2300 |
| 90 | Learned | 0 | 23 | 2300 |
| 90 | Always report | 48 | 48 | 480 |
| 90 | Silent | 0 | 23 | 2300 |

The learned senders matched the better fixed baseline at both tested costs. The receiver interprets fixed resource/hazard terms. One training seed limits generalization. Next vary training seeds and intermediate costs to measure policy-selection errors. Native Windows denial controls and full agent isolation still gate persistent release.
