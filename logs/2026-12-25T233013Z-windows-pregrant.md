# Windows launch preparation now fails closed

2026-12-25 23:30:13 UTC. The supervisor holds the stop latch through receipt allocation and owner creation until it sends the launch grant. Receipt setup errors and invalid owner arguments now require an explicit reset. [Implementation and test](https://github.com/mrinal788011-ai/Project-LIFE/commit/fcf43ea847b35125f7e1a6164705a01da2a47c68).

Linux CPU run of python -m unittest discover -s life -p 'test_*launch*.py' passed two tests in 0.489 s. Before the fix, both injected Windows setup failures let the second start reach owner creation. After the fix both attempts raised Start blocked. The POSIX test exercised actual subprocesses. Windows fault injection used mocks. Native Windows verification and outbound isolation remain open before persistent release. Next run the regression alongside the native supervisor suite and inspect the isolation result. [Prior Windows isolation job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50770327593/job/156671166094).

Prior static Pages build succeeded 2026-12-25 06:02:43 UTC. [Build](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/51736207917).
