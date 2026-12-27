# Reject conflicting checkpoint fields before launch

2026-12-27 11:34:15 UTC. The previous parser accepted a cursor containing next_tick twice (2, then 3) and resumed from 3. The loader now rejects duplicate JSON object names. The CLI regression verified exit status 2 before supervisor construction and zero recording output. All seven finite-demo tests passed on Linux in 3.116 s and Windows in 1.951 s. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/360d69bae94c070a511a4d587ddec0b7347a876d).

Persistent release remains blocked. The separate native isolation audit counted one outbound permit and zero blocks. Next verify explicit outbound denial for the restricted worker with a successful unrestricted control. [Windows results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52102232231/job/161105636733).
