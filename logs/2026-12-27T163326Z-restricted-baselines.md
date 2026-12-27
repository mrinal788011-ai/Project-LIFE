# Restricted receiver and sender baseline validation

2026-12-27 16:33:26 UTC. [Tested revision](https://github.com/mrinal788011-ai/Project-LIFE/commit/530b5ef78a43a4dad1e833092ef3002d49ad4c26). On Linux, unittest discovery in tests passed 19/19 in 7.133 s. Discovery in life passed 13 with 14 native Windows cases skipped in 1.261 s. Controller loss, restricted decisions, confinement, checkpoint recovery and the finite CLI ran in the combined validation.

Executed python -m life.evaluate_restricted_sender --arm with training seed 42 and evaluation seeds 101, 103, 107, 109. All 24 twelve-tick event histories matched the in-process reference. Summed case time was 31.703 s. Each policy/cost pair covered 48 evaluation ticks.

|Cost|Policy|Messages|Finds|Net points|
|---:|---|---:|---:|---:|
|10|Learned|48|48|4320|
|10|Honest|48|48|4320|
|10|Silent|0|23|2300|
|90|Learned|0|23|2300|
|90|Honest|48|48|480|
|90|Silent|0|23|2300|

The sender matched the higher-scoring scripted baseline at both prices on this panel. Only receiver decisions used the Linux restricted process. Persistent release remains blocked by the previous Windows outbound permit. Next verify explicit outbound denial with the unrestricted positive control. [Windows job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52122658509/job/161170899261).
