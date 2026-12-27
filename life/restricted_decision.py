"""Bounded Linux EDEN decisions. Caller supplies an explicitly armed Supervisor."""
import os
from pathlib import Path
import sys


def choose_cell(supervisor, cell, kind):
    """Follow one two-cell resource/hazard report using a finite scripted policy."""
    return choose_cells(supervisor, [(cell, kind)])[0]


def choose_cells(supervisor, reports):
    """Resolve up to six independent reports in order using one exit-status byte."""
    if not isinstance(reports, (tuple, list)) or not 1 <= len(reports) <= 6:
        raise ValueError("expected one to six reports")
    if sys.platform != "linux":
        raise RuntimeError("restricted decision requires Linux")
    args = []
    for cell, kind in reports:
        if type(cell) is not int or cell not in (0, 1) or kind not in ("resource", "hazard"):
            raise ValueError("expected a two-cell resource or hazard report")
        args.extend((str(cell), kind))
    count = len(args) // 2
    receipt = supervisor.start([sys.executable, "-I", str(Path(__file__).resolve()), *args])
    try:
        worker, _ = receipt
        code = worker.wait(timeout=2)
        if not 40 <= code < 40 + (1 << count):
            raise RuntimeError("restricted decision failed")
        decisions = [((code - 40) >> index) & 1 for index in range(count)]
        return supervisor.commit_if_current(receipt, lambda: decisions, expected_returncode=code)
    except BaseException:
        supervisor.emergency_stop(only_if_current=receipt)
        raise


def worker(args):
    import resource
    # Isolated Python excludes the script directory. Load only repository code
    # before entering the fixed policy.
    sys.path.append(str(Path(__file__).resolve().parent))
    from linux_confinement_probe import restrict

    if not 2 <= len(args) <= 12 or len(args) % 2:
        return 2
    reports = list(zip(args[::2], args[1::2]))
    if any(cell not in ("0", "1") or kind not in ("resource", "hazard")
           for cell, kind in reports):
        return 2
    for key, cap in ((resource.RLIMIT_CPU, 1), (resource.RLIMIT_AS, 64 << 20)):
        soft, hard = resource.getrlimit(key)
        limit = min(x for x in (soft, hard, cap) if x != resource.RLIM_INFINITY)
        resource.setrlimit(key, (limit, limit))
    os.environ.clear()
    os.closerange(0, 3)
    restrict()
    result = 0
    for index, (cell, kind) in enumerate(reports):
        destination = int(cell) if kind == "resource" else 1 - int(cell)
        result |= destination << index
    os._exit(40 + result)


if __name__ == "__main__":
    sys.exit(worker(sys.argv[1:]))
