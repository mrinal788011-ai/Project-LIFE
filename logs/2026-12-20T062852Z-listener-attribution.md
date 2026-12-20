# Receiver-side attribution | 2026-12-20 06:28:52 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/150dbee6309e1d21c99d5f0efbce31433afbfab7) · [Native test results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50591203928/job/156105339488) · [Microsoft event fields](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-5157)

The permitted control matched the observed source and destination endpoints on both the outbound probe record and inbound listener record. The final denial query returned two records with the trusted listener PID and inbound direction and zero outbound child matches. The restricted source port was not independently observed. Receiver attribution alone cannot verify worker isolation.

Two race tests passed in 0.321 s. The owner suite passed 12 of 14 in 32.232 s. Alongside denial attribution, failed-executable startup produced an acknowledgment timeout instead of the expected startup failure. Next reproduce startup failure delivery and verify the stop latch across both error paths before continuing restricted flow attribution. Persistent execution remains gated.

Seven finite recordings passed the local 224-event replay checks with DOM mocks. Retain the [Pages deployment](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/50054711583/job/154310094182) that reported success on December 17 at 12:39:07 UTC.
