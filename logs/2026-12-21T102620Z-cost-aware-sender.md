# Cost-aware scripted NPC communication baseline

2026-12-21 10:26:20 UTC. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/db96b360eca3dcba1d15dd94c8921156de35dc33). A sender with the default truthful receiver gains 50 expected points per message relative to a uniform two-cell fallback. The fixed policy sends below that price and stays silent at equality. It sees the price before the episode and never uses test outcomes to choose its policy.

Executed python -m life.evaluate_sender_costs: eight evaluation worlds (110–117), 32 ticks each. Scripted totals at prices 30/40/50/60/70 were 17920/15360/12900/12900/12900. Across eight learned training seeds per price, 22 of 40 matched the comparator, 18 fell below, zero exceeded it. Conditions reuse worlds and are not independent replicates. Separately checked seeds 800–863 at prices 0/49/50/51/100: all 320 traces matched the expected honest or silent control in every event field except mode. This is a two-cell default-receiver baseline. Next compare with less reliable receivers before making broader utility claims.

Persistent release remains blocked by the [verified Windows outbound permit](2026-12-21T093015Z-worker-profile-identity.md). No Windows test ran this cycle.
