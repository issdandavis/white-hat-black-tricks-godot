"""Curriculum stages and reward shaping for the embodied body (MIT, original).

(a) roll   : start on the back (supine), end face-down (prone)
(b) crawl  : start on hands and knees, move forward (+Z) with the trunk off the ground
(c) stand  : start standing, stay up (balance); "getup" is an optional variant from hands and knees
(d) walk   : start standing, move forward while staying upright

Every stage is a pure function of the per-step extras the Godot server returns (EmbodiedBodySpec.EXTRA_NAMES), so it is
unit-testable without Godot. Rewards are per episode (sum of per-step terms + a final term).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class Stage:
    name: str
    pose: str
    seconds: float
    noise: float = 0.03
    energy_w: float = 0.0          # penalty per (joule-estimate per second)
    params: dict = field(default_factory=dict)

    def steps(self, control_dt: float) -> int:
        return int(round(self.seconds / control_dt))


STAGES = {
    "roll": Stage("roll", "supine", 4.0, 0.03, 1e-5),
    "crawl": Stage("crawl", "quadruped", 6.0, 0.03, 2e-5, {"progress_w": 3.0, "clear_w": 1.0, "support_w": 0.5, "drift_w": 1.0}),
    "stand": Stage("stand", "stand", 5.0, 0.02, 1e-4, {"fall_head": 1.0}),
    "getup": Stage("getup", "quadruped", 6.0, 0.03, 1e-4, {}),
    "walk": Stage("walk", "stand", 8.0, 0.02, 1e-4, {"fall_head": 1.0, "progress_w": 3.0, "alive_w": 1.0, "fall_pen": 4.0}),
}
ORDER = ["roll", "crawl", "stand", "walk"]


class Tracker:
    """Accumulates per-step terms for one stage over a batch of n bodies."""

    def __init__(self, stage: Stage, names: list[str], ex0: np.ndarray, n_steps: int):
        self.s, self.ix = stage, {k: i for i, k in enumerate(names)}
        self.ex0 = ex0.copy()
        self.n_steps = max(n_steps, 1)
        n = ex0.shape[0]
        self.alive = np.ones(n, bool)
        self.k = 0
        self.acc = {k: np.zeros(n) for k in ("prone", "clear", "support", "upright", "alive", "head")}
        self.died_at = np.full(n, -1)
        self.last = ex0.copy()
        self.frozen = ex0.copy()      # extras at the moment of death (progress stops counting)

    def col(self, ex, name):
        return ex[:, self.ix[name]]

    def step(self, ex: np.ndarray) -> np.ndarray:
        """Feed extras after one control step; returns the alive mask (after this step)."""
        s, a = self.s, self.alive
        self.k += 1
        chest = self.col(ex, "chest_up")
        head = self.col(ex, "head_y")
        trunk = self.col(ex, "trunk_contact")
        sup = self.col(ex, "n_support")
        spine = self.col(ex, "spine_up")
        self.acc["prone"] += a * 0.5 * (1.0 - chest)
        self.acc["clear"] += a * (trunk < 0.5)
        self.acc["support"] += a * ((sup >= 3) & (trunk < 0.5))
        self.acc["upright"] += a * np.clip(spine, 0.0, 1.0)
        self.acc["head"] += a * head
        self.acc["alive"] += a
        dead = np.zeros_like(a)
        if s.name == "crawl":
            dead = chest > 0.3                                  # flipped onto the back
        elif s.name in ("stand", "walk"):
            dead = head < s.params.get("fall_head", 1.0)
        newly = a & dead
        self.died_at[newly] = self.k
        keep = a & ~dead                                         # progress stops at the last step before a fall
        self.frozen[keep] = ex[keep]
        self.alive = a & ~dead
        self.last = ex
        return self.alive

    def returns(self, seconds: float) -> tuple[np.ndarray, dict]:
        s, n = self.s, self.n_steps
        ex, e0, fz = self.last, self.ex0, self.frozen
        energy = self.col(fz, "energy_total") / max(seconds, 1e-6)
        dz = self.col(fz, "com_z") - self.col(e0, "com_z")
        dx = np.abs(self.col(fz, "com_x") - self.col(e0, "com_x"))
        alive_frac = self.acc["alive"] / n
        st = {"progress_m": dz, "drift_m": dx, "energy_per_s": energy, "alive_frac": alive_frac,
              "fell": self.died_at >= 0, "chest_up_final": self.col(ex, "chest_up"), "head_final": self.col(ex, "head_y")}
        if s.name == "roll":
            prone_final = 0.5 * (1.0 - self.col(ex, "chest_up"))
            R = self.acc["prone"] / n + 2.0 * prone_final - s.energy_w * energy
            st["rolled"] = self.col(ex, "chest_up") < -0.7
        elif s.name == "crawl":
            p = s.params
            clear = self.acc["clear"] / n
            support = self.acc["support"] / n
            R = (p["progress_w"] * dz + p["clear_w"] * clear + p["support_w"] * support - p["drift_w"] * dx
                 - s.energy_w * energy - 3.0 * (self.died_at >= 0))
            st.update(clear_frac=clear, support_frac=support)
        elif s.name == "stand":
            head_term = np.clip((self.acc["head"] / np.maximum(self.acc["alive"], 1) - 0.9) / 0.75, 0, 1)
            R = alive_frac * (0.5 + 0.5 * head_term) + 0.3 * self.acc["upright"] / n - 0.5 * np.minimum(dx + np.abs(dz), 2.0) \
                - s.energy_w * energy - s.params.get("fall_pen", 0.0) * (self.died_at >= 0)
        elif s.name == "getup":
            R = self.acc["head"] / n + 2.0 * self.col(ex, "head_y") - s.energy_w * energy
        elif s.name == "walk":
            p = s.params
            R = (p["progress_w"] * dz + p["alive_w"] * alive_frac + 0.5 * self.acc["upright"] / n
                 - p.get("drift_w", 0.5) * dx - s.energy_w * energy - p.get("fall_pen", 4.0) * (self.died_at >= 0))
        else:
            raise ValueError("unknown stage " + s.name)
        return R, st
