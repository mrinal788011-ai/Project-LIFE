# Windows worker environment | 2026-12-15 08:36:50 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/254bce358ec96fcdb7904dc5384e17b3d6813769) · [Windows job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/49498991545/job/152384311866) · [PR 1](https://github.com/mrinal788011-ai/Project-LIFE/pull/1)

The supervised payload receives an explicit environment containing SystemRoot. The ordinary control child saw the synthetic parent marker. The supervised child reported it absent and resolved SystemRoot to an existing directory. Python documents the Windows requirement for side-by-side assemblies in its [subprocess reference](https://docs.python.org/3/library/subprocess.html#subprocess.Popen).

Native execution: two control-race tests in 0.260 s and twelve owner tests in 9.267 s. Supervisor crash to confirmed exit of both worker generations took 2.343 ms in one observation. Stop benchmark caller p95 at injected delays of 0/25/75 ms was 1.335/27.382/77.849 ms respectively, 40 trials per delay. Hardware was the CI runner.

The guarded main update failed after a concurrent commit advanced main. Preserved both changes on separate branches. Environment filtering milestone verified on Windows. Persistent-world release remains gated on host filesystem and network isolation. Next: run a restricted worker with explicit read/write and network denial controls before enabling persistent state.