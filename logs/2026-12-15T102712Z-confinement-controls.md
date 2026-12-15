# Windows confinement controls | 2026-12-15 10:27:12 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/19c01454d3556aa13c74fb5d0405454427e17d92) · [Windows CI](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49518524042) · [Microsoft AppContainer isolation model](https://learn.microsoft.com/en-us/windows/win32/secauthz/appcontainer-isolation)

A fixed trusted probe ran as the ordinary CI identity. Arithmetic returned 55. It read the synthetic input, created the disposable output and sent one byte to a loopback listener. Parent-side checks verified both output bytes and receipt. The probe distinguishes explicit access denial from other OS errors so a broken fixture cannot establish confinement.

```
Ran 2 tests in 0.288s
test_confinement_probe_positive_control (test_windows_owner.OwnerLoss.test_confinement_probe_positive_control) ... ok
Ran 13 tests in 9.439s
delay=0ms n=40 caller median=1.586ms p95=1.809ms max=2.025ms audit median=1.571ms
delay=25ms n=40 caller median=27.523ms p95=28.072ms max=28.326ms audit median=27.506ms
delay=75ms n=40 caller median=77.587ms p95=78.085ms max=78.854ms audit median=77.571ms
```

No test failures. The restricted worker launcher remains the blocker. Next run the same probe under a capability-free Windows AppContainer, require successful compute and explicit denials, and check absence of side effects. Keep persistent-world release gated.