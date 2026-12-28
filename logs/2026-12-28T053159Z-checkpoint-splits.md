# All interior checkpoint splits matched the uninterrupted finite demo

2026-12-28 05:31:59 UTC. Ran python -m life.benchmark_checkpoint_splits on CPU with seed 3108, outside the existing latency panel (3100–3107). All 31 prefix records and resumed suffixes matched their respective slices of the 32-tick CLI reference. Every resumed final checkpoint matched. The 63 explicit CLI launches included one complete reference run. End-to-end resume latency median 236.962 ms, maximum 328.370 ms on this Linux runner. All 15 finite CLI and storage tests passed. [Reproducible benchmark](https://github.com/mrinal788011-ai/Project-LIFE/commit/de1ad45ab48a051cd844322f7180ffdd23d6747a).

This measures explicit resume on one seed. Target-laptop timings and native outbound denial remain outstanding. Next safety milestone is verified sender-side denial on Windows. [Last native containment run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52225210314).
