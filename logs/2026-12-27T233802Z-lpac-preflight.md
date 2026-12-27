# Less-privileged AppContainer preflight failed closed

2026-12-27 23:38:02 UTC. The [launcher](https://github.com/mrinal788011-ai/Project-LIFE/commit/8b81b846621e6cea1819b73f6d46cf82e5af5ee6) requests the all-application-packages opt-out and checks the suspended token before resume. [Native diagnostics](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52189149426) confirmed the bounded job, correct profile SID and zero capabilities. The LPAC check did not confirm the token; diagnostic error 87 was reported and the probe was terminated before resume. No new outbound verdict. Previous native run observed one sender permit. Linux supervisor tests passed 13 with 14 skips. [Earlier native audit](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52181865176).

Next milestone: verify effective package opt-out on the native runner using supported token evidence, then execute the existing restricted/control network test. Persistent release stays blocked.
