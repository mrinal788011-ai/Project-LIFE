# Native failed-launch timing | 2026-12-20 08:36:20 UTC

[Corrected test](https://github.com/mrinal788011-ai/Project-LIFE/commit/80335dab74899102a1e3bb59ee9106de2114af2e) · [Native job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50602607898/job/156140731048) · [Elapsed time measurement](https://docs.python.org/3/library/time.html#time.perf_counter)

The [first job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50602508799/job/156140433733) counted a prior stopped owner's poll on attempts two and three. Discard those exit timings. After excluding that owner, the new owner's first observed exit occurred at 70.3, 53.4 and 53.2 ms; the corresponding startup failures returned at 70.8, 53.9 and 53.6 ms. Each attempt released the job, latched the stop and rejected restart before manual reset. These are parent observations on one hosted runner. The earlier intermittent timeout was not reproduced.

Two race tests passed in 0.337 s. The owner suite passed 13 of 14 in 27.020 s. The remaining failure is attribution of the restricted loopback denial. Next correlate the restricted socket's source port with the listener-side block and obtain independently observed child identity before considering release. Persistent execution remains gated.

Seven finite recordings passed 224 local replay event checks with DOM mocks. The [Pages deployment](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50054711583/job/154310094182) succeeded December 17 at 12:39:07 UTC and remains the public snapshot.
