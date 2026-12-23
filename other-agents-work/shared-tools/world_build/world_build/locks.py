"""Cross-process file locks (fcntl.flock) with timeouts, plus atomic file writes."""
import contextlib
import errno
import fcntl
import json
import os
import tempfile
import time

from .errors import LockTimeout


@contextlib.contextmanager
def file_lock(path, shared=False, timeout=30.0, poll=0.01):
    """Hold an flock on `path` (created if needed). Raises LockTimeout after `timeout` seconds."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o644)
    mode = fcntl.LOCK_SH if shared else fcntl.LOCK_EX
    deadline = time.monotonic() + timeout
    try:
        while True:
            try:
                fcntl.flock(fd, mode | fcntl.LOCK_NB)
                break
            except OSError as e:
                if e.errno not in (errno.EAGAIN, errno.EACCES, errno.EWOULDBLOCK):
                    raise
                if time.monotonic() >= deadline:
                    raise LockTimeout(f"timed out after {timeout:.1f}s waiting for lock {path}", lock=path)
                time.sleep(poll)
        yield fd
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


@contextlib.contextmanager
def multi_lock(paths, shared=False, timeout=30.0):
    """Lock several files in sorted order (sorted order means no deadlock between multi-lockers)."""
    with contextlib.ExitStack() as stack:
        for p in sorted(set(paths)):
            stack.enter_context(file_lock(p, shared=shared, timeout=timeout))
        yield


def atomic_write_text(path, text):
    d = os.path.dirname(path) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp)
        raise


def atomic_write_json(path, obj):
    atomic_write_text(path, json.dumps(obj, indent=2, sort_keys=True) + "\n")
