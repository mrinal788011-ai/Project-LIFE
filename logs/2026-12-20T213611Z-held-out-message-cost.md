# Held-out NPC message cost comparison

2026-12-20 21:36:11 UTC. [Trial revision](https://github.com/mrinal788011-ai/Project-LIFE/blob/9af3a40a909e71199e6ed83c8f8ef7610b53d19f/life/eden_social_trial.py). Paired evaluation seeds 100–131 with training seeds 0–31, 64 training ticks and 32 evaluation ticks. Each of the 288 trial event lists matched its independent repeat exactly. Aggregate net points across 1,024 evaluation ticks per cell:

| Message cost | Learned | Silent | Honest |
|---:|---:|---:|---:|
|10|92160|50800|92160|
|50|52600|50800|51200|
|90|50800|50800|10240|

At the extremes the adaptive strategy matched the better fixed policy in aggregate. The middle-cost advantage is descriptive for these seeds. Next compare paired differences on new seeds. Persistent release still requires native outbound enforcement evidence from the [Windows gate](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50657349482/job/156312144381).
