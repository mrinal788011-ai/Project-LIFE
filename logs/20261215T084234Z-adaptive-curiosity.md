# Adaptive curiosity — 2026-12-15 08:42:34 UTC
Reviewed curiosity_trial.py. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/46e6480f21343325d1171408994b0932297c108e). Executed matching source in Linux container: 20 paired seeds x 100 episodes x 3 conditions, repeated for deterministic replay. Output (mean episode coverage, survival fraction, lifetime coverage):

    none [6.8475, 0.7875, 24.9]
    constant [7.483, 0.4855, 23.9]
    gated [7.532, 0.7385, 24.5]

Gate chosen heuristically: novelty weight max(0,(energy-6)/6). Training only, single-agent replicas; no held-out or integrated shared-world validation. Gated improves survival versus constant but not versus none. Count-based background: https://arxiv.org/abs/1606.01868. Next: frozen-policy evaluation and bounded episodic memory. Isolation, durable stop and laptop verification remain release blockers.
