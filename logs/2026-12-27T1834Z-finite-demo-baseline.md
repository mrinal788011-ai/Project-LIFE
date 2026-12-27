# Eight-seed finite CLI verification

2026-12-27 18:34 UTC. On Linux with Python 3.12.16, python -m life.benchmark_finite_demo matched the reference events and checkpoint on seeds 3100–3107, 32 ticks each. Median end-to-end CLI latency was 641.04 ms and maximum was 958.59 ms. These timings describe this runner. The life unittest suite passed 13 and skipped 14 native Windows tests. An earlier discovery pattern under life selected zero EDEN tests.

[Measured revision](https://github.com/mrinal788011-ai/Project-LIFE/commit/be3e080ae0e981f3f946e81fb7fa5f8fd92269b9). The [Windows owner suite](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52145279179) remains failed. Next milestone is verified Windows outbound denial before persistent release.
