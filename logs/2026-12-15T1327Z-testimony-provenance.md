# EDEN message provenance | 2026-12-15 13:27:12 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/56f4bba554a2d29ffe511c75e30f297862b56d63) · [Social learning requirements](../docs/EDEN_SOCIAL_LEARNING.md)

Earlier replay labeled even channel-altered content as direct. Separate sent and delivered fields now preserve the sender observation and identify recipient testimony. Legacy records display unrecorded for missing sent data.

Local CPU checks used previously unused evaluation seeds 120–139 at 32 ticks per seed per condition. Successes out of 640: silent 302, honest 640, shuffled 330. Shuffling changed 310 delivered labels. Checked every sent label against the visited cell outcome and two-cell complement, both provenance labels, silent records, legacy rendering, and exact CLI replay output. Evaluation loop and rendering checks took 0.0147 seconds in one measurement. No failed assertions.

Practical use: distinguish NPC sensor mistakes from channel corruption during offline debugging. Standalone scripted trial only. Next integrate these paired events into finite world telemetry and measure communication cost. Main Observatory integration, browser verification and Windows confinement remain open.