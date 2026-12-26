"""Caller-owned storage for a single writer's finite retry checkpoint."""
import json
import os
from pathlib import Path
import tempfile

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
