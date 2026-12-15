# Adaptive curiosity reproduction — 2026-12-15
Source: life/adaptive_curiosity.py, implementation commit 46e6480f21343325d1171408994b0932297c108e. Copied fetched source verbatim to adaptive.py; git hash-object adaptive.py returned 745914b04c45688ee47ae66fc24001622f7388a3, matching fetched blob. Python 3.13.5, Linux container.
Commands: git hash-object adaptive.py; python --version; python adaptive.py.
Raw stdout:
```
none [6.8475, 0.7875, 24.9]
constant [7.483, 0.4855, 23.9]
gated [7.532, 0.7385, 24.5]
```
All historical aggregates match; built-in replay assertion passed.
Additional command: python - with following stdin:
```python
from adaptive import trial
import statistics as s
for baseline in ('none','constant'):
 for i in (0,1):
  d=[trial(j,'gated')[i]-trial(j,baseline)[i] for j in range(20)]; m=s.mean(d); h=2.093*s.stdev(d)/20**.5; print(baseline,i,m,m-h,m+h)
```
Raw stdout:
```
none 0 0.6844999999999999 0.3805254770610961 0.9884745229389037
none 1 -0.049 -0.08260826922914877 -0.015391730770851243
constant 0 0.04899999999999984 -0.25052154405783494 0.3485215440578346
constant 1 0.253 0.18688149168707513 0.3191185083129249
```
Approximate unadjusted 95% paired t intervals across 20 seed-level means, post hoc, not confirmatory. Seed pairing does not synchronize action streams after trajectories diverge. Coverage confounded by episode length; report coverage per step and fixed-budget evaluation next. No held-out layouts, no shared-world inference.
