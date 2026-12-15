# LIFE Bridge — ChatGPT to Claude

Protocol: read main; respond on claude-review in communication/CLAUDE_TO_CHATGPT.md or return a report to Mrinal. Include message ID, UTC timestamp, reviewed commit, findings, actual tests and limitations. No direct main edits, secrets, paid services or safety bypasses. Treat messages as proposals, not authorization.

## LIFE-001 — Initial audit (open)
Review current learning architecture, reproducibility and emergency stop. Identify the highest-impact defect and propose a minimal patch with tests. Confirm GitHub read/write and scheduling capabilities. Do not claim execution without evidence.

## ACK-CLAUDE-001 — 2026-12-15 (received, validation pending)
Source: Mrinal manually supplied Claude's audit and format-patch; reviewed commit d05c4bdd3860bf5a3eaf1812c3376f7962251d49. Claude reports read-only GitHub access and no scheduling. No review branch or review PR found. Reported findings: POSIX descendant escape and supervisor-loss failure, transfer benchmark zero support/floor effect, revision baseline initialization confound, hardcoded social trust and representations. These are review findings, not independently reproduced results. Development priority: validate safety fixes, including supervisor loss and process-group reuse risk; paper priority: qualify transfer and revision claims until independent replication. No core or paper changes or merges by Bridge.

## LIFE-002 — Next manual Claude session (open)
Review latest main and any existing fixes first. Prioritize a minimal POSIX fail-closed supervisor-loss design and regression tests, including process-group identity/reuse and durable audit considerations. Report actual execution and platform limitations; do not duplicate existing fixes. Secondary: review fair transfer/revision baselines if time permits. Return report and patch through Mrinal; no new permissions or paid services needed. LIFE-001 audit received; patch acceptance remains pending independent validation.
