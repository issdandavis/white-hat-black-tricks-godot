"""Policy + metadata for arcade_lab's Godot cabinet `parry_pulse` (Gamer Grok, arcade_lab/cabinets/parry_pulse/).

No sim here: the cabinet runs in Godot and is driven over the lab bridge / AgentBridge (arcade_* actions). This module
only knows the cabinet's public contract (cabinet.json obs_schema + inputs) so the harness's bot ladder can play it:
  obs  : phase gap|tell|done, kind pulse|ring, time_to_strike, tell_progress, t, index, attacks, hearts, score, combo,
         window_s, parry_open, parry_cd, dodge_cd, iframe, stun_left, stun_perfect, atk_held, heavy_ready, buffered, done
  input: parry (press edge opens a window_s window), dodge (0.28 s i-frames), attack (tap = light, hold then release = heavy)
The policy is our own implementation of the spec 3.5 tiers (it does not reuse arcade_lab's bots.gd).
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional, Tuple

CABINET_ID = "parry_pulse"
TICK = 1.0 / 60
MAX_STRIDE = 4          # ticks (67 ms < the 80 ms reaction floor); the policy reconstructs exact tell/stagger onsets from
                        # the obs and breaks strides at every planned press/release and at the strike, so results do not
                        # depend on the stride pattern (capture can cap strides at frame ticks and replay identically)
DODGE_I_S = 0.28        # cabinet.json: dodge_i_s (game 0.28)
PERFECT_S = 0.11        # cabinet.json: perfect_s (game 0.11)


class LabParryPulsePolicy:
    def __init__(self, profile: Dict[str, Any], rng: random.Random) -> None:
        self.p, self.rng = profile, rng
        self.seen_idx = -1
        self.plan: Optional[Tuple[str, float, float]] = None     # (button, press_at, release_at) in sim seconds
        self.strike_t: Optional[float] = None
        self.counter: Optional[Tuple[float, float]] = None       # (attack_from, attack_until)
        self.counter_for: Optional[float] = None

    def _rt(self) -> float:
        if self.p.get("rt_fixed") is not None:
            return float(self.p["rt_fixed"])
        return max(0.08, self.rng.gauss(self.p["rt_mean"], self.p["rt_sd"])) if self.p["rt_mean"] > 0 else 0.0

    def _noise(self, wait: float) -> float:
        sd = math.hypot(self.p.get("timing_sd", 0.0), self.p.get("weber", 0.0) * max(0.0, wait))
        return self.rng.gauss(0.0, sd) if sd > 0 else 0.0

    def _plan_tell(self, o: Dict[str, Any], t: float) -> None:
        tts = float(o["time_to_strike"])
        prog = float(o.get("tell_progress", 0.0))
        elapsed = prog * tts / (1.0 - prog) if 0.0 < prog < 1.0 else 0.0      # exact tell onset from the obs
        onset = t - elapsed
        strike = t + tts
        self.strike_t = strike
        notice = onset + self._rt()
        if self.rng.random() < self.p.get("lapse", 0.0):
            self.plan = None
            return
        kind = o["kind"] if self.p.get("kind_aware", True) else "pulse"
        win = float(o.get("window_s", 0.22))
        if self.p.get("rt_fixed") is not None:                     # NAIVE: parry as soon as it reacts
            at = notice
            self.plan = ("parry", at, at + 3 * TICK)
            return
        if kind == "ring":
            aim = DODGE_I_S / 2 if self.p.get("aim") != "exact" else DODGE_I_S / 2
            at = max(notice, strike - aim + self._noise(strike - notice))
            self.plan = ("dodge", at, at + 3 * TICK)
        else:
            aim = PERFECT_S / 2 if self.p.get("aim") == "exact" else win / 2
            at = max(notice, strike - aim + self._noise(strike - notice))
            self.plan = ("parry", at, at + 3 * TICK)

    def decide(self, o: Dict[str, Any]) -> Tuple[Dict[str, bool], int]:
        t = float(o.get("t", o.get("tick", 0) * TICK))
        out = {"parry": False, "dodge": False, "attack": False}
        if o.get("phase") == "tell" and int(o.get("index", -1)) != self.seen_idx:
            self.seen_idx = int(o["index"])
            self._plan_tell(o, t)
        stun = float(o.get("stun_left", 0.0))
        if stun > 0.0 and self.strike_t is not None and self.counter_for != self.strike_t:
            self.counter_for = self.strike_t
            onset = self.strike_t                                   # the stagger starts on the parried strike
            total = stun + (t - onset)
            rt2 = 0.0 if self.p.get("aim") == "exact" else self._rt() * 0.8
            heavy = self.p.get("kind_aware", True) and total - rt2 > 0.47
            start = onset + rt2
            self.counter = (start, start + (0.42 if heavy else 3 * TICK))
        times: List[float] = []
        if self.plan:
            btn, at, until = self.plan
            if at - 1e-9 <= t < until - 1e-9:
                out[btn] = True
            times += [at, until]
            if t >= until:
                self.plan = None
        if self.counter:
            a0, a1 = self.counter
            if a0 - 1e-9 <= t < a1 - 1e-9:
                out["attack"] = True
            times += [a0, a1]
            if t >= a1:
                self.counter = None
        if self.strike_t is not None:
            times.append(self.strike_t)
        future = [x for x in times if x > t + 1e-9]
        stride = MAX_STRIDE
        if future:
            stride = max(1, min(MAX_STRIDE, int(math.ceil((min(future) - t) / TICK - 1e-6))))
        return out, stride

    def act(self, o: Dict[str, Any]) -> Dict[str, bool]:
        return self.decide(o)[0]


def make_policy(profile: Dict[str, Any], rng: random.Random) -> LabParryPulsePolicy:
    return LabParryPulsePolicy(profile, rng)


def sweeps() -> List[Dict[str, Any]]:
    def lin(lo: float, hi: float) -> List[float]:
        return [round(lo + (hi - lo) * i / 6, 4) for i in range(7)]
    return [{"name": "parry_window_s", "points": [{"label": v, "tuning": {"parry_window_s": v}} for v in lin(0.13, 0.31)]},
            {"name": "tell_s", "points": [{"label": v, "tuning": {"tell_min_s": v, "tell_max_s": round(v + 0.133, 4)}} for v in lin(0.31, 0.67)]},
            {"name": "input_buffer_s", "points": [{"label": v, "tuning": {"input_buffer_s": v}} for v in lin(0.0, 0.30)]},
            {"name": "dodge_cooldown_s", "points": [{"label": v, "tuning": {"dodge_cooldown_s": v}} for v in lin(0.3, 0.9)]},
            {"name": "hold_heavy_s", "points": [{"label": v, "tuning": {"hold_heavy_s": v}} for v in lin(0.25, 0.55)]}]


def outcome(result: Dict[str, Any], obs: Dict[str, Any]) -> Dict[str, Any]:
    """Map arcade_stop's result (+ last obs) to the harness outcome shape."""
    st = result.get("stats") or {}
    attacks = max(1, int(obs.get("attacks", 1)))
    won = bool(result.get("won"))
    fails = {k: int(v) for k, v in (("hit", st.get("hits_taken", 0)), ("whiff", st.get("whiffs", 0)),
                                    ("buffer_drop", st.get("buffer_drops", 0))) if v}
    return {"win": won, "hp": result.get("hearts"), "survival": 1.0 if won else round(min(attacks, int(obs.get("index", 0))) / attacks, 4),
            "ticks": result.get("ticks"), "fail_reasons": fails, "counts": st, "tier": result.get("tier"), "timeout": False}


# ---- view metadata for frames captured from the rendered lab bridge (view.gd, 480x270)
VIEW = {"size": [480, 270], "hud_regions": [[0, 0, 480, 26], [0, 226, 480, 270]], "ignore_regions": [],
        "hud_text_box": [150, 0, 330, 26], "hud_fields": {"score": "the six digits after SCORE in the top bar"}}


def hud_truth(obs: Dict[str, Any]) -> Dict[str, str]:
    return {"score": f"{int(obs.get('score', 0)):06d}"}
