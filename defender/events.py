"""Seeded synthetic HarborNet sandbox events. Purely fictional; no real attack code."""
from __future__ import annotations

import random

BENIGN, PRANK, HIGH = 0, 1, 2
CLASS_NAMES = {BENIGN: "benign", PRANK: "low-harm prank", HIGH: "high-harm attack"}
FEATURES = ["failed_auth_rate", "burst", "off_hours", "privilege_touch",
            "payload_entropy", "unknown_dest", "bias"]


def _clip(v):
    return max(0.0, min(1.0, v))


def make_event(rng: random.Random, cls: int) -> list[float]:
    g = rng.gauss
    if cls == BENIGN:
        v = [g(.1, .1), g(.15, .1), rng.random() < .1, g(.05, .08), g(.3, .15), g(.05, .08)]
    elif cls == PRANK:
        v = [g(.25, .15), g(.55, .2), rng.random() < .6, g(.15, .12), g(.45, .2), g(.25, .15)]
    else:
        v = [g(.6, .2), g(.5, .25), rng.random() < .7, g(.65, .2), g(.75, .15), g(.6, .2)]
    return [_clip(float(x)) for x in v] + [1.0]


def generate(seed: int, n: int, mix=(0.7, 0.2, 0.1)):
    """Return list of (features, label, y) where y = +1 for high-harm else -1."""
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        r = rng.random()
        cls = BENIGN if r < mix[0] else PRANK if r < mix[0] + mix[1] else HIGH
        out.append((make_event(rng, cls), cls, 1.0 if cls == HIGH else -1.0))
    return out


def to_samples(data):
    return [(x, y) for x, _c, y in data]
