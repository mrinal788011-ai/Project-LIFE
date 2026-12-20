# Native Windows connection audit | 2026-12-20 00:35:59 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/9c741c5b84e48d39dccdb71f6099e4b588101434) · [Native Windows result](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50560063930/job/156008352694) · [Microsoft auditpol set](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol-set)

The disposable hosted runner enabled failure auditing for Filtering Platform Connection before the child launch and ran the registered cleanup successfully. Two earlier native runs exposed extra CSV rows and an empty trailing column. The fixture now selects the subcategory GUID and checks its named inclusion setting before changing it.

2 race tests passed in 0.290 s. The owner suite ran 14 tests in 24.405 s with one failure. The unrestricted control delivered the marker. Restricted file checks passed and the listener remained empty, but the child timed out and the scoped query matched zero outbound 5157 records with failure auditing active. Windows network isolation remains unverified. Next distinguish audit delivery delay from event selection with bounded, scoped diagnostics on the disposable runner. Persistent execution remains gated.

Local static replay acceptance passed across seven recordings and 224 events with DOM mocks. Keep the last successful public snapshot while native acceptance fails. [Pages deployment, 2026-12-17 12:39:07 UTC](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50054711583/job/154310094182).
