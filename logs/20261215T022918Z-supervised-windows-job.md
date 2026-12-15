# Birth milestone · 2026-12-15 02:29:18 UTC

Reviewed main at 1eeee0b7a1e407aebebbd33b2b92820f245c4bf8, prior memory-limit log and open PRs (none). Windows Supervisor.start now launches a dedicated job owner. Only the supervisor holds the control pipe writer. On EOF the owner exits, closing the job handle. Payload creation follows job configuration and assignment. All fixtures trusted. [Windows job lifetime](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects)

[Integration](https://github.com/mrinal788011-ai/Project-LIFE/commit/8de8c918b496783d9fc057a678414758c51819a8) · [Correction](https://github.com/mrinal788011-ai/Project-LIFE/commit/2c3a58bcc2a36c583828f6fd1ef0d81cc9765849) · [Failed run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49446937252) · [Passing run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49447024226)

First CI returned exit status 3221225477 in both cold-start subcases. Changed the supervised owner to read its lifetime pipe without Python buffering and exit directly with the command status. Final run passed six native Windows tests. In the new test an outside observer verified both payload processes live, killed the supervisor, and waited on both process handles. One sample per crash path. The latency benchmark below exercises stop during launch, not full tree confirmation.

```
2026-12-15T02:28:40.6189885Z Ran 2 tests in 0.278s
2026-12-15T02:28:41.7469172Z Ran 4 tests in 0.687s
2026-12-15T02:28:41.7470480Z via_supervisor=False kill to both confirmed exits: 2.550 ms
2026-12-15T02:28:41.7471426Z via_supervisor=True kill to both confirmed exits: 3.430 ms
2026-12-15T02:28:46.6258396Z delay=0ms n=40 caller median=1.270ms p95=1.328ms max=1.696ms audit median=1.256ms
2026-12-15T02:28:46.6259733Z delay=25ms n=40 caller median=27.083ms p95=27.425ms max=28.533ms audit median=27.060ms
2026-12-15T02:28:46.6261072Z delay=75ms n=40 caller median=77.379ms p95=77.695ms max=77.813ms audit median=77.363ms
```

Run python -m unittest discover -s life -v and python life/benchmark_stop.py on Windows. The normal Windows launch path now uses the previously tested job ceilings (three active processes and 256 MiB total committed memory). Scope remains trusted workers. Next: confirm zero active job members before reset, and test controller death at intermediate startup stages. Async owner setup failures need explicit status reporting. CPU, filesystem and network restrictions and target-laptop verification remain open. Persistent-world release remains blocked.
