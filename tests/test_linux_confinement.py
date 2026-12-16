"""Matched positive and denial controls for the finite Linux confinement probe."""
import ctypes.util
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest


@unittest.skipUnless(sys.platform.startswith("linux") and ctypes.util.find_library("seccomp"),
                     "requires Linux and libseccomp")
class ConfinementTest(unittest.TestCase):
    def test_matched_controls(self):
        probe = Path(__file__).resolve().parents[1] / "life" / "linux_confinement_probe.py"
        for mode in ("control", "restricted"):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as directory, socket.socket() as listener:
                root = Path(directory)
                (root / "input").write_bytes(b"L")
                listener.bind(("127.0.0.1", 0))
                listener.listen(1)
                listener.settimeout(.2)
                child = subprocess.run(
                    [sys.executable, "-I", probe, mode, directory, str(listener.getsockname()[1])],
                    stdin=subprocess.DEVNULL, capture_output=True, close_fds=True,
                    check=True, timeout=3)
                access = "allowed" if mode == "control" else "denied"
                self.assertEqual(json.loads(child.stdout), dict(compute=55, read=access,
                                 write=access, loopback=access))
                if mode == "control":
                    self.assertEqual((root / "output").read_bytes(), b"L")
                    with listener.accept()[0] as peer:
                        peer.settimeout(.2)
                        self.assertEqual(peer.recv(1), b"L")
                else:
                    self.assertFalse((root / "output").exists())
                    with self.assertRaises(TimeoutError):
                        listener.accept()


if __name__ == "__main__":
    unittest.main()
