"""The spec's seeded bot ladder (section 3.5): RANDOM, SPAMMER, NAIVE, HUMAN-ISH, PRO, ORACLE.

RANDOM and SPAMMER are cabinet-agnostic (they only need the manifest's input names). The timing tiers use a
cabinet policy (cabinet.make_policy) fed with a reaction profile. All reaction numbers are the spec's [O]
assumptions; timing_sd (motor noise) and weber (interval-timing noise as a fraction of the wait) are ours [O] and get replaced by Issac's real input logs later.
"""
from __future__ import annotations

import random
from typing import Any, Dict, List, Optional

LADDER: List[str] = ["ORACLE", "PRO", "HUMAN-ISH", "NAIVE", "RANDOM", "SPAMMER"]
EXPLOIT_BOTS = ["RANDOM", "SPAMMER"]

PROFILES: Dict[str, Dict[str, Any]] = {
    "NAIVE": {"rt_fixed": 0.400, "rt_mean": 0.4, "rt_sd": 0.0, "lapse": 0.0, "timing_sd": 0.0, "kind_aware": False, "aim": "center",
              "doc": "reacts after a fixed 400 ms, ignores what kind of tell it is"},
    "HUMAN-ISH": {"rt_fixed": None, "rt_mean": 0.230, "rt_sd": 0.040, "lapse": 0.03, "timing_sd": 0.040, "weber": 0.12, "kind_aware": True,
                  "aim": "center", "doc": "reaction ~N(230, 40) ms, 3% lapses"},
    "PRO": {"rt_fixed": None, "rt_mean": 0.160, "rt_sd": 0.025, "lapse": 0.005, "timing_sd": 0.020, "weber": 0.06, "kind_aware": True,
            "aim": "center", "doc": "reaction ~N(160, 25) ms"},
    "ORACLE": {"rt_fixed": None, "rt_mean": 0.0, "rt_sd": 0.0, "lapse": 0.0, "timing_sd": 0.0, "kind_aware": True, "aim": "exact",
               "doc": "zero latency, perfect"},
}

DOCS = {"RANDOM": "random presses of random inputs", "SPAMMER": "mashes every input at 10 Hz",
        **{k: v["doc"] for k, v in PROFILES.items()}}


class RandomBot:
    """Decides every 3 ticks: ~14% chance to hold a random input for 3 or 6 ticks (~3 presses / s)."""
    BLOCK = 3

    def __init__(self, inputs: List[str], rng: random.Random, press_p: float = 0.14) -> None:
        self.inputs, self.rng, self.press_p = list(inputs), rng, press_p
        self.btn: Optional[str] = None
        self.left = 0
        self.released = True

    def decide(self, obs: Dict[str, Any]):
        out = {k: False for k in self.inputs}
        if self.left <= 0 and self.released and self.rng.random() < self.press_p:
            self.btn, self.left = self.rng.choice(self.inputs), self.rng.randint(1, 2)
        if self.left > 0 and self.btn:
            out[self.btn] = True
            self.left -= 1
            self.released = False
        else:
            self.released = True             # one released block between presses so every press has an edge
        return out, self.BLOCK

    def act(self, obs: Dict[str, Any]) -> Dict[str, bool]:
        return self.decide(obs)[0]


class SpammerBot:
    """10 Hz mash on every input (6-tick cycle at 60 Hz), inputs phase-offset so they alternate."""

    def __init__(self, inputs: List[str]) -> None:
        self.inputs = list(inputs)
        self.t = 0

    def _out(self) -> Dict[str, bool]:
        n = max(1, len(self.inputs))
        return {k: (self.t + i * (6 // n)) % 6 < 3 for i, k in enumerate(self.inputs)}

    def decide(self, obs: Dict[str, Any]):
        n = max(1, len(self.inputs))
        out = self._out()
        step = 3 - self.t % 3 if (6 // n) % 3 == 0 else 1
        self.t += step
        return out, step

    def act(self, obs: Dict[str, Any]) -> Dict[str, bool]:
        out = self._out()
        self.t += 1
        return out


def decide(bot: Any, obs: Dict[str, Any]):
    """(inputs, frames): bots that know how long their output stays fixed expose decide(); others act() per tick."""
    if hasattr(bot, "decide"):
        inp, n = bot.decide(obs)
        return inp, max(1, int(n))
    return bot.act(obs), 1


def make_bot(name: str, cabinet_mod: Any, manifest: Dict[str, Any], rng: random.Random):
    name = name.upper()
    inputs = list(manifest["inputs"].keys())
    if name == "RANDOM":
        return RandomBot(inputs, rng)
    if name == "SPAMMER":
        return SpammerBot(inputs)
    if name in PROFILES:
        if cabinet_mod is None or not hasattr(cabinet_mod, "make_policy"):
            raise ValueError(f"bot {name} needs a cabinet policy; cabinet {manifest.get('id')!r} has none in arcade_harness")
        return cabinet_mod.make_policy(dict(PROFILES[name]), rng)
    raise ValueError(f"unknown bot {name!r} (ladder: {', '.join(LADDER)})")
