# Equal-budget varied-layout foraging

2026-12-21 05:31:59 UTC. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/f9c20119a21d04f92637159488804ddaa49d6e64). The bounded shared trial cycles through consecutive training seeds and rejects held-out food placements matching any training placement.

CPU experiment: run(seed, 80, local=True, layout_seed=17, training_layouts=n, evaluation_layout=layout, scripted=control) for seeds 41,52,63 and layouts 500 through 511. Ten frozen episodes per pair, 360 per condition, three items available per episode. Adam/Eve totals: single layout 357/316 (1.869 items per episode), eight layouts 190/211 (1.114), scripted adjacent-food control 511/553 (2.956). Four rejection checks passed (zero, 33, missing seed, overlapping geometry). Benchmark plus checks took 0.822 seconds on this executor. This finite local-observation trial measures pickup only. The varied training condition regressed and did not meet the scripted baseline. Next compare learning coverage at fixed total interaction counts before adopting a curriculum.

Windows direct outbound isolation remains open. [Prior Windows verification](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50657349482/job/156312144381). Persistent release remains gated. Static Observatory replays the separate social experiment.
