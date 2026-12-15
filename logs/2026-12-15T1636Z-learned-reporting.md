# Independent reporting decisions | 2026-12-15 16:35:48 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/67d65786848a64a3159b2d7b9d4014f70ecdebd5) · [Social research scope](../docs/EDEN_SOCIAL_LEARNING.md)

Each sender tries silence and reporting four times apiece in alternating order, accumulates only its own turn rewards, then chooses the higher sample mean for the remaining ticks (ties favor silence). Receiver and message meanings remain scripted. New test seeds 180–199; 64 ticks per episode; aggregate ticks 16–63 only for all modes. On each trial, training and evaluation use distinct ticks from the same seed.

At price 25, silent / always / learned net scores were 48200 / 72000 / 63400. Learned sent 672 of 960 messages. At price 75, scores were 48200 / 24000 / 47100. Learned sent 48 of 960 messages. Every frozen decision matched its own sender's training data. Checked exact CLI HTML output; replay labels training and evaluation. Comparison and checks took 0.042 seconds locally.

Small samples leave errors at both prices. This is a two-cell baseline for adaptive NPC communication. Integrated world, main dashboard and native confinement remain pending. Next verify transfer on separate world seeds with trained state held fixed, then connect the policy to the finite world.