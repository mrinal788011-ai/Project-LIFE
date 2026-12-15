"""Fixed Windows confinement probe for disposable test fixtures only."""
import json
from pathlib import Path
import socket
import sys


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

    print(json.dumps({"compute": sum(range(11)), "read": observe(read_marker),
                      "write": observe(write_marker), "loopback": observe(connect)}))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
