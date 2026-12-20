# Held-out sender training uses the configured receiver

2026-12-20 14:30:53 UTC. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/212ef3784b6ec9c218e6c5e1753aceed2429aafa).

The finite social trial previously trained transferred sender policies with the default receiver even when evaluation supplied a different receiver. Training now forwards the callback. A CPU-only check independently summed each sender's silent/send rewards over 16 training ticks with an inverted receiver. Across training seeds 0–7, evaluation seeds 100–107 and costs 0, 10, 50 and 100, all 1,024 evaluation events matched their sender's independently computed totals. This checks policy transfer with a game-specific receiver. It does not establish performance superiority.

The previously published HTML failed the current comparison-table assertion. Regeneration from the implementation revision passed the Node replay checks over seven finite recordings and 224 events. The held-out learned and honest scripted runs each earned 2,880 points on seed 0. Windows isolation remains an open gate. Next milestone: native Windows verification of bounded worker isolation and refusal to restart after stop.
