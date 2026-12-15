# Birth milestone · 2026-12-15 01:12:23 UTC

Reviewed the preceding owner-loss log and main at 88c25615bdd380eecb52a33312ae618bd4960ebd. No open PRs. Chose three active processes as a prototype budget for the dedicated owner, worker and one descendant. The owner configures ACTIVE_PROCESS together with KILL_ON_JOB_CLOSE before joining the job and launching the worker. [Microsoft limit definitions](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_basic_limit_information)

[Implementation and regression](https://github.com/mrinal788011-ai/Project-LIFE/commit/35f5b5e33ff1b00cad3ee3c33640abfcb7502e90) · [Windows run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49435992589)

Five cycles held the third slot with a finite test child, attempted a fourth process, closed the child's input, waited for exit and successfully reused the slot. The existing owner-loss test confirmed both descendant exits. Reproduce on native Windows with `python -m unittest discover -s life -p test_windows_owner.py -v`. No CI failures. Separate supervisor latency benchmark included for continuity.

```
2026-12-15T01:11:38.5199070Z Ran 2 tests in 0.180s
2026-12-15T01:11:39.4127095Z test_process_budget_denies_excess_and_reuses_released_slot (test_windows_owner.OwnerLoss.test_process_budget_denies_excess_and_reuses_released_slot) ... ok
2026-12-15T01:11:39.4128697Z Ran 2 tests in 0.400s
2026-12-15T01:11:39.4129667Z Owner kill to both confirmed exits: 3.095 ms
2026-12-15T01:11:44.3409606Z delay=0ms n=40 caller median=1.253ms p95=1.354ms max=1.760ms audit median=1.239ms
2026-12-15T01:11:44.3411038Z delay=25ms n=40 caller median=27.167ms p95=28.061ms max=28.644ms audit median=27.152ms
2026-12-15T01:11:44.3412395Z delay=75ms n=40 caller median=77.325ms p95=77.719ms max=80.262ms audit median=77.308ms
```

Scope is the dedicated Windows job. The normal supervisor launch path still lacks this containment. Next milestone: bind job lifetime to the actual supervisor and verify crash during launch and after readiness. CPU and memory budgets, host and network denial and reset after confirmed tree exit remain release blockers. No persistent-world release.
