"""Append-only, hash-chained op log per region (JSON Lines).

Every line: {"v":1,"seq":n,"op_id":...,"agent":...,"ts":epoch,"type":...,"args":{...},"prev":<hash>,"hash":<sha256>}
hash = sha256(canonical JSON of the record without "hash"). seq starts at 1 and has no gaps.
Writers hold the region's exclusive flock and write each batch with ONE os.write + fsync.
"""
import hashlib
import json
import os
import shutil
import time

from .errors import IntegrityError

GENESIS = "0" * 64
_cache = {}


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def record_hash(rec):
    body = {k: v for k, v in rec.items() if k != "hash"}
    return hashlib.sha256(canon(body).encode("utf-8")).hexdigest()


def read_records(path, tolerate_torn_tail=False):
    """Parse a log. A final line without '\\n' is a torn write: ignored if tolerate_torn_tail (lock-free
    readers), else IntegrityError (fix with `wb repair`)."""
    try:
        st = os.stat(path)
    except FileNotFoundError:
        return []
    key = (path, st.st_ino, st.st_size, st.st_mtime_ns, tolerate_torn_tail)
    hit = _cache.get(path)
    if hit and hit[0] == key:
        return hit[1]
    with open(path, "rb") as f:
        data = f.read()
    lines = data.split(b"\n")
    tail = lines.pop()  # b"" when the file ends with a newline
    if tail.strip():
        if not tolerate_torn_tail:
            raise IntegrityError(f"{path}: last line is incomplete (torn write); run `wb repair --region ...`",
                                 path=path)
    recs = []
    for i, ln in enumerate(lines, 1):
        if not ln.strip():
            raise IntegrityError(f"{path}:{i}: blank line in op log", path=path, line=i)
        try:
            recs.append(json.loads(ln))
        except json.JSONDecodeError as e:
            raise IntegrityError(f"{path}:{i}: not valid JSON ({e})", path=path, line=i)
    _cache[path] = (key, recs)
    return recs


def verify_records(recs, path="<log>"):
    """Check seq continuity and the hash chain. Returns head (seq, hash)."""
    prev, seq = GENESIS, 0
    for i, r in enumerate(recs, 1):
        if not isinstance(r, dict) or "hash" not in r:
            raise IntegrityError(f"{path}:{i}: record has no hash", path=path, line=i)
        if r.get("seq") != seq + 1:
            raise IntegrityError(f"{path}:{i}: expected seq {seq+1}, found {r.get('seq')} (lost or duplicated op)",
                                 path=path, line=i)
        if r.get("prev") != prev:
            raise IntegrityError(f"{path}:{i}: hash chain broken at seq {r.get('seq')}", path=path, line=i)
        if record_hash(r) != r["hash"]:
            raise IntegrityError(f"{path}:{i}: record content does not match its hash (edited?)", path=path, line=i)
        prev, seq = r["hash"], r["seq"]
    return seq, prev


def head(recs):
    if not recs:
        return 0, GENESIS
    return recs[-1]["seq"], recs[-1]["hash"]


def build_records(recs, items, agent, now=None):
    """items: [(type, args, op_id)] -> new chained records following recs."""
    seq, prev = head(recs)
    ts = time.time() if now is None else now
    out = []
    for t, a, op_id in items:
        seq += 1
        r = {"v": 1, "seq": seq, "op_id": op_id, "agent": agent, "ts": round(ts, 6), "type": t, "args": a,
             "prev": prev}
        r["hash"] = record_hash(r)
        prev = r["hash"]
        out.append(r)
    return out


def append_records(path, new):
    """Caller must hold the region's exclusive lock."""
    if not new:
        return
    payload = "".join(canon(r) + "\n" for r in new).encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        n = os.write(fd, payload)
        if n != len(payload):
            raise IntegrityError(f"short write to {path} ({n}/{len(payload)} bytes); run `wb repair`", path=path)
        os.fsync(fd)
    finally:
        os.close(fd)


def repair_torn_tail(path):
    """Drop an incomplete final line (after backing the file up). Returns the backup path or None."""
    with open(path, "rb") as f:
        data = f.read()
    if data.endswith(b"\n") or not data:
        return None
    cut = data.rfind(b"\n") + 1
    bak = f"{path}.bak-{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.copy2(path, bak)
    with open(path, "r+b") as f:
        f.truncate(cut)
        f.flush()
        os.fsync(f.fileno())
    _cache.pop(path, None)
    return bak
