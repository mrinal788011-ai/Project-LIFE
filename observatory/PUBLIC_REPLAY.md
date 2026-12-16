# Public EDEN Observatory

The site at `docs/index.html` is a self-contained, static replay of actual Python output. GitHub Pages can serve it free: repository Settings → Pages → Deploy from a branch → main → /docs → Save. The expected URL after successful deployment is https://mrinal788011-ai.github.io/Project-LIFE/. The previous offline import viewer is unchanged.

From a clean checkout of the intended simulation revision:

```sh
python observatory/build_public_replay.py
node observatory/test_public_replay.cjs
```

Commit the regenerated `docs/index.html` with any relevant log changes. This short, finite build can be run during an existing development session; it does not run workers continuously or change simulation state. The page is an as-of snapshot; reload after GitHub Pages finishes deploying changes. Each recording embeds its generating command, source Git blob, SHA-256 of original JSON stdout, and full parsed raw events. The six matched seed-0 recordings each have 32 ticks, cost 10 points per report; held-out learned mode uses separate training seed 42. No statistical generalization is claimed.

A downloaded `docs/index.html` opens offline without external assets. No network connections, external JS, telemetry subscriptions or worker control are present. Stop replay freezes only the visualization. Actual supervisor emergency stop remains a separate safety system, not exposed here.

Verification on 2026-12-16: Python executed all six trial commands; source Git blob matched the repository; Node DOM-mock assertions verified all 192 displayed event objects, cumulative points, cell observations, step/seek/play/stop and JSON export. Native Playwright/Chromium launch failed because the wrapper's chromium binary was missing. Do not treat DOM mocks as a native browser test. This is an intentionally tiny two-cell world, not the integrated Earth-like world.
