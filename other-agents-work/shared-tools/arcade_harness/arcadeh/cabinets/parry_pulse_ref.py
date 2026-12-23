"""Parry Pulse REF: a pure-Python reference cabinet in the spirit of spec 3.4 (build step A2). Original design, MIT.

Not a byte-mirror of arcade_lab's Godot `parry_pulse` (that one is driven over the lab bridge via policies.py);
this one exists so the whole harness (ladder, capture, rubric, gates, reports) runs offline in CI in seconds.


Pulses telegraph from the edge toward a core. STRIKE (coral arrow): tap PARRY inside the window.
HEAVY (big coral bar): hold PARRY for hold_heavy_s so the hold completes inside the window.
RING (gold circle): tap DODGE inside the dodge window. Whiffing PARRY outside the window (and outside the
input buffer) locks PARRY for whiff_lockout_s, which is what keeps button-mashing from winning.
Default tunables equal today's game numbers where the spec gives one (tell 0.467-0.60 s Floor-1 range,
0.22 s parry window = middle Dive Focus tier, 0.15 s input buffer, 0.40 s heavy hold).
"""
from __future__ import annotations

import math
import random
from typing import Any, Dict, List, Optional

from PIL import Image, ImageDraw

from .. import TICK_HZ
from ..render import PALETTE, font, hex_rgb, mix
from ..seeds import canonical_hash
from ..sim import ArcadeSim

CABINET_ID = "parry_pulse_ref"

DEFAULTS: Dict[str, float] = {
    "tell_s_min": 0.467, "tell_s_max": 0.60,
    "parry_window_s": 0.22, "late_grace_s": 0.05, "perfect_s": 0.06,
    "dodge_window_s": 0.25, "dodge_cooldown_s": 0.60,
    "input_buffer_s": 0.15, "hold_heavy_s": 0.40, "heavy_tell_bonus_s": 0.35,
    "whiff_lockout_s": 0.45,
    "pulses": 18, "lives": 3,
    "gap_min_s": 0.55, "gap_max_s": 1.25, "first_delay_s": 0.60,
    "ring_frac": 0.30, "heavy_frac": 0.15,
}

MANIFEST: Dict[str, Any] = {
    "id": CABINET_ID,
    "title": "Parry Pulse (reference sim)",
    "version": "0.1.0",
    "seed_default": 7,
    "tick_hz": TICK_HZ,
    "tunables": dict(DEFAULTS),
    "inputs": {"parry": "button (hold allowed)", "dodge": "button"},
    "obs_schema": {
        "clock_s": "float", "hp": "int", "lives": "int", "score": "int", "remaining": "int",
        "parry_lock_s": "float", "dodge_cd_s": "float", "parry_held": "bool",
        "pulse": "null | {id:int, kind:'strike'|'heavy'|'ring', tell_elapsed_s, t_to_impact_s, window_s, grace_s, dodge_window_s, hold_s}",
    },
    "score": {"parry": 100, "perfect_bonus": 50, "heavy": 150, "dodge": 80, "win_bonus_per_hp": 100},
    "targets": {"main_game": ["Dive Floor 1-3 timing", "Dive Focus tiers 0.18/0.22/0.25", "pad vs keyboard fairness"],
                "mechanic": "parry_timing"},
    "view": {"size": [480, 270], "tell_color": PALETTE["coral"], "ring_color": PALETTE["gold"], "bg_color": PALETTE["bg"],
             "hud_px": 16, "ambient_particles": 2, "tell_fade_in_s": 0.0, "hitstop_frames": 4, "flash": True},
}

VIEW_DEFAULTS = dict(MANIFEST["view"])


def _t(s: float) -> int:
    return int(round(float(s) * TICK_HZ))


class ParryPulseSim(ArcadeSim):
    cabinet_id = CABINET_ID

    def __init__(self) -> None:
        self.reset(MANIFEST["seed_default"], {})

    # ---------------------------------------------------------------- contract
    def reset(self, seed: int, tuning: Optional[Dict[str, Any]] = None) -> None:
        tuning = dict(tuning or {})
        bad = sorted(set(tuning) - set(DEFAULTS))
        if bad:
            raise ValueError(f"unknown tunable(s) for {CABINET_ID}: {', '.join(bad)}")
        t = {**DEFAULTS, **{k: float(v) for k, v in tuning.items()}}
        if t["tell_s_max"] < t["tell_s_min"]:
            raise ValueError("tell_s_max must be >= tell_s_min")
        self.tun = t
        self.seed = int(seed)
        rng = random.Random(self.seed)          # the only RNG; all randomness is drawn here, at reset
        self.W, self.G, self.P = _t(t["parry_window_s"]), _t(t["late_grace_s"]), _t(t["perfect_s"])
        self.DW, self.DCD, self.B = _t(t["dodge_window_s"]), _t(t["dodge_cooldown_s"]), _t(t["input_buffer_s"])
        self.H, self.LOCK = _t(t["hold_heavy_s"]), _t(t["whiff_lockout_s"])
        self.n, self.lives = int(t["pulses"]), int(t["lives"])
        self.pulses: List[Dict[str, Any]] = []
        clock = _t(t["first_delay_s"])
        for i in range(self.n):
            r = rng.random()
            kind = "ring" if r < t["ring_frac"] else ("heavy" if r < t["ring_frac"] + t["heavy_frac"] else "strike")
            tell = rng.uniform(t["tell_s_min"], t["tell_s_max"]) + (t["heavy_tell_bonus_s"] if kind == "heavy" else 0.0)
            onset = clock
            impact = onset + max(1, _t(tell))
            self.pulses.append({"id": i, "kind": kind, "onset": onset, "impact": impact,
                                "angle": rng.randrange(0, 360, 15), "result": None, "res_tick": None})
            clock = impact + _t(rng.uniform(t["gap_min_s"], t["gap_max_s"]))
        self.particles = [(rng.uniform(30, 450), rng.uniform(50, 230), rng.uniform(-9, 9), rng.uniform(-6, 6))
                          for _ in range(16)]
        self.tick = 0
        self.hp = self.lives
        self._score = 0
        self.idx = 0
        self.lock = 0
        self.dcd = 0
        self.prev_p = False
        self.prev_d = False
        self.hold_start: Optional[int] = None
        self.buffered: Optional[int] = None
        self._events: List[Dict[str, Any]] = []
        self.tick_events: List[Dict[str, Any]] = []
        self.counts = {"parry": 0, "perfect": 0, "heavy": 0, "dodge": 0, "whiff": 0, "hit:strike": 0, "hit:heavy": 0,
                       "hit:ring": 0, "locked_press": 0, "dodge_wasted": 0}
        self.max_ticks = clock + 10 * TICK_HZ
        self._done = False

    def _ev(self, typ: str, **kw: Any) -> None:
        e = {"type": typ, "tick": self.tick, **kw}
        self._events.append(e)
        self.tick_events.append(e)

    def _current(self) -> Optional[Dict[str, Any]]:
        if self.idx < self.n and self.pulses[self.idx]["onset"] <= self.tick:
            return self.pulses[self.idx]
        return None

    def _resolve(self, p: Dict[str, Any], result: str) -> None:
        p["result"], p["res_tick"] = result, self.tick
        self.idx += 1
        self.buffered, self.hold_start = None, None
        sc = MANIFEST["score"]
        if result in ("parry", "perfect"):
            self.counts["parry"] += 1
            self._score += sc["parry"]
            if result == "perfect":
                self.counts["perfect"] += 1
                self._score += sc["perfect_bonus"]
                self._ev("perfect", pulse=p["id"])
            self._ev("parry", pulse=p["id"])
        elif result == "heavy":
            self.counts["heavy"] += 1
            self._score += sc["heavy"]
            self._ev("parry", pulse=p["id"], heavy=True)
        elif result == "dodge":
            self.counts["dodge"] += 1
            self._score += sc["dodge"]
            self._ev("dodge", pulse=p["id"])
        else:
            self.hp -= 1
            self.counts["hit:" + p["kind"]] += 1
            self._ev("hit", pulse=p["id"], kind=p["kind"])

    def step(self, inputs: Dict[str, Any], dt: float = 1.0 / TICK_HZ) -> None:
        self.tick_events = []
        if self._done:
            return
        p_held, d_held = bool(inputs.get("parry")), bool(inputs.get("dodge"))
        p_edge, d_edge = p_held and not self.prev_p, d_held and not self.prev_d
        cur = self._current()
        if cur is not None:
            opn, cls = cur["impact"] - self.W, cur["impact"] + self.G
            if self.tick == cur["onset"]:
                self._ev("tell_start", pulse=cur["id"], kind=cur["kind"])
            if cur["kind"] != "ring" and self.tick == opn:
                self._ev("window_open", pulse=cur["id"])
                if cur["kind"] == "strike" and self.buffered == cur["id"]:
                    self._resolve(cur, "perfect" if abs(self.tick - cur["impact"]) <= self.P else "parry")
                    cur = None
        if p_edge:
            if self.lock > 0:
                self.counts["locked_press"] += 1
                self._ev("locked")
            elif cur is not None and cur["kind"] == "strike":
                opn, cls = cur["impact"] - self.W, cur["impact"] + self.G
                if opn <= self.tick <= cls:
                    self._resolve(cur, "perfect" if abs(self.tick - cur["impact"]) <= self.P else "parry")
                    cur = None
                elif opn - self.B <= self.tick < opn:
                    self.buffered = cur["id"]
                    self._ev("buffered", pulse=cur["id"])
                else:
                    self._whiff()
            elif cur is not None and cur["kind"] == "heavy":
                self.hold_start = self.tick
                self._ev("charge", pulse=cur["id"])
            else:
                self._whiff()
        if not p_held:
            self.hold_start = None
        if cur is not None and cur["kind"] == "heavy" and self.hold_start is not None:
            opn, cls = cur["impact"] - self.W, cur["impact"] + self.G
            if opn <= self.tick <= cls and self.tick - self.hold_start >= self.H:
                self._resolve(cur, "heavy")
                cur = None
        if d_edge:
            if self.dcd > 0:
                self._ev("dodge_blocked")
            else:
                self.dcd = self.DCD
                if cur is not None and cur["kind"] == "ring" and cur["impact"] - self.DW <= self.tick <= cur["impact"] + self.G:
                    self._resolve(cur, "dodge")
                    cur = None
                else:
                    self.counts["dodge_wasted"] += 1
                    self._ev("dodge_wasted")
        if cur is not None and self.tick >= cur["impact"] + self.G:
            self._resolve(cur, "hit")
        self.prev_p, self.prev_d = p_held, d_held
        self.tick += 1
        self.lock = max(0, self.lock - 1)
        self.dcd = max(0, self.dcd - 1)
        if self.hp <= 0 or self.idx >= self.n or self.tick >= self.max_ticks:
            self._done = True
            if self.hp > 0 and self.idx >= self.n:
                self._score += MANIFEST["score"]["win_bonus_per_hp"] * self.hp
            self._ev("done", win=self.hp > 0 and self.idx >= self.n)

    def _whiff(self) -> None:
        self.counts["whiff"] += 1
        self.lock = self.LOCK
        self.buffered = None
        self._ev("whiff")

    def observe(self) -> Dict[str, Any]:
        cur = self._current()
        pulse = None
        if cur is not None:
            pulse = {"id": cur["id"], "kind": cur["kind"],
                     "tell_elapsed_s": round((self.tick - cur["onset"]) / TICK_HZ, 6),
                     "t_to_impact_s": round((cur["impact"] - self.tick) / TICK_HZ, 6),
                     "window_s": self.W / TICK_HZ, "grace_s": self.G / TICK_HZ,
                     "dodge_window_s": self.DW / TICK_HZ, "hold_s": self.H / TICK_HZ}
        return {"clock_s": round(self.tick / TICK_HZ, 6), "hp": self.hp, "lives": self.lives, "score": self._score,
                "remaining": self.n - self.idx, "parry_lock_s": self.lock / TICK_HZ, "dodge_cd_s": self.dcd / TICK_HZ,
                "parry_held": self.prev_p, "pulse": pulse}

    def events(self) -> List[Dict[str, Any]]:
        out, self._events = self._events, []
        return out

    def is_done(self) -> bool:
        return self._done

    def score(self) -> int:
        return self._score

    def state_hash(self) -> str:
        return canonical_hash({"tick": self.tick, "hp": self.hp, "score": self._score, "idx": self.idx, "lock": self.lock,
                               "dcd": self.dcd, "p": self.prev_p, "d": self.prev_d, "hold": self.hold_start,
                               "buf": self.buffered, "res": [(p["result"], p["res_tick"]) for p in self.pulses],
                               "seed": self.seed, "tun": self.tun})

    def outcome(self) -> Optional[Dict[str, Any]]:
        if not self._done:
            return None
        win = self.hp > 0 and self.idx >= self.n
        fails = {k: v for k, v in self.counts.items() if (k.startswith("hit:") or k in ("whiff", "locked_press")) and v}
        return {"win": win, "hp": self.hp, "survival": 1.0 if win else round(self.idx / max(1, self.n), 4),
                "ticks": self.tick, "fail_reasons": fails, "counts": dict(self.counts),
                "timeout": self.tick >= self.max_ticks and not win}

    def snapshot(self) -> Dict[str, Any]:
        return {"tick": self.tick, "obs": self.observe(), "pulses": [dict(p) for p in self.pulses], "idx": self.idx,
                "particles": list(self.particles), "events": [dict(e) for e in self.tick_events], "hp": self.hp,
                "lives": self.lives, "score": self._score, "n": self.n, "W": self.W, "G": self.G}


# ==================================================================== bot policies (tiers come from bots.py)
class ParryPulsePolicy:
    """Reaction-limited policy for the timing tiers (NAIVE / HUMAN-ISH / PRO / ORACLE).

    profile keys: rt_mean, rt_sd, rt_fixed, lapse, timing_sd, kind_aware, aim ("center"|"perfect"|"exact").
    Bots only see observe(); the noise models a person reading the tell (spec 3.5 [O] assumptions).
    """

    def __init__(self, profile: Dict[str, Any], rng: random.Random) -> None:
        self.p, self.rng = profile, rng
        self.cur_id: Optional[int] = None
        self.plan: Optional[Dict[str, Any]] = None

    def _rt(self) -> float:
        if self.p.get("rt_fixed") is not None:
            return float(self.p["rt_fixed"])
        return max(0.08, self.rng.gauss(self.p["rt_mean"], self.p["rt_sd"])) if self.p["rt_mean"] > 0 else 0.0

    def act(self, obs: Dict[str, Any]) -> Dict[str, bool]:
        now = obs["clock_s"]
        pl = obs.get("pulse")
        if pl and pl["id"] != self.cur_id:
            self.cur_id = pl["id"]
            notice = now + self._rt()
            if self.rng.random() < self.p.get("lapse", 0.0):
                self.plan = None
            else:
                kind = pl["kind"] if self.p.get("kind_aware", True) else "strike"
                impact = now + pl["t_to_impact_s"]
                # timing error = motor noise (+) Weber-style interval noise on the time still to wait [O]
                sd = math.hypot(self.p.get("timing_sd", 0.0), self.p.get("weber", 0.0) * max(0.0, pl["t_to_impact_s"]))
                noise = self.rng.gauss(0.0, sd) if sd > 0 else 0.0
                aim = self.p.get("aim", "center")
                tap = 3 / TICK_HZ
                if self.p.get("rt_fixed") is not None:          # NAIVE: press as soon as it reacts
                    self.plan = {"btn": "parry", "at": notice, "until": notice + tap}
                elif kind == "strike":
                    off = 0.0 if aim == "exact" else (pl["window_s"] - pl["grace_s"]) / 2
                    at = max(notice, impact - off + noise)
                    self.plan = {"btn": "parry", "at": at, "until": at + tap}
                elif kind == "heavy":
                    # the hold must complete inside the window: start ~hold_s before impact, keep holding past it
                    off = pl["hold_s"] + (0.0 if aim == "exact" else (pl["window_s"] - pl["grace_s"]) / 2 - pl["grace_s"])
                    at = max(notice, impact - off + noise)
                    self.plan = {"btn": "parry", "at": at, "until": impact + pl["grace_s"] + 0.1}
                else:
                    at = max(notice, impact - pl["dodge_window_s"] / 2 + noise)   # middle of the dodge window
                    self.plan = {"btn": "dodge", "at": at, "until": at + tap}
        out = {"parry": False, "dodge": False}
        if self.plan and self.plan["at"] - 1e-9 <= now < self.plan["until"] - 1e-9:
            out[self.plan["btn"]] = True
        return out


def make_policy(profile: Dict[str, Any], rng: random.Random) -> ParryPulsePolicy:
    return ParryPulsePolicy(profile, rng)


def sweeps() -> List[Dict[str, Any]]:
    """7-point sweeps for P2 (spec 3.5 'sweep each tunable over 7 values'). Each point = a tuning override."""
    def lin(lo: float, hi: float) -> List[float]:
        return [round(lo + (hi - lo) * i / 6, 4) for i in range(7)]
    out = [{"name": "parry_window_s", "points": [{"label": v, "tuning": {"parry_window_s": v}} for v in lin(0.13, 0.31)]},
           {"name": "tell_s", "points": [{"label": v, "tuning": {"tell_s_min": v, "tell_s_max": round(v + 0.133, 4)}}
                                         for v in lin(0.31, 0.67)]},
           {"name": "input_buffer_s", "points": [{"label": v, "tuning": {"input_buffer_s": v}} for v in lin(0.0, 0.30)]},
           {"name": "dodge_cooldown_s", "points": [{"label": v, "tuning": {"dodge_cooldown_s": v}} for v in lin(0.3, 0.9)]},
           {"name": "hold_heavy_s", "points": [{"label": v, "tuning": {"hold_heavy_s": v}} for v in lin(0.25, 0.55)]}]
    return out


# ==================================================================== view (480x270 cabinet screen)
CORE = (240, 152)
HUD_TOP = (0, 0, 480, 26)
HUD_BOTTOM = (0, 250, 480, 270)


def view_regions(view: Dict[str, Any]) -> Dict[str, Any]:
    return {"hud_regions": [list(HUD_TOP), list(HUD_BOTTOM)], "ignore_regions": [[CORE[0] - 26, CORE[1] - 26, CORE[0] + 26, CORE[1] + 26]]}


def hud_truth(snap: Dict[str, Any]) -> Dict[str, str]:
    return {"score": f"{snap['score']:06d}", "timer": f"{snap['tick'] / TICK_HZ:04.1f}", "hp": f"{snap['hp']}/{snap['lives']}"}


def _tell_geom(p: Dict[str, Any], tick: int):
    span = max(1, p["impact"] - p["onset"])
    f = min(1.0, max(0.0, (tick - p["onset"]) / span))
    ang = math.radians(p["angle"])
    dist = 1.0 - 0.70 * f if p["kind"] != "ring" else None     # fraction of the play-area ellipse (150 x 92 px)
    return f, ang, dist


def _pos(ang: float, dist: float):
    return CORE[0] + math.cos(ang) * 150 * dist, CORE[1] + math.sin(ang) * 92 * dist


def render(snap: Dict[str, Any], view: Optional[Dict[str, Any]] = None, *, flash: bool = False) -> Image.Image:
    v = {**VIEW_DEFAULTS, **(view or {})}
    w, h = v["size"]
    bg = hex_rgb(v["bg_color"])
    img = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(img)
    tick = snap["tick"]
    # ambient distractors (drift deterministically with the clock)
    for (x, y, vx, vy) in snap["particles"][: int(v["ambient_particles"])]:
        px = 30 + (x - 30 + vx * tick / TICK_HZ) % 420
        py = 50 + (y - 50 + vy * tick / TICK_HZ) % 180
        d.rectangle([px - 3, py - 3, px + 3, py + 3], fill=hex_rgb(PALETTE["particle"]))
    # core
    d.ellipse([CORE[0] - 18, CORE[1] - 18, CORE[0] + 18, CORE[1] + 18], fill=hex_rgb(PALETTE["core"]))
    # active pulse
    idx = snap["idx"]
    if idx < snap["n"]:
        p = snap["pulses"][idx]
        if p["onset"] <= tick:
            f, ang, dist = _tell_geom(p, tick)
            fade = float(v["tell_fade_in_s"])
            alpha = 1.0 if fade <= 0 else min(1.0, (tick - p["onset"]) / (fade * TICK_HZ))
            in_window = p["kind"] != "ring" and tick >= p["impact"] - snap["W"]
            if p["kind"] == "ring":
                col = mix(bg, hex_rgb(v["ring_color"]), alpha)
                r = 96 - 74 * f
                d.ellipse([CORE[0] - r, CORE[1] - r, CORE[0] + r, CORE[1] + r], outline=col, width=5)
            else:
                col = mix(bg, hex_rgb(v["tell_color"]), alpha)
                cx, cy = _pos(ang, dist)
                size = 18 if p["kind"] == "heavy" else 13
                tip = (cx - math.cos(ang) * size * 1.6, cy - math.sin(ang) * size * 1.6)
                left = (cx + math.cos(ang + 1.9) * size, cy + math.sin(ang + 1.9) * size)
                right = (cx + math.cos(ang - 1.9) * size, cy + math.sin(ang - 1.9) * size)
                d.polygon([tip, left, right], fill=col)
                if p["kind"] == "heavy":
                    d.line([(cx, cy), (cx + math.cos(ang) * 22, cy + math.sin(ang) * 22)], fill=col, width=8)
                if in_window and alpha >= 1.0:
                    d.polygon([tip, left, right], outline=(255, 255, 255))
    ev_types = {e["type"] for e in snap.get("events", [])}
    if flash and v.get("flash", True):
        if ev_types & {"parry", "perfect", "dodge"}:
            d.ellipse([CORE[0] - 44, CORE[1] - 44, CORE[0] + 44, CORE[1] + 44], outline=(255, 255, 255), width=6)
            d.ellipse([CORE[0] - 30, CORE[1] - 30, CORE[0] + 30, CORE[1] + 30], outline=hex_rgb(PALETTE["cyan"]), width=3)
        if "hit" in ev_types:
            d.rectangle([0, 26, w - 1, 249], outline=hex_rgb(PALETTE["coral"]), width=8)
    # HUD
    hud_bg, txt = hex_rgb(PALETTE["hud_bg"]), hex_rgb(PALETTE["hud_text"])
    d.rectangle(list(HUD_TOP), fill=hud_bg)
    d.rectangle(list(HUD_BOTTOM), fill=hud_bg)
    fnt = font(int(v["hud_px"]))
    ht = hud_truth(snap)
    d.text((8, 4), f"SCORE {ht['score']}", fill=txt, font=fnt)
    d.text((206, 4), f"T {ht['timer']}", fill=txt, font=fnt)
    d.text((330, 4), f"HP {ht['hp']}", fill=txt, font=fnt)
    for i in range(snap["lives"]):
        d.rectangle([410 + i * 20, 8, 424 + i * 20, 18], fill=hex_rgb(PALETTE["coral"]) if i < snap["hp"] else (60, 56, 80))
    d.text((8, 252), f"PULSE {min(snap['idx'] + 1, snap['n'])}/{snap['n']}", fill=txt, font=font(max(8, int(v['hud_px']) - 4)))
    return img


def hud_text_box() -> List[int]:
    return [0, 0, 400, 26]


def tell_box(snap: Dict[str, Any]) -> Optional[List[int]]:
    idx, tick = snap["idx"], snap["tick"]
    if idx >= snap["n"]:
        return None
    p = snap["pulses"][idx]
    if p["onset"] > tick:
        return None
    f, ang, dist = _tell_geom(p, tick)
    if p["kind"] == "ring":
        r = 96 - 74 * f + 4
        return [int(CORE[0] - r), int(CORE[1] - r), int(CORE[0] + r), int(CORE[1] + r)]
    cx, cy = _pos(ang, dist)
    return [int(cx - 34), int(cy - 34), int(cx + 34), int(cy + 34)]
