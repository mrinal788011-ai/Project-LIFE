# Windows restores the finite checkpoint after writer interruption

2026-12-26 10:36:03 UTC. On windows-2022 the interrupted-writer and fresh-reader test passed in 0.153 s. At seed 1800 the test preserved tick 16 when the writer exited before replacing it with tick 22, reproduced the final 16 events, and saved tick 32. This covers process interruption; power-loss recovery is unverified. [Workflow change](https://github.com/mrinal788011-ai/Project-LIFE/commit/7651fc657f1e668f7be4d43571793d8f7941fd29) · [Native job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/51935438056/job/160573800831).

The launch latch and three control-race tests passed. The 14-test owner suite failed the restricted sender outbound permit assertion. Stop latency p95 was 1.529 ms for 40 zero-delay calls. Persistent release stays blocked. Next verify checkpoint loading and the stop latch together so a saved cursor cannot authorize a worker launch.
