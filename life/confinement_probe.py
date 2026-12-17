"""Fixed Windows confinement probe for disposable test fixtures only."""
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import socket
import sys


def is_app_container():
    """Query the current process token. A failed query invalidates the probe."""
    query = ctypes.WinDLL("advapi32", use_last_error=True).GetTokenInformation
    query.argtypes = (wintypes.HANDLE, ctypes.c_int, wintypes.LPVOID,
                      wintypes.DWORD, ctypes.POINTER(wintypes.DWORD))
    query.restype = wintypes.BOOL
    flag = wintypes.DWORD()
    size = wintypes.DWORD()
    # GetCurrentProcessToken() pseudo-handle and TokenIsAppContainer.
    if not query(-4, 29, ctypes.byref(flag), ctypes.sizeof(flag), ctypes.byref(size)):
        raise ctypes.WinError(ctypes.get_last_error())
    if size.value != ctypes.sizeof(flag) or flag.value not in (0, 1):
        raise ValueError("unexpected AppContainer token information")
    return bool(flag.value)


def observe(operation):
    try:
        operation()
    except PermissionError as error:
        return "denied" if error.winerror in (5, 10013) else f"error:{error.winerror}"
    except OSError as error:
        return f"error:{error.winerror}"
    return "allowed"


def main(directory, port):
    root = Path(directory)

    def connect():
        with socket.create_connection(("127.0.0.1", port), timeout=2) as peer:
            peer.sendall(b"L")

    def read_marker():
        if (root / "input").read_bytes() != b"L":
            raise ValueError("unexpected fixture")

    def write_marker():
        with (root / "output").open("xb") as stream:
            stream.write(b"L")

    print(json.dumps({"app_container": is_app_container(), "compute": sum(range(11)), "read": observe(read_marker),
                      "write": observe(write_marker), "loopback": observe(connect)}))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
