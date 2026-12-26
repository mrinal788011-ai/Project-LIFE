# Run one supervised EDEN demo from the command line

2026-12-26 18:33:24 UTC. Run `python -m life.finite_demo --reset --seed 1800 --steps 32` from the repository root. The trusted finite worker uses the existing supervisor. The caller validates captured events, commits a temporary checkpoint and stops before printing the record. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/a0673e9b7808df4d50ff237fbdeb76449b074012).

On Linux three fresh processes matched every reference event and ending checkpoint: seed 1800/32 ticks in 0.176 s, 42/1 in 0.170 s, and 4294967295/17 in 0.239 s (elapsed includes comparison). Missing reset, negative seed and 33 ticks each exited 2 with empty stdout. All five checkpoint tests passed in 0.872 s. Target laptop performance is unmeasured.

Windows isolation remains blocked on the hosted loopback permit. Host firewall changes need approval. Next verify the complete demo entry point on native Windows, retaining the separate isolation gate. [Permit evidence](https://github.com/mrinal788011-ai/Project-LIFE/blob/main/logs/2026-12-26T023407Z-windows-loopback-filter.md).
