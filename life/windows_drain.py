"""Supervisor-owned Windows job for confirming exit before reuse."""
import ctypes
from ctypes import wintypes as w
import time


class Accounting(ctypes.Structure):
    _fields_ = [("times", ctypes.c_int64 * 4), ("faults", w.DWORD),
                ("total", w.DWORD), ("active", w.DWORD), ("terminated", w.DWORD)]


class DrainJob:
    def __init__(self, pid):
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)

        def bind(name, result, *args):
            function = getattr(kernel, name)
            function.restype = result
            function.argtypes = args
            return function

        create = bind("CreateJobObjectW", w.HANDLE, w.LPVOID, w.LPCWSTR)
        open_process = bind("OpenProcess", w.HANDLE, w.DWORD, w.BOOL, w.DWORD)
        assign = bind("AssignProcessToJobObject", w.BOOL, w.HANDLE, w.HANDLE)
        self.close_handle = bind("CloseHandle", w.BOOL, w.HANDLE)
        self.query = bind("QueryInformationJobObject", w.BOOL, w.HANDLE, ctypes.c_int,
                          w.LPVOID, w.DWORD, w.LPVOID)
        self.terminate = bind("TerminateJobObject", w.BOOL, w.HANDLE, w.UINT)
        self.handle = create(None, None)
        if not self.handle:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            process = open_process(0x0101, False, pid)  # SET_QUOTA | TERMINATE
            if not process:
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                if not assign(self.handle, process):
                    raise ctypes.WinError(ctypes.get_last_error())
            finally:
                self.close_handle(process)
        except BaseException:
            self.close()
            raise

    def active(self):
        info = Accounting()
        if not self.query(self.handle, 1, ctypes.byref(info), ctypes.sizeof(info), None):
            raise ctypes.WinError(ctypes.get_last_error())
        return info.active

    def drain(self):
        if self.active():
            if not self.terminate(self.handle, 125):
                raise ctypes.WinError(ctypes.get_last_error())
            deadline = time.perf_counter() + 1.5
            while self.active():
                if time.perf_counter() >= deadline:
                    raise TimeoutError("Windows job still has active processes")
                time.sleep(0.005)

    def close(self):
        if self.handle:
            self.close_handle(self.handle)
            self.handle = None
