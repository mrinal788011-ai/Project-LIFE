# Unrestricted probe connects with the restricted environment allowlist

2026-12-28 02:29:36 UTC. [Control change](https://github.com/mrinal788011-ai/Project-LIFE/commit/d0fa13adf5d8b264c2a1458c5182cb35be2c5380) runs the fixed probe with LOCALAPPDATA and SystemRoot only and the System32 working directory. [Windows results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52209727459) show the control completed the file checks and delivered its TCP marker. The restricted worker again returned Winsock startup error 10107 before socket creation. This rules out the minimal variable list alone on this runner. It does not identify the underlying dependency or establish outbound denial. Linux discovery passed 13 and skipped 14 Windows-only tests.

Persistent release stays blocked. Next milestone is to identify the restricted startup dependency using trusted diagnostics, then verify explicit sender-side denial with the same control.
