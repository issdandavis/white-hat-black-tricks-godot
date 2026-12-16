"""Portable deterministic RNG. Mirrored exactly in the Godot addon (npc_rng.gd) so both brains agree."""
from __future__ import annotations

MASK = 0xFFFFFFFF


def fnv1a32(text: str) -> int:
    h = 0x811C9DC5
    for b in text.encode("utf-8"):
        h ^= b
        h = (h * 0x01000193) & MASK
    return h


class XorShift32:
    """Marsaglia xorshift32. ``next_float`` returns [0, 1)."""

    def __init__(self, seed: int):
        self.state = (seed & MASK) or 0x9E3779B9

    @classmethod
    def for_stream(cls, seed: int, *parts: str) -> "XorShift32":
        return cls(fnv1a32(":".join([str(int(seed))] + list(parts))))

    def next_u32(self) -> int:
        x = self.state
        x ^= (x << 13) & MASK
        x ^= x >> 17
        x ^= (x << 5) & MASK
        self.state = x & MASK
        return self.state

    def next_float(self) -> float:
        return self.next_u32() / 4294967296.0

    def choice_index(self, n: int) -> int:
        if n <= 0:
            raise ValueError("choice from empty sequence")
        return self.next_u32() % n
