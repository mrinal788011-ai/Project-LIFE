# Sender decision evidence | 2026-12-15 18:34:12 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/2b7fbc648e53e41b56c026d3f97b282790291739) · [Previous transfer benchmark](2026-12-15T1728Z-held-out-reporting.md)

The two-cell trial records the sender even on silent ticks, plus its two prior cumulative reward totals in learned mode. Each pair is captured before the current action earns reward. Scripted policies have no learned totals; older records render missing fields as unrecorded.

CPU validation used training seeds 220–239, with each evaluation seed offset by 90, prices 25 and 75, and 32 held-out ticks per pair and price. Rebuilt each sender's totals from training outcomes, checked each training prefix, parsed the generated HTML table with HTMLParser, and compared displayed totals and transmissions with the independently reconstructed decision. All 1280 evaluation rows passed in 0.153 s including generation and parsing. CLI output matched the renderer. This measures replay fidelity rather than NPC performance. No failed assertions.

Milestone: standalone replay shows measured decision inputs. Main Observatory ingestion, integrated-world execution and browser verification remain pending. Next consume these bounded records in the main local observer. Windows confinement and POSIX supervisor-loss verification remain release blockers.