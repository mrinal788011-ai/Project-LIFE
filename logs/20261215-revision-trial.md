# Knowledge revision — 2026-12-15 UTC date
[Source commit](https://github.com/mrinal788011-ai/Project-LIFE/commit/4cb8aef806a36b812f429dca21ebec289569e8ac). Executed matching Python source in local container; 20 seeds x 200 decisions x 3 modes, repeated deterministic replay and memory cap assertions passed. Mean accuracy before change / immediately after / final 20 decisions:
- recall: .84 / .065 / .7925
- recent: .84 / .1 / .8325
- q: .84 / .0625 / .5775

Recent recall uses last eight matching cue records; ordinary recall uses all matching records in a 64-entry FIFO. Q baseline is a one-step value update with alpha .3; all use epsilon .2. No statistical significance test, held-out task or integrated agents. Parameters heuristic. Next: test repeated changes and uncertainty. Safety gates unchanged.
