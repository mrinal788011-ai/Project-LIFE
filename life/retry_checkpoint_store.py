"""Caller-owned storage for a single writer's finite retry checkpoint."""
import json
import os
import stat
from pathlib import Path
import tempfile
import sys

from .retry_checkpoint import advance


def save(path, checkpoint, *, publish=None):
    _, validated = advance(checkpoint, 0)
    path = Path(path)
    staged = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         delete=False) as stream:
            staged = Path(stream.name)
            json.dump(validated, stream)
            stream.flush()
            os.fsync(stream.fileno())
        if publish is None:
            os.replace(staged, path)
        else:
            publish(lambda: os.replace(staged, path))
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def _unique_fields(pairs):
    fields = {}
    for name, value in pairs:
        if name in fields:
            raise ValueError("duplicate checkpoint field")
        fields[name] = value
    return fields


def load(path):
    def open_cursor(filename, flags):
        return os.open(filename, flags | getattr(os, "O_NONBLOCK", 0))

    with open(path, "rb", opener=open_cursor) as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("checkpoint must be a regular file")
        data = stream.read(513)
    if len(data) > 512:
        raise ValueError("checkpoint exceeds 512 bytes")
    _, checkpoint = advance(json.loads(data.decode("utf-8"), object_pairs_hook=_unique_fields), 0)
    return checkpoint

def launch_segment(supervisor, path, steps, *, stdout=None):
    """Explicitly launch a read-only segment using the caller's existing supervisor."""
    checkpoint = load(path)
    start = checkpoint["next_tick"]
    if type(steps) is not int or not 1 <= steps <= 32 - start:
        raise ValueError("segment must fit the remaining trial")
    script = Path(__file__).with_name("retry_checkpoint.py").resolve()
    return supervisor.start([sys.executable, "-I", "-B", str(script), str(checkpoint["seed"]),
                      str(start), str(steps)], stdout=stdout)


def accept_segment(path, start, steps, output, returncode, *, publish=None, return_record=False):
    """Single-writer caller supplies the completed worker's status and binary stdout."""
    if type(returncode) is not int or returncode != 0:
        raise ValueError("segment completion unconfirmed")
    if type(steps) is not int or steps < 1:
        raise ValueError("segment must advance at least one tick")
    events, end = advance(start, steps)
    if load(path) != start:
        raise ValueError("saved cursor changed")
    expected = json.dumps({"events": events, "checkpoint": end}).encode("ascii")
    # Read only the known record length plus room for CRLF and one trailing byte.
    record = output.read(len(expected) + 3)
    if record not in (expected + b"\n", expected + b"\r\n"):
        raise ValueError("segment output differs from expected record")
    save(path, end, publish=publish)
    return (end, record) if return_record else end

def accept_supervised_segment(supervisor, receipt, path, start, steps, output, *, return_record=False):
    """Publish a verified result only while its original launch is still valid."""
    worker, _ = receipt
    return accept_segment(path, start, steps, output, worker.poll(),
                          return_record=return_record, publish=lambda commit: supervisor.commit_if_current(receipt, commit))
