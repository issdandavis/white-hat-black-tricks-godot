"""'Many views of one byte' HarborNet inspector. Fictional frames only.

Frame layout (fictional): b"HN" | type(1) | len(1) | payload(len) | sum8 checksum(1)
"""
from __future__ import annotations

MAGIC = b"HN"


def to_balanced_ternary(n: int) -> str:
    """Balanced ternary string with digits '+', '0', '-' (most significant first)."""
    if n == 0:
        return "0"
    digits = []
    neg = n < 0
    m = -n if neg else n
    while m:
        r = m % 3
        if r == 0:
            digits.append("0")
        elif r == 1:
            digits.append("+")
        else:
            digits.append("-")
            m += 1
        m //= 3
    s = "".join(reversed(digits))
    if neg:
        s = s.translate(str.maketrans("+-", "-+"))
    return s


def from_balanced_ternary(s: str) -> int:
    val = 0
    for ch in s:
        val = val * 3 + {"+": 1, "0": 0, "-": -1}[ch]
    return val


def byte_views(b: int) -> dict:
    if not 0 <= b <= 255:
        raise ValueError("byte out of range")
    return {
        "dec": b,
        "signed8": b - 256 if b >= 128 else b,
        "binary": format(b, "08b"),
        "balanced_ternary": to_balanced_ternary(b),
        "hex": format(b, "02x"),
        "ascii": chr(b) if 32 <= b < 127 else ".",
    }


def parse_view(kind: str, text: str) -> int:
    if kind == "binary":
        return int(text, 2)
    if kind == "hex":
        return int(text, 16)
    if kind == "balanced_ternary":
        return from_balanced_ternary(text)
    if kind == "dec":
        return int(text)
    if kind == "ascii":
        if len(text) != 1:
            raise ValueError("ascii view is one char")
        return ord(text)
    raise ValueError(f"unknown view {kind}")


def make_frame(ftype: int, payload: bytes) -> bytes:
    body = MAGIC + bytes([ftype, len(payload)]) + payload
    return body + bytes([sum(body) & 0xFF])


def anomaly_tags(frame: bytes) -> list[str]:
    tags = []
    if len(frame) < 5 or frame[:2] != MAGIC:
        return ["bad-magic"]
    ln = frame[3]
    if len(frame) != 5 + ln:
        tags.append("length-mismatch")
    if sum(frame[:-1]) & 0xFF != frame[-1]:
        tags.append("checksum-mismatch")
    payload = frame[4:-1]
    if payload and sum(1 for c in payload if not (32 <= c < 127)) * 2 > len(payload):
        tags.append("mostly-nonprintable")
    run = best = 1
    for a, c in zip(payload, payload[1:]):
        run = run + 1 if a == c else 1
        best = max(best, run)
    if len(payload) >= 8 and best >= 8:
        tags.append("repeated-byte-run")
    if payload and payload.count(0) * 2 > len(payload):
        tags.append("null-padding")
    return tags


def inspect_frame(frame: bytes) -> dict:
    return {
        "length": len(frame),
        "bytes": [byte_views(b) for b in frame],
        "tags": anomaly_tags(frame),
        "note": "Fictional HarborNet frame; defensive viewing only.",
    }
