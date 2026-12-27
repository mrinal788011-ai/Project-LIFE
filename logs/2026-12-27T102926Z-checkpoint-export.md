# Direct checkpoint handoff for the finite demo

2026-12-27 10:29:26 UTC. Run `python -m life.finite_demo --reset --seed 3110 --steps 7 --checkpoint-only` to emit the validated cursor after confirmed shutdown. Saving those bytes as a fresh cursor file allows a separate explicit --reset --resume-from invocation. The round-trip test matched all remaining 25 events and the final cursor against the uninterrupted run. Six CLI tests passed on Linux in 4.279 s and Windows in 1.661 s. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/5403789f9345d16361b1417e6a2510de7f865f23).

Persistent release remains blocked. The separate native isolation audit counted one outbound permit and zero blocks. Next verify an explicit outbound denial for the restricted process alongside the unrestricted positive control. [Windows results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52094961205/job/161082302493).
