# Test the candidate replay before replacement

2026-12-20 20:27:09 UTC. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/9c7df7a10ebfc12083e25cb383c595fb4f8ec94d). The builder runs the existing Node DOM suite against the staged file with a 30-second timeout before replacement. The normal build passed 224 event checks. Changing the data element ID in a scratch template made the build fail and a byte comparison confirmed the prior snapshot survived. Building now requires Node. Viewing the static recording still requires only a browser.

[Windows verification](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50657349482/job/156312144381) still lacks direct evidence of outbound enforcement. Next milestone is to verify that gate before persistent execution.
