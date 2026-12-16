# Guard loss during a finite run | 2026-12-16 19:27:44 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/08e8b6ec538a6d802e4c146e4c208d326d59560d) · [Python select](https://docs.python.org/3/library/select.html#select.select) · [Python process descriptors](https://docs.python.org/3/library/os.html#os.pidfd_open)

The POSIX owner keeps the guard readiness pipe in its existing wait set after startup. EOF or unexpected data triggers group shutdown with no completion report, leaving the controller unable to reset the affected instance.

Eight Linux trials launched a trusted worker and its ordinary child with four-second fallback lifetimes. Separate process descriptors confirmed both live. After signaling only the identified guard via its process descriptor, both worker descriptors reported exit within a shared 500 ms deadline. Durations in milliseconds: 0.87, 0.81, 0.84, 0.87, 0.84, 0.97, 0.89, 1.01. All eight audits returned unconfirmed and all eight reset attempts failed as intended. Existing controller-loss and owner-loss tests both passed in 249 ms total. No full suite or native Windows run. Next verify the native Windows lifecycle and enforce bounded worker isolation before persistent release. Concurrent loss of both safeguards remains outside this evidence.
