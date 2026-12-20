# Windows startup timeout and restart | 2026-12-20 07:34:56 UTC

[Regression test](https://github.com/mrinal788011-ai/Project-LIFE/commit/d5641eaa1a29a97391105ffdb9d31b0827e7456e) · [Native job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50597030185/job/156123285208) · [Python process exit checks](https://docs.python.org/3/library/subprocess.html#subprocess.Popen.poll)

With the launch receipt deliberately hidden, timeout and drain took 2.007 s. The owner exited, the job was released, a new launch was rejected and the same stopped owner remained registered. After an explicit reset a finite command exited successfully. The missing executable also produced the expected startup failure and latched refusal this time. The earlier intermittent timeout for a missing executable did not recur; its cause is unresolved. Production deadlines and isolation checks were unchanged.

Both race tests passed in 0.393 s. The owner suite passed 13 of 14 in 30.189 s. Child-specific network denial evidence remains missing. Next capture bounded startup phase timings across repeated missing-executable launches and distinguish late owner exit from delayed failure notification. Persistent execution remains gated.

Seven finite recordings passed the 224-event local replay checks with DOM mocks. Retain the [Pages deployment](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50054711583/job/154310094182) confirmed successful on December 17 at 12:39:07 UTC.
