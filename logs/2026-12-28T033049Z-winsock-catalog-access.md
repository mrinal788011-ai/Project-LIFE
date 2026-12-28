# Windows denied the restricted probe query access to the protocol catalog key

2026-12-28 03:30:49 UTC. [Probe change](https://github.com/mrinal788011-ai/Project-LIFE/commit/a9649ed7cde7f619e46711bce19807faab213429) compares KEY_QUERY_VALUE open results on the fixed Protocol_Catalog9 registry key. It reads no values. [Native run](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52217260326) recorded control=0 (success), restricted=2 (encoded access-denied category) after WSAStartup returned 10107. The control TCP round trip succeeded. This establishes a concrete access difference; it does not prove causation or sender-side network denial. The containment gate remains failed. Linux supervisor discovery passed 13 with 14 native skips.

Next milestone: correlate startup with a trusted trace limited to the fixture process and catalog path, retaining aggregate results only. Keep existing permissions and persistent release gate intact.
