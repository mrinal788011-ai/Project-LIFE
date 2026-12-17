# Sender utility across training seeds | 2026-12-17 03:27:52 UTC

[Benchmark implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/c1ec261649f08ab8acc25b7dae45bda4ff542e39) · [Previous restricted receiver evaluation](2026-12-17T002742Z-held-out-receiver.md)

Ran `python -m life.evaluate_sender_costs` on CPU in 0.208 s wall time. Eight training seeds (0–7) each learned from 16 ticks. Each frozen policy and each scripted control faced the same eight held-out worlds (110–117), 32 ticks per world. Scores pool 256 evaluation ticks per policy. An independent repeatability check compared complete rows from two reruns, checked the honest score against 256 × (100 − cost), and confirmed the silent score was cost-independent.

| Cost | Always report | Silent | Learned score range | Training seeds below better script |
|---:|---:|---:|---:|---:|
|30|17920|12900|12900–17920|3/8|
|40|15360|12900|12900–15360|3/8|
|50|12800|12900|12400–12900|4/8|
|60|10240|12900|10240–12900|4/8|
|70|7680|12900|7680–12900|4/8|

Across these costs the frozen policy matched the better fixed script in 22 of 40 comparisons and fell below it in 18. Some training seeds selected costly reporting even when silence scored higher. For the adaptive NPC demonstration this limits the value of the short training budget. This is trusted offline reference scoring. Restricted workers, native Windows denial controls and target laptop performance were not exercised. Persistent release remains gated. Next compare training budgets on fresh held-out seeds and repeat a representative mixed-policy case through the restricted receiver.
