# Loading a saved cursor after an emergency stop

2026-12-26 11:36:06 UTC. The regression launches a finite trusted sleeper, stops it, loads the seed-1800 tick-16 cursor, and attempts another launch. Start was blocked. Reset alone retained the stopped worker. A separate explicit start ran the control command to completion. This tests the checkpoint store and supervisor together. [Regression](https://github.com/mrinal788011-ai/Project-LIFE/commit/720d15924732cf3984b16557622e1552e00e3152).

Both checkpoint tests passed on Linux in 0.354 s and Windows in 0.208 s. Windows zero-delay stop p95 was 1.223 ms over 40 calls. Persistent release remains blocked by the outbound permit assertion. Next connect bounded continuation to the trusted demo launcher and verify rejected launches preserve the saved cursor. [Windows job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/51941900981/job/160594117492).
