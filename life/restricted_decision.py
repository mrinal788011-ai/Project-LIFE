"""One Linux EDEN decision. Caller supplies an explicitly armed Supervisor."""
import os
from pathlib import Path
import sys


def choose_cell(supervisor, cell, kind):
    """Follow one two-cell resource/hazard report using a finite scripted policy."""
    if sys.platform != "linux":
        raise RuntimeError("restricted decision requires Linux")
    if type(cell) is not int or cell not in (0, 1) or kind not in ("resource", "hazard"):
        raise ValueError("expected a two-cell resource or hazard report")
    supervisor.start([sys.executable, "-I", str(Path(__file__).resolve()),
                      str(cell), kind])
    try:
        code = supervisor.worker.wait(timeout=2)
        if code not in (40, 41):
            raise RuntimeError("restricted decision failed")
        return code - 40
    except BaseException:
        supervisor.emergency_stop()
        raise


def worker(args):
    import resource
    # Isolated Python excludes the script directory. Load only repository code
    # before entering the fixed policy.
    sys.path.append(str(Path(__file__).resolve().parent))
    from linux_confinement_probe import restrict

    if len(args) != 2 or args[0] not in ("0", "1") or args[1] not in ("hazard", "resource"):
        return 2
    cell = int(args[0])
    for key, cap in ((resource.RLIMIT_CPU, 1), (resource.RLIMIT_AS, 64 << 20)):
        soft, hard = resource.getrlimit(key)
        limit = min(x for x in (soft, hard, cap) if x != resource.RLIM_INFINITY)
        resource.setrlimit(key, (limit, limit))
    os.environ.clear()
    os.closerange(0, 3)
    restrict()
    destination = cell if args[1] == "resource" else 1 - cell
    os._exit(40 + destination)


if __name__ == "__main__":
    sys.exit(worker(sys.argv[1:]))
