# POSIX launch failure latch | 2026-12-15 21:32:12 UTC

[Implementation and regression test](https://github.com/mrinal788011-ai/Project-LIFE/commit/dadc9b1e912aec4e6dda1a1b29b764a6add42ba6) · [Previous Observatory status](2026-12-15T2028Z-observatory-decisions.md)

POSIX Popen errors previously propagated with the supervisor still armed. Launch errors now set the latch under the control lock before propagating. Tested missing executable, embedded NUL, and empty argument vector. In each case a valid launch was refused until explicit reset, then the finite trusted worker completed with exit code zero. Local unittest run: one test, three cases, 0.082 s, OK. Reproduce with python -m unittest discover -s life -p test_posix_launch_failure.py -v.

Scope is rejected launch. Supervisor-loss cleanup, descendant confinement and Windows restricted-identity verification remain release blockers. Next verify the independent owner lifecycle on POSIX. Observatory still supports offline replay; native file selection and keyboard verification pending.