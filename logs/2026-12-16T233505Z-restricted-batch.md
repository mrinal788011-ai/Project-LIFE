# Restricted receiver batch | 2026-12-16 23:35:05 UTC

[Implementation and tests](https://github.com/mrinal788011-ai/Project-LIFE/commit/2d498722c242a175274d6d0dcde0f6553ff3759e) · [Python resource limits](https://docs.python.org/3/library/resource.html) · [Prior single-decision baseline](https://github.com/mrinal788011-ai/Project-LIFE/commit/9de9c46e7e764baf104ee5db45e392fae8ba8894)

One explicitly armed worker now handles one through six independent, already available reports. Ordered action bits fit within the existing exit-status channel. Each invocation uses the existing filter, CPU and memory limits. Sequential feedback decisions still require a new observation.

Four paired Linux trials, six decisions each, alternated execution order. Six single launches versus one batch in milliseconds: seed 3 803.9/120.7; seed 19 825.7/121.7; seed 71 753.9/137.8; seed 83 786.3/140.0. Both paths matched all 24 scripted actions. Saved tests for sizes, invalid input, baseline and latch passed (2 tests in 2.141 s); matched file/network denial regression passed (0.264 s).

Disposable modified worker fixtures exercised individual limits: an 80 MiB allocation after installing the 64 MiB address-space limit and before seccomp raised MemoryError; a filtered busy loop under the one CPU-second limit returned 137 after 1.217 s wall time; an explicit stop interrupted a separate live loop and blocked relaunch. Timings describe this runner only. Fixed scripted worker; no persistent execution. Next integrate the restricted receiver with a finite evaluation of learned messages and verify native Windows denial controls. Persistent release blocked.
