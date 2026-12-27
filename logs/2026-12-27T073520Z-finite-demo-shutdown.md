# Finite demo requires confirmed shutdown before emitting a recording

2026-12-27 07:35:20 UTC. A real one-tick segment with an injected unconfirmed final audit outcome reproduced missing rejection. The CLI now checks shutdown confirmation before writing stdout. A separate injected launch failure leaves the supervisor latched with one stop audit entry and no output. All four CLI tests passed on Linux (0.892 s) and Windows (1.033 s), including exact comparison against the reference at three seed/step combinations. [Implementation](https://github.com/mrinal788011-ai/Project-LIFE/commit/236b60cbca263be76e853c298c249a80b95f522f).

The Windows isolation trial still recorded one matching outbound permit and zero blocks. Next milestone is a verified deny on the restricted worker while its unrestricted control succeeds. Persistent release remains blocked. [Windows results](https://github.com/mrinal788011-ai/Project-LIFE/actions/runs/52075756980/job/161020653307).
