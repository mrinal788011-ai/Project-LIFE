# Windows stop latency during a trusted worker launch

2026-12-20 17:34:05 UTC. [Workflow change](https://github.com/mrinal788011-ai/Project-LIFE/commit/8363352089016666aa5d9af0f04fdd43105057bc) and [native results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50657349482/job/156312144381). After passing race checks the workflow now collects the independent latency measurement even when the isolation test fails. The failing isolation assertion still fails the job.

Forty samples per injected spawn delay. Caller p95 at 0, 25 and 75 ms delays was 1.659, 27.776 and 77.878 ms respectively. Maximum was 78.576 ms. Every sample checked worker exit and latch state. Hosted Windows Server measurements do not establish laptop timing. Both race tests passed in 0.261 s. The owner suite passed 13 of 14 in 29.347 s. A loopback timeout lacked a matching outbound denial, so persistent release stays gated pending independent outbound enforcement evidence.

Seven finite replay recordings passed the 224-event Node check. [Previous deployed snapshot](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50650444155).
