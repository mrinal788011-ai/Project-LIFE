# Birth milestone · 2026-12-15 05:35:33 UTC

Reviewed main at 31a269a880a3c5b1cb7598b4dd52a2dc1d5b0905, the previous drain log and open PRs (none). The inner Windows job configures ENABLE and HARD_CAP before assignment and before payload launch. Chosen prototype budget roughly half a logical processor, using 5000 divided by logical processor count in hundredths of one percent. Configuration failure takes the existing abort path. Nested jobs can impose tighter limits. [Microsoft CPU rate control](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-jobobject_cpu_rate_control_information)

[Implementation and test](https://github.com/mrinal788011-ai/Project-LIFE/commit/fa4d0a421236a8eedaee39696e1426d77efeccc3) · [Windows Server 2022 run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49472120106)

Same trusted single-thread busy loop, three wall seconds per condition, first direct Python then dedicated owner. Metric is worker process CPU seconds / elapsed seconds. The test accepts a job ratio below 0.65 to accommodate accounting variation. Ten native tests passed, no CI failures. Measurements below include separate shutdown tests. Run python -m unittest discover -s life -p test_windows_owner.py -v to reproduce the CPU comparison.

```
2026-12-15T05:35:01.3447058Z Ran 2 tests in 0.235s
2026-12-15T05:35:08.4216151Z Ran 8 tests in 6.708s
2026-12-15T05:35:08.4216510Z via_supervisor=False kill to both confirmed exits: 1.684 ms
2026-12-15T05:35:08.4216820Z CPU seconds per wall second (baseline): 1.000
2026-12-15T05:35:08.4217044Z CPU seconds per wall second (job): 0.536
2026-12-15T05:35:08.4217281Z via_supervisor=True kill to both confirmed exits: 2.369 ms
2026-12-15T05:35:13.8332113Z delay=0ms n=40 caller median=1.041ms p95=1.112ms max=1.604ms audit median=1.031ms
2026-12-15T05:35:13.8332710Z delay=25ms n=40 caller median=26.743ms p95=26.998ms max=27.727ms audit median=26.732ms
2026-12-15T05:35:13.8333235Z delay=75ms n=40 caller median=77.335ms p95=77.996ms max=78.467ms audit median=77.323ms
```

One hosted runner and one paired observation. Multi-worker saturation and target laptop performance remain unmeasured. Next: surface owner setup and executable-launch failures to the operator before declaring successful startup. Filesystem/network access restrictions, cross-instance recovery and durable audit remain open. Persistent world remains gated.
