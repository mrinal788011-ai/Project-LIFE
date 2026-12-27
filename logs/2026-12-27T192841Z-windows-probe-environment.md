# Windows restricted probe environment

2026-12-27 19:28:41 UTC. The AppContainer probe launcher supplies an empty Unicode environment. The native fixture adds a canary to the launcher environment and the child exits early if it sees it. This covers the smoke probe only. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/3b90bc4c7244fc842e1bcdcfde12334128c00fe0).

Linux supervisor discovery passed 13 tests with 14 Windows skips. On Windows the owner suite failed, so the aggregate result cannot certify isolation. Reset, control races, stop benchmark, checkpoint recovery and finite demo steps passed. Next milestone is verified outbound denial before persistent release. [Native run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52159694833).
