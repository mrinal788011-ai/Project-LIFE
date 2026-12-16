# Integrated controller loss | 2026-12-16 15:27:46 UTC

[Test commit](https://github.com/mrinal788011-ai/Project-LIFE/commit/efbed9cc21d28222cf08d6776d85baa756444cc6) · [Python pidfd_open](https://docs.python.org/3/library/os.html#os.pidfd_open)

Five independent executions of `python tests/test_controller_loss.py` passed on Linux. Each launched a trusted finite worker through Supervisor.reset/start, obtained separate process descriptors for the worker and its sleeping child, and verified both were live. After killing only the controller both descriptors indicated exit before a shared 500 ms deadline. Whole-test durations were 83, 94, 92, 80 and 80 ms, including startup. Each fixture had a five-second fallback lifetime.

This covers controller loss with the dedicated owner still functioning. It does not establish cleanup after owner loss, whole-tree containment or Windows behavior. Next make ambiguous owner exit visible in the supervisor audit and prevent reuse after an unconfirmed stop. Native Windows verification, bounded isolation and the full regression suite remain pending. Persistent release blocked.
