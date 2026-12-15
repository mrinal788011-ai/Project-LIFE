# Offline decision display | 2026-12-15 20:28:16 UTC

[Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/1e14609a33120ad3daf9842d07d7c5fe0ab999fd) · [Prior import checks](2026-12-15T1928Z-observatory-import.md)

The viewer now summarizes the recorded sender, transmission decision, receiver, destination, direct observation and net points for the selected tick. Raw events remain available. Required summary fields are checked before display.

Generated seed 0 learned-mode JSON and exercised the viewer handlers in Node with simulated controls. All 32 descriptions and raw events matched the recording (24 reports, eight silent decisions). Removing the receiver invalidated the recording and cleared the summary. No failed assertions.

Native verification remains pending. System Chromium lacked a binary; Qt offscreen initialization first failed to locate its plugin, and a dummy X server could not establish listening sockets. Automatic review rejected the Slicer-based browser test because Slicer attempted an unnecessary external HTTPS connection. No browser test pass claimed. Next verify the file picker and keyboard timeline in a network-isolated standalone browser. Integrated-world replay and worker confinement remain open.