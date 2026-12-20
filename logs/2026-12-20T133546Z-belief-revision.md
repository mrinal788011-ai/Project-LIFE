# Receiver belief revision replay | 2026-12-20 13:35:46 UTC

[Implementation and replay regression](https://github.com/mrinal788011-ai/Project-LIFE/commit/fcfedc83400791f58f1851c41e6e7bd14cfbb953) · [Social learning roadmap](../docs/EDEN_SOCIAL_LEARNING.md)

Each finite trial event now records the receiver's belief immediately before directly observing the visited cell and the resulting belief with source and simulation tick. The replay displays both. Across seeds 300–331, each of honest, shuffled and silent ran 32 ticks per seed. Of 1,024 shuffled ticks, 259 contradicted delivered testimony and replaced it with direct observation. Honest and silent had zero contradicted claims. These measurements describe the existing scripted receiver update, not a learned trust policy. Replay tests independently reconstructed both agents' local memories for 224 events across seven recordings.

Persistent release remains gated by the [outstanding native outbound isolation failure](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50619575871/job/156193915642). No new Windows test was run. Next separate direct outbound enforcement from receiver-side filtering on a trusted local fixture. Retain the [Pages snapshot](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50054711583/job/154310094182) deployed December 17 at 12:39:07 UTC.
