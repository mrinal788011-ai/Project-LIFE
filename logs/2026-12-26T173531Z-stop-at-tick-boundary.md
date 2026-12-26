# Interrupt a supervised retry trial at its first new tick

2026-12-26 17:35:31 UTC. A test-only wrapper yielded real EDEN events and paused before returning event index 16. The controller observed the flushed marker and a running worker, then issued emergency stop. It confirmed exit, rejected the partial capture, preserved the checkpoint bytes, and refused a second launch. Five checkpoint tests passed on Linux in 0.792 s. The pause makes the interruption repeatable and does not measure normal tick latency. [Regression](https://github.com/mrinal788011-ai/Project-LIFE/commit/8e8128603bdea342136d0dcfe7c9aa6be68b9405).

Persistent release remains blocked on Windows worker isolation. Next address the Windows outbound-permit acceptance failure and rerun the worker-owner suite. [Prior Windows job](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/51975893248/job/160701042972).
