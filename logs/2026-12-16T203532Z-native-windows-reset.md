# Native Windows reset and explicit launch | 2026-12-16 20:35:32 UTC

[Regression commit](https://github.com/mrinal788011-ai/Project-LIFE/commit/79233cc6559aa01b66953741fd607308f18c8111) · [Native Windows job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49898513044/job/153778548638) · [Windows Job Objects](https://learn.microsoft.com/en-us/windows/win32/procthread/job-objects)

Hosted Windows Server 2022 passed two control race tests in 0.327 s and thirteen owner tests in 9.562 s. The strengthened test confirms that stop drains the job, a start attempt while latched fails, reset preserves the exited owner and empty job, and a separate explicit start creates a new active job. The missing-executable fixture emitted WinError 2 as expected. CI completed successfully.

Stop benchmark: 40 sequential trials per injected start delay of 0, 25 and 75 ms. Caller p95 was 1.912, 28.015 and 78.276 ms respectively. These are CI measurements, not target laptop measurements. Milestone: current Windows lifecycle tests passed. Filesystem and network denial remain separate open gates. Next verify bounded worker access against matched positive and denial controls. Persistent release blocked.
