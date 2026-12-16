"""Finite Linux acceptance fixture. Run in a fresh child with only standard streams."""
import ctypes
import errno
import json
import os
import socket
import sys


def restrict():
    lib = ctypes.CDLL("libseccomp.so.2")
    ptr = ctypes.c_void_p
    uint = ctypes.c_uint
    lib.seccomp_init.argtypes = [uint]
    lib.seccomp_init.restype = ptr
    lib.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    lib.seccomp_rule_add.argtypes = [ptr, uint, ctypes.c_int, uint]
    lib.seccomp_load.argtypes = [ptr]
    lib.seccomp_release.argtypes = [ptr]
    deny = 0x00050000 | errno.EPERM
    allow = 0x7fff0000
    ctx = lib.seccomp_init(deny)
    if not ctx:
        raise RuntimeError("seccomp initialization failed")
    try:
        for name in (b"write", b"close", b"exit", b"exit_group", b"brk", b"munmap",
                     b"rt_sigreturn", b"futex"):
            number = lib.seccomp_syscall_resolve_name(name)
            if number < 0 or lib.seccomp_rule_add(ctx, allow, number, 0) != 0:
                raise RuntimeError("failed to configure syscall policy")
        if lib.seccomp_load(ctx) != 0:
            raise RuntimeError("kernel refused syscall policy")
    finally:
        lib.seccomp_release(ctx)


def observe(operation):
    try:
        operation()
    except PermissionError as error:
        if error.errno == errno.EPERM:
            return "denied"
        raise
    return "allowed"


def main(mode, root, port):
    def read():
        with open(root + "/input", "rb") as stream:
            if stream.read(1) != b"L":
                raise ValueError("invalid fixture")

    def write():
        with open(root + "/output", "xb") as stream:
            stream.write(b"L")

    def connect():
        with socket.socket() as peer:
            peer.settimeout(1)
            peer.connect(("127.0.0.1", port))
            peer.sendall(b"L")

    if mode == "restricted":
        restrict()
    elif mode != "control":
        raise ValueError("expected restricted or control")
    report = dict(compute=sum(range(11)), read=observe(read), write=observe(write),
                  loopback=observe(connect))
    os.write(1, json.dumps(report).encode() + b"\n")
    os._exit(0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]))
