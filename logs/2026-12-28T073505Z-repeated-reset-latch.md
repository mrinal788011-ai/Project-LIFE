# Failed job drain keeps a previously armed supervisor latched

2026-12-28 07:35:05 UTC. Reproduced a repeated reset leaving latched=False when an injected job drain timed out. The [fix and regression test](https://github.com/mrinal788011-ai/Project-LIFE/commit/790749fed0c70994978e6c8ae2c399db2bce9c5c) latch before job cleanup. The native test starts armed, injects a drain failure, verifies launch rejection and recovers through an explicit successful reset. Linux discovery passed 13 with 14 Windows skips. [Native Windows verification](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52248892957) passed worker ownership, control races, stop latency, checkpoint recovery and finite demo. AppContainer isolation failed.

Persistent release remains blocked. Next safety milestone: demonstrate explicit native sender-side network denial with the unrestricted control connecting.
