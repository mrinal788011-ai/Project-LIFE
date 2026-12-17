# Windows probe identity control | 2026-12-17 11:27:40 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/d0138d501db1d6d48a33c8afbbb8b1ee6ffa38e0) · [Native Windows job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50042025069/job/154266375046) · [Microsoft token information classes](https://learn.microsoft.com/en-us/windows/win32/api/winnt/ne-winnt-token_information_class)

The synthetic probe queries TokenIsAppContainer from its own process token before testing compute, fixture read/write and loopback. Query errors invalidate the probe. On Windows Server 2022 the ordinary-identity control returned false, computed 55, read the marker, wrote the expected byte and delivered one byte to the local listener. Both control-race tests passed in 0.317 s and all 13 owner tests passed in 9.574 s.

Stop caller p95 across 40 trials per injected delay was 2.107 ms (0 ms delay), 28.252 ms (25 ms) and 78.262 ms (75 ms). These measurements are hosted CI results. The restricted launcher is still missing. Next run this same disposable fixture under a capability-free AppContainer and require successful compute, confirmed identity, explicit file and loopback denials, and no side effects. Persistent release remains blocked.
