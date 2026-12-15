# Unconfirmed stop evidence | 2026-12-15 22:34:28 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/f6a25eb05ee0ba7f47aaf10802f516cbe5674ddc) · [Native Windows CI](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49664410329) · [Prior launch test](2026-12-15T2133Z-posix-launch-latch.md)

An exception querying process status could trigger a second query during audit cleanup and omit the stop record. The stop now defaults to unconfirmed and records success only after worker handling, job drain and stream cleanup complete. Failure still propagates. Injected status failure recorded one unconfirmed result with latch set; an explicit retry after confirmed exit recorded already stopped. The live POSIX launch regression also passed. Two local tests took 0.051 s. Audit remains in memory.

Windows supervisor job passed:
```
Ran 2 tests in 0.287s
Ran 13 tests in 9.373s
delay=0ms n=40 caller median=1.511ms p95=1.749ms max=1.803ms audit median=1.494ms
delay=25ms n=40 caller median=27.389ms p95=27.944ms max=27.987ms audit median=27.374ms
delay=75ms n=40 caller median=77.549ms p95=78.121ms max=78.705ms audit median=77.533ms
```

No supervisor-loss or filesystem/network isolation proof from this change. Next verify independently owned worker cleanup after supervisor loss. Observatory remains at offline social replay; native file-picker and timeline tests pending.