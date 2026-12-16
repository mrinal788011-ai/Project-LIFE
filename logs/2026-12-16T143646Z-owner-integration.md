# POSIX supervisor integration | 2026-12-16 14:36:46 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/cb5c8fa71e04a3e1da3a8f3c916d0b4d879bc752) · [Python subprocess API](https://docs.python.org/3/library/subprocess.html#subprocess.Popen)

Supervisor.start now grants the dedicated owner permission to launch, waits outside the control lock for creation acknowledgment, and reads worker status on completion. Emergency stop closes the grant pipe and waits for owner exit. A stop generation invalidates late startup acknowledgments even after an operator reset.

On Linux, five initial finite integration cycles exercised exit 7, interrupted startup, refused relaunch and missing executable. After adding generation tracking, ten additional cycles paused acknowledgment after real process creation, stopped the owner, verified refusal, explicitly reset before releasing acknowledgment, observed startup cancellation, then explicitly launched a fresh worker and received exit 7. These are controlled interleavings. Child exit and resource isolation were not independently measured here. Next exercise integrated controller loss and distinguish unconfirmed owner loss in the audit before release. Full suite and native Windows verification pending. Persistent release blocked.
