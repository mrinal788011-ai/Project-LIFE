# Windows identifies AppContainerLoopback in the probe audit

2026-12-26 02:34:07 UTC. Both matched outbound permits resolved on the same hosted runner to AppContainerLoopback from FWPM_PROVIDER_MPSSVC_WF, filter 79981 at layer 48. The owner suite ran 14 tests in 31.380 s and failed its zero-outbound-permits assertion. An outbound permit alone does not establish a successful connection. Zero-delay stop p95 was 1.922 ms across 40 calls. [Diagnostic implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/e92e2746af304a8e952a43a9b9199d45c3af784b) · [Windows results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/51884545379/job/160411535902).

Persistent release stays blocked. Next evaluate a worker-scoped outbound deny with a matched positive control and unchanged denial assertion. Host policy changes requiring new permissions need approval.
