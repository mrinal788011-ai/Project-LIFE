# Inspect a supervised demo recording offline

2026-12-26 20:26:53 UTC. Generate a recording with `python -m life.finite_demo --reset --seed 1800 --steps 32 > replay.json`. Open observatory/index.html locally and select replay.json. The viewer checks the checkpoint schema, length, seed and event fields. [Implementation and regression](https://github.com/mrinal788011-ai/Project-LIFE/commit/16ed3dbd63a9017c327ea9197d7a48b631003c39).

The Node DOM-mock test invoked the finite CLI and compared all 32 displayed event records with its stdout. Changing the seed or ending tick disabled the slider and cleared the prior event. Next verify local file selection and keyboard inspection in a browser. Windows outbound isolation still blocks persistent release. [Windows CI](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/51997283905/job/160769022741).
