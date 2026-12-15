# Birth milestone · 2026-12-15 06:27:39 UTC

Reviewed main at a99a7bba87b4b87ab28f4658d01660e3224bb83a, latest CPU budget log and open PRs (none). The trusted Windows owner creates an exclusive, per-launch temporary receipt after contained subprocess creation. The controller waits outside its control lock with a two-second acknowledgment timeout. Missing acknowledgment on owner exit raises an error; failed startup latches that launch and drains its job. A receipt means OS process creation, not application readiness. This protocol assumes trusted test payloads until host isolation is implemented. [Python subprocess creation and exceptions](https://docs.python.org/3/library/subprocess.html#exceptions)

[Implementation and tests](https://github.com/mrinal788011-ai/Project-LIFE/commit/a880a4adcccba8438b6dd3d9e1dadcc1e267854c) · [Native Windows run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49479314114)

Eleven tests passed. The deliberate missing executable emitted WinError 2 in the owner. The caller observed an exception, a latched supervisor and released job. Restart without reset was rejected; explicit reset and a new executable succeeded. Launch/stop overlap remained interruptible. Reproduce with python -m unittest discover -s life -v and python life/benchmark_stop.py.

```
2026-12-15T06:27:05.3578209Z Ran 2 tests in 0.303s
2026-12-15T06:27:12.1088098Z test_failed_executable_launch_is_reported_and_latched (test_windows_owner.OwnerLoss.test_failed_executable_launch_is_reported_and_latched) ... Traceback (most recent call last):
2026-12-15T06:27:12.1319336Z FileNotFoundError: [WinError 2] The system cannot find the file specified
2026-12-15T06:27:12.9911591Z Ran 9 tests in 7.161s
2026-12-15T06:27:12.9912306Z via_supervisor=False kill to both confirmed exits: 1.855 ms
2026-12-15T06:27:12.9912670Z CPU seconds per wall second (baseline): 0.995
2026-12-15T06:27:12.9912978Z CPU seconds per wall second (job): 0.517
2026-12-15T06:27:12.9913303Z via_supervisor=True kill to both confirmed exits: 2.935 ms
2026-12-15T06:27:18.6085904Z delay=0ms n=40 caller median=1.617ms p95=2.244ms max=3.748ms audit median=1.598ms
2026-12-15T06:27:18.6086807Z delay=25ms n=40 caller median=27.325ms p95=28.037ms max=29.653ms audit median=27.309ms
2026-12-15T06:27:18.6087467Z delay=75ms n=40 caller median=77.239ms p95=77.618ms max=78.644ms audit median=77.224ms
```

No CI failures. Next: exercise acknowledgment timeout and stale replies during overlapping reset/start, then isolate worker filesystem and network access before running agent workloads. Cross-instance recovery, durable stop audit and target-laptop verification remain open. Persistent-world release stays gated.
