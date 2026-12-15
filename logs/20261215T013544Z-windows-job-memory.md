# Birth milestone · 2026-12-15 01:35:44 UTC

Reviewed main at a60fe7f184a32618784937dc8dc3f5230d5e4444, the preceding process-budget log, and open PRs (none). The dedicated owner now configures a 256 MiB aggregate committed-memory ceiling before entering its job. This is a prototype budget for trusted fixtures. [Microsoft extended job limits](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_extended_limit_information)

[Implementation and tests](https://github.com/mrinal788011-ai/Project-LIFE/commit/53e3344bb6e1b79152453450e2995a6c6bdedfa1) · [Windows Server 2022 verification](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49439505676)

With a child holding 144 MiB, the worker's additional 144 MiB allocation raised MemoryError. After the child exited, the same worker allocation succeeded. This checks contention across processes and recovery after release. Reproduce on Windows with `python -m unittest discover -s life -p test_windows_owner.py -v`. All five Windows tests passed. The existing emergency cleanup test and separate supervisor latency benchmark also ran:

```
2026-12-15T01:35:15.4413940Z Ran 2 tests in 0.187s
2026-12-15T01:35:16.4652407Z test_shared_memory_budget_recovers_after_child_exit (test_windows_owner.OwnerLoss.test_shared_memory_budget_recovers_after_child_exit) ... ok
2026-12-15T01:35:16.4654087Z Owner kill to both confirmed exits: 2.030 ms
2026-12-15T01:35:16.4655503Z Ran 3 tests in 0.531s
2026-12-15T01:35:21.3431219Z delay=0ms n=40 caller median=1.102ms p95=1.160ms max=1.544ms audit median=1.089ms
2026-12-15T01:35:21.3432103Z delay=25ms n=40 caller median=26.915ms p95=27.233ms max=28.278ms audit median=26.898ms
2026-12-15T01:35:21.3432988Z delay=75ms n=40 caller median=77.090ms p95=77.304ms max=77.374ms audit median=77.074ms
```

No test failures. No target-laptop measurement. The normal supervisor launch path still lacks this job boundary. Next: attach the job to the normal launch path, then verify supervisor loss during startup and after readiness and gate reset on tree exit. CPU limits and filesystem/network isolation also remain open. Persistent-world release remains blocked.
