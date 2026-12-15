# Selective reporting | 2026-12-15 15:34:34 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/9da9efb50529785964dcf762d24dd57fb4984bfa) · [Baseline requirements](../docs/EDEN_SOCIAL_LEARNING.md)

Reproduce with trial(seed, mode, message_cost=25), seeds 160 through 179, 32 ticks each. Each resource choice earns 100 points. Counts below are successes / messages / net points.

- Silent: 348 / 0 / 34800
- Always truthful: 640 / 640 / 48000
- Resource-only: 486 / 304 / 41000
- Shuffled: 336 / 640 / 17600

Checked selective transmissions against the local direct observation on every tick. When silent, the receiver took the matched silent action; on delivery, it took the truthful action. Score reconciliation passed for all modes. Ran the resource-only CLI and compared its output with the recorded event renderer. Checks and comparisons took 0.038 seconds on local CPU. No failed assertions.

For NPC designers, the fixed selective policy saves 336 transmissions but loses 7000 net points relative to always sending at this price. Receiver treats silence as absence of evidence. Scripted two-cell trial; no training or integrated-world result. Replay now identifies channel policy, including silent ticks. Browser rendering and main Observatory ingestion pending. Next evaluate learned message use within the integrated finite world. Persistent release blocked by confinement and supervisor-loss verification.