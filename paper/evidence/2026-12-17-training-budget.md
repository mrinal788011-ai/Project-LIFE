# Source audit and reproduction attempt — 2026-12-17

Historical commit: 2b7fbc648e53e41b56c026d3f97b282790291739; source blob db859d8fbcfe1a4af4e36ce7ccb02a96dea88955; log blob fb1677e741a40fd02cd4db7163b5e261e5b8fe04. Current source blob 8da1d000f411fc2b73f4f21a0899853d7e196ced; roadmap blob dac728afdd7de0e25c02be9a686eff0e7d7f9a48. All retrieved through GitHub file API.

Actual shell command:
```sh
mkdir -p /tmp/life-repro; curl -fLsS --max-time 10 https://raw.githubusercontent.com/mrinal788011-ai/Project-LIFE/2b7fbc648e53e41b56c026d3f97b282790291739/life/eden_social_trial.py -o /tmp/life-repro/eden.py; git hash-object /tmp/life-repro/eden.py
```
Raw output (exit 128):
```
curl: (6) Could not resolve host: raw.githubusercontent.com
fatal: could not open '/tmp/life-repro/eden.py' for reading: No such file or directory
```
No simulation executed. Historical 1280 rows and 0.153 s remain developer-reported. Expected count 20 seed pairs × 2 costs × 32 ticks is arithmetic only. Next: materialize exact source, verify Git blob, reconstruct training prefixes and frozen totals, parse all HTML rows and compare CLI output. Preserve raw outputs and timing environment. Current source supports training_ticks 16/32/64; callback not forwarded to recursive training. This is source inspection, not a measured result. Proposed paired comparisons use seed pairs as units, not ticks; report failures and confidence intervals, no release threshold.

Literature: Leibo et al., ICML 2021, PMLR 139:6187–6199, https://proceedings.mlr.press/v139/leibo21a.html ; publisher and original paper sections 2–4 verified. Prior art only.
