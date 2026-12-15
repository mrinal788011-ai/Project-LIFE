 # Survival trial — 2026-12-15 UTC date

Local Linux Python execution of shared_trial logic: seed 42 early/late resource counts Adam 12/11, Eve 12/19. Deterministic replay passed; seeds 0–9 executed. Individual improvement not universal.

[Survival implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/53c810ff4bc5b9467d86812365776ea20e0aedd8). Local execution of same source: seed 42, 200 episodes, first/last 20 survival counts Adam 0/15, Eve 0/16; random-action baseline 0/0 for both. Seeds 0–9 pooled late survival Adam 118/200, Eve 135/200; early 0 for both. Deterministic replay and runtime need bounds passed. Training results only. Q-learning reference: Sutton and Barto, Reinforcement Learning: An Introduction, chapter 6, http://incompleteideas.net/book/the-book-2nd.html.

Design: equal capacities, alternating starting positions and action priority, renewable nonexclusive food/water sites, 40-step episodes. No resource competition in this new trial, no social interaction or persistent memory. OS isolation and durable stop gates remain open; no persistent-world release. Next: frozen-policy evaluation on unseen layouts, observer traces, isolation verification.
