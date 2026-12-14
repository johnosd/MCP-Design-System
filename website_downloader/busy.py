"""Nonblocking per-item readers/writer locks shared by CLI and web processes."""
import os
import re
import uuid
from dataclasses import dataclass, field

from .design_system.source import safe_path


class BusyError(RuntimeError):
    pass


def _lock(path):
    stream = path.open("a+b")
    try:
        stream.seek(0, 2)
        if stream.tell() == 0:
            stream.write(b"0")
            stream.flush()
        stream.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        return stream
    except BaseException:
        stream.close()
        raise


def _unlock(stream):
    try:
        stream.seek(0)
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
    finally:
        stream.close()


@dataclass
class LockToken:
    held: list = field(default_factory=list)

    def release(self):
        release(self)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        release(self)


def release(token):
    """Idempotent; only reader files owned by this token are removed."""
    while token.held:
        stream, reader_path = token.held.pop()
        _unlock(stream)
        if reader_path is not None:
            reader_path.unlink(missing_ok=True)


def hold(root, keys, exclusive=False):
    """Acquire all keys or none. OS locks disappear when the holder dies."""
    keys = sorted(set(keys))
    if any(not re.fullmatch(r"[A-Za-z0-9._~-]{1,250}", key) or key in {".", ".."} for key in keys):
        raise ValueError("Chave de ocupação inválida.")
    token = LockToken()
    try:
        for key in keys:
            folder = safe_path(root, ".cache/library/locks/" + key)
            folder.mkdir(parents=True, exist_ok=True)
            gate = _lock(safe_path(folder, "w.lock"))
            try:
                if exclusive:
                    for path in folder.glob("r-*.lock"):
                        stale = _lock(safe_path(folder, path.name))
                        _unlock(stale)
                        path.unlink(missing_ok=True)
                    token.held.append((gate, None))
                    gate = None
                else:
                    path = safe_path(folder, "r-" + uuid.uuid4().hex + ".lock")
                    token.held.append((_lock(path), path))
            finally:
                if gate is not None:
                    _unlock(gate)
    except OSError as error:
        release(token)
        raise BusyError("O item está em uso por outra operação.") from error
    except BaseException:
        release(token)
        raise
    return token
