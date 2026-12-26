"""Caller-owned storage for a single writer's finite retry checkpoint."""
import json
import os
from pathlib import Path
import tempfile
import sys

from .retry_checkpoint import advance


def save(path, checkpoint):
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
        os.replace(staged, path)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def load(path):
    with open(path, "rb") as stream:
        data = stream.read(513)
    if len(data) > 512:
        raise ValueError("checkpoint exceeds 512 bytes")
    _, checkpoint = advance(json.loads(data.decode("utf-8")), 0)
    return checkpoint

def launch_segment(supervisor, path, steps):
    """Explicitly launch a read-only segment using the caller's existing supervisor."""
    checkpoint = load(path)
    start = checkpoint["next_tick"]
    if type(steps) is not int or not 1 <= steps <= 32 - start:
        raise ValueError("segment must fit the remaining trial")
    script = Path(__file__).with_name("retry_checkpoint.py").resolve()
    supervisor.start([sys.executable, "-I", "-B", str(script), str(checkpoint["seed"]),
                      str(start), str(steps)])
