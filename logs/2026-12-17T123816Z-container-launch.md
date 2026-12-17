# Native AppContainer launch | 2026-12-17 12:38:16 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/61e4917f5cfa734af36679b825a8a81c924e7026) · [Successful native job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50054495444/job/154309083385) · [Initial failed job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50054286318/job/154308370713) · [Microsoft launch guidance](https://learn.microsoft.com/en-us/windows/win32/secauthz/implementing-an-appcontainer)

The first fixture derived a SID without creating a profile and failed with last error 2. The corrected native fixture created its own ephemeral profile, requested zero capabilities, and launched a fixed system command suspended with no inherited handles. The parent queried the child token, required TokenIsAppContainer = 1, resumed it, verified exit code 55 within three seconds and deleted the profile. Native CI passed 2 control-race tests in 0.306 s and 14 owner tests in 23.216 s.

This verifies the launch and token identity of a fixed test command. The file and loopback denial tests still need to run in that container. Next use matched trusted probes and verify denial codes and absence of side effects before integrating with the supervisor. Persistent release remains blocked.
