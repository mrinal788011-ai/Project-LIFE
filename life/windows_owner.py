"""Run a trusted command in a dedicated Windows owner process and lifetime job."""
import ctypes
from ctypes import wintypes as w
import os
import threading
import subprocess
import sys


class BasicLimits(ctypes.Structure):
    _fields_ = [("process_time", ctypes.c_int64), ("job_time", ctypes.c_int64),
                ("flags", w.DWORD), ("min_ws", ctypes.c_size_t),
                ("max_ws", ctypes.c_size_t), ("processes", w.DWORD),
                ("affinity", ctypes.c_size_t), ("priority", w.DWORD),
                ("scheduling", w.DWORD)]


class CpuRate(ctypes.Structure):
    _fields_ = [("flags", w.DWORD), ("rate", w.DWORD)]


class ExtendedLimits(ctypes.Structure):
    _fields_ = [("basic", BasicLimits), ("io_counters", ctypes.c_uint64 * 6),
                ("process_memory", ctypes.c_size_t), ("job_memory", ctypes.c_size_t),
                ("peak_process_memory", ctypes.c_size_t), ("peak_job_memory", ctypes.c_size_t)]


def run(command, *, supervised=False, receipt=None):
    # Only call in a dedicated owner process. Its exit closes the last job handle.
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)

    def bind(name, result, *arguments):
        function = getattr(kernel, name)
        function.restype = result
        function.argtypes = arguments
        return function

    create = bind("CreateJobObjectW", w.HANDLE, w.LPVOID, w.LPCWSTR)
    configure = bind("SetInformationJobObject", w.BOOL, w.HANDLE, ctypes.c_int, w.LPVOID, w.DWORD)
    assign = bind("AssignProcessToJobObject", w.BOOL, w.HANDLE, w.HANDLE)
    current = bind("GetCurrentProcess", w.HANDLE)
    close = bind("CloseHandle", w.BOOL, w.HANDLE)
    job = create(None, None)
    if not job:
        raise ctypes.WinError(ctypes.get_last_error())
    limits = ExtendedLimits()
    limits.basic.flags = 0x2000 | 0x0008 | 0x0200  # Kill on close, active process and job memory limits.
    limits.job_memory = 256 * 1024 * 1024  # Aggregate committed bytes across all job members.
    limits.basic.processes = 3  # Dedicated owner, worker and one descendant.
    # Rate is in hundredths of one percent of available CPU capacity.
    # Budget roughly half a logical processor across the job on a standalone host.
    cpu = CpuRate(0x1 | 0x4, max(1, 5000 // (os.cpu_count() or 1)))
    if not (configure(job, 9, ctypes.byref(limits), ctypes.sizeof(limits))
            and configure(job, 15, ctypes.byref(cpu), ctypes.sizeof(cpu))
            and assign(job, current())):
        error = ctypes.get_last_error()
        close(job)
        raise ctypes.WinError(error)
    # Null security attributes create a non-inheritable handle. Workers inherit
    # job membership automatically, without receiving that handle.
    if supervised:
        # Require an explicit launch grant after containment is installed.
        if os.read(sys.stdin.fileno(), 1) != b"G":
            return 125
        # The supervisor owns the only writer. Its death closes the pipe even
        # if it never gets to run cleanup. The worker receives DEVNULL instead.
        def watch_supervisor():
            try:
                os.read(sys.stdin.fileno(), 1)
            finally:
                os._exit(125)

        threading.Thread(target=watch_supervisor, daemon=True).start()
    worker_env = {"SystemRoot": os.environ["SystemRoot"]} if supervised else None
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, close_fds=True,
                          env=worker_env) as worker:
        if receipt is not None:
            with open(receipt, "xb"):
                pass
        return worker.wait()


if __name__ == "__main__":
    if sys.platform != "win32" or len(sys.argv) < 2:
        sys.exit("Usage on Windows: python windows_owner.py PROGRAM [ARG ...]")
    command = sys.argv[1:]
    receipt = None
    if command[:1] == ["--outer-job"]:
        if os.read(sys.stdin.fileno(), 1) != b"A":
            sys.exit(125)
        receipt, command = command[1], command[2:]
    if command[0] in ("--supervised", "--supervised-string"):
        command = command[1] if command[0] == "--supervised-string" else command[1:]
        # Leave without racing interpreter finalization against the pipe reader.
        os._exit(run(command, supervised=True, receipt=receipt))
    sys.exit(run(command))
