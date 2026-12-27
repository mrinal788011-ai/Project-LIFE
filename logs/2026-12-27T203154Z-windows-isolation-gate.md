# Windows worker ownership passes independently of containment

2026-12-27 20:31:54 UTC. Split native verification into separately visible ownership/resource and AppContainer steps; the full job still fails if either fails. Discovery selected 13 ownership cases and one container case. Native Windows passed the ownership/resource step and failed the AppContainer step. Reset, races, stop measurement, checkpoint recovery and finite demo passed. Linux discovery passed 13 with 14 native skips.

[Change](https://github.com/mrinal788011-ai/Project-LIFE/commit/e9e274e20eba35d9b6f6bc05ebd890bb45593a45) · [Native results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52167250457). Next milestone is a passing native containment test with verified outbound denial. Persistent release remains blocked.
