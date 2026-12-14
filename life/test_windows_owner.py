import ctypes
from ctypes import wintypes as w
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest


@unittest.skipUnless(sys.platform == "win32", "requires native Windows")
class OwnerLoss(unittest.TestCase):
    def test_abrupt_owner_loss_terminates_two_live_generations(self):
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
        kernel.OpenProcess.restype = w.HANDLE
        kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
        kernel.WaitForSingleObject.restype = w.DWORD
        kernel.CloseHandle.argtypes = [w.HANDLE]
        child = "import time; time.sleep(20)"
        worker = ("import os, pathlib, subprocess, sys, time; "
                  "p = subprocess.Popen([sys.executable, '-c', sys.argv[2]]); "
                  "pathlib.Path(sys.argv[1]).write_text(f'{os.getpid()} {p.pid}'); time.sleep(20)")
        with tempfile.TemporaryDirectory() as directory:
            ready = Path(directory) / "pids"
            owner = subprocess.Popen([sys.executable, str(Path(__file__).with_name("windows_owner.py")),
                                      sys.executable, "-c", worker, str(ready), child])
            handles = []
            try:
                deadline = time.monotonic() + 8
                while not ready.exists() or not ready.stat().st_size:
                    self.assertIsNone(owner.poll())
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(0.01)
                for pid in map(int, ready.read_text().split()):
                    handle = kernel.OpenProcess(0x100000, False, pid)
                    self.assertTrue(handle)
                    handles.append(handle)
                    self.assertEqual(kernel.WaitForSingleObject(handle, 0), 258)
                self.assertEqual(len(handles), 2)
                start = time.perf_counter()
                owner.kill()
                for handle in handles:
                    self.assertEqual(kernel.WaitForSingleObject(handle, 2000), 0)
                elapsed = time.perf_counter() - start
                self.assertLess(elapsed, 2)
                print(f"Owner kill to both confirmed exits: {elapsed*1000:.3f} ms")
            finally:
                owner.kill()
                owner.wait(timeout=5)
                for handle in handles:
                    kernel.CloseHandle(handle)
