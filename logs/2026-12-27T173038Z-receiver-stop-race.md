# Restricted receiver rejects results across emergency stop and reset

2026-12-27 17:30:38 UTC. Two real Linux restricted worker processes returned different cell actions. The regression reproduced before the fix. After the fix, the original caller rejected the stale result and left the replacement worker alone. Receipt identity and expected worker state are checked under the control lock before accepting a result or cleaning up a failed launch.

Linux verification passed 20 tests in the first suite and 13 in the second, with 14 Windows-specific skips. The native Windows workflow passed control-race, pre-grant reset, stop-latency, checkpoint recovery and finite demo steps. Its Windows owner suite failed. Persistent-world release remains blocked. The next milestone is verified outbound denial for the restricted Windows worker.

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/c96bc75cee3b11b8948803807f26a58db537dbbf) · [Windows results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52145279179) · [Offline browser test](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52145279143)
