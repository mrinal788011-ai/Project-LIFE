# Latched evaluation and mixed reporting | 2026-12-17 04:26:22 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/62342785ace8acb62fd07a440a291acc67a6d31b) · [Previous cost sweep](2026-12-17T032752Z-sender-cost-sweep.md)

The finite evaluation now checks the stop latch before simulation and after the event loop, including runs that never send a report. On Linux, all three modes refused a freshly latched supervisor without creating a worker. After explicit reset, evaluate(supervisor, 121, "learned", 40, 1) reproduced the reference event history over 12 ticks with six restricted report decisions, eight successful choices and 560 net points in 0.871 seconds. Emergency stop recorded an already-exited worker. A subsequent silent evaluation was refused. Sender training and silent choices execute in the trusted harness.

This checks entry and completion boundaries. Native Windows denial and full agent isolation remain open. Next compare bounded training budgets using paired fresh evaluation worlds.
