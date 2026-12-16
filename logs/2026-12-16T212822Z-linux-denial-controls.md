# Matched Linux confinement controls | 2026-12-16 21:28:22 UTC

[Implementation and regression](https://github.com/mrinal788011-ai/Project-LIFE/commit/7413659e06d1017ab64500fcd841d1de847c082f) · [Kernel seccomp filter documentation](https://docs.kernel.org/userspace-api/seccomp_filter.html) · [libseccomp](https://github.com/seccomp/libseccomp)

Five matched pairs of fresh Linux x86-64 Python processes produced compute=55. All five ordinary controls read the disposable marker, wrote a new file and delivered one byte to a loopback listener. All five restricted children returned EPERM on those operations. Each parent independently verified absence of the output file and timed out waiting for a connection. The saved regression repeated the pair successfully in 0.275 s. Reproduce with python tests/test_linux_confinement.py -v (requires libseccomp.so.2). No external network target used.

The filter is loaded after trusted interpreter startup and before fixed computation. The fixture has closed inherited descriptors except standard streams. It is a standalone acceptance fixture, not a general-purpose sandbox or an integrated agent launch. No Windows denial or persistent-world release claimed. Next route a fixed NPC decision through a supervised restricted worker and bound input, output, CPU and memory; native Windows denial controls remain open.
