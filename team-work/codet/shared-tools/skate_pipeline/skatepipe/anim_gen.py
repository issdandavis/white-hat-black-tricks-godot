"""S4: deterministic Godot 4.7 Animation / AnimationLibrary (.tres) generator, AnimationPlayer-first.

Rig convention (documented in README + the handoff note). The AnimationPlayer's root_node points at a `SkateRig`
Node3D (in game: a child of Jules whose rotation.y = heading, see note.md):

    SkateRig (script: skate_rig.gd  -> ik_weight, balance, _on_skate_event(name))
    └─ RootMotion            position_3d + rotation_3d: root contact path relative to clip start (+Z = start heading).
        │                    In game set AnimationPlayer.root_motion_track = ^"RootMotion": the mixer then extracts it
        │                    (physics keeps driving Jules) and Board / Rider stay rig-local.
        ├─ Board             position_3d (pivot lift) + rotation_3d (pitch, roll, flip, yaw vs heading)
        │   ├─ FootSocket_L  position_3d (front foot, regular stance; opens 12 cm during flips)
        │   └─ FootSocket_R  position_3d (rear foot)
        ├─ Rider             position_3d (pelvis crouch / absorb offset) + rotation_3d (lean)
        └─ Skeleton3D        bone `prop_board` (bone-target library only; Graphy 2's 56th-bone proposal)
    tracks on "." : value ik_weight, value balance, method _on_skate_event

Two libraries come from the same clip specs: `skate_gen` (node tracks: Board) and `skate_gen_bone`
(Skeleton3D:prop_board). Same input -> byte-identical files.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from typing import Dict, List, Optional, Tuple

from . import SCHEMA_CLIPS, __version__
from .runner import DT, FOOT_FRONT_Z, FOOT_REAR_Z, GRIP_Y, PELVIS_STAND, WHEELS, WHEEL_R, _quat_yxz, _rot

FPS = 30
STEP = 1.0 / FPS
STARTER_CLIPS = ["ride_idle", "crouch_ride", "carve_l", "carve_r", "skate_push_l", "skate_push_fast", "ollie_charge",
                 "ollie_pop", "air_hang", "air_prep_land", "kickflip", "heelflip", "shuvit", "grab_indy", "grab_melon",
                 "grind_50_balance_l", "grind_50_balance_c", "grind_50_balance_r", "manual_l", "manual_c", "manual_r",
                 "land_soft", "land_heavy", "bail_runout", "getup_front", "board_drop_mount"]
LOOPING = {"ride_idle", "crouch_ride", "carve_l", "carve_r", "air_hang", "grind_50_balance_l", "grind_50_balance_c",
           "grind_50_balance_r", "manual_l", "manual_c", "manual_r", "ollie_charge"}
TRACK_PATHS = {
    "node": {"root": "RootMotion", "board": "RootMotion/Board", "foot_l": "RootMotion/Board/FootSocket_L",
             "foot_r": "RootMotion/Board/FootSocket_R", "rider": "RootMotion/Rider", "self": "."},
    "bone": {"root": "RootMotion", "board": "RootMotion/Skeleton3D:prop_board", "foot_l": "RootMotion/Board/FootSocket_L",
             "foot_r": "RootMotion/Board/FootSocket_R", "rider": "RootMotion/Rider", "self": "."},
}
EVENT_KEYS = ("pop", "land", "grind_start", "grind_end", "manual_start", "manual_end", "kickturn", "coping_revert", "push",
              "roll_off", "snap_drop", "land_on_stairs")


def fmt(v: float) -> str:
    v = round(float(v), 5)
    if v == 0:
        return "0"
    s = ("%.5f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _qmul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return (aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx,
            aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz)


def _qconj(q):
    return (-q[0], -q[1], -q[2], q[3])


def _qnorm(q):
    l = math.sqrt(sum(c * c for c in q)) or 1.0
    return tuple(c / l for c in q)


def _qcanon(seq):
    """Keep consecutive quaternions in the same hemisphere so linear key interpolation never flips."""
    out = []
    for q in seq:
        q = _qnorm(q)
        if out and sum(a * b for a, b in zip(out[-1], q)) < 0:
            q = tuple(-c for c in q)
        out.append(q)
    return out


class Clip:
    def __init__(self, name: str, length: float, loop: bool = False, source: str = "", family: str = ""):
        self.name, self.length, self.loop, self.source, self.family = name, length, loop, source, family
        self.pos: Dict[str, List[Tuple[float, tuple]]] = {}
        self.rot: Dict[str, List[Tuple[float, tuple]]] = {}
        self.values: Dict[str, List[Tuple[float, float]]] = {}
        self.events: List[Tuple[float, str]] = []
        self.contacts: List[dict] = []
        self.meta: dict = {}

    def key_pos(self, target, t, v):
        self.pos.setdefault(target, []).append((t, tuple(v)))

    def key_rot(self, target, t, q):
        self.rot.setdefault(target, []).append((t, tuple(q)))

    def key_val(self, prop, t, v):
        self.values.setdefault(prop, []).append((t, float(v)))


def _tracks_text(clip: Clip, target: str, idx0: int = 0) -> Tuple[List[str], int]:
    paths = TRACK_PATHS[target]
    lines = []
    i = idx0

    def head(kind, path, interp=1):
        nonlocal i
        lines.extend(["tracks/%d/type = \"%s\"" % (i, kind), "tracks/%d/imported = false" % i, "tracks/%d/enabled = true" % i,
                      "tracks/%d/path = NodePath(\"%s\")" % (i, path), "tracks/%d/interp = %d" % (i, interp),
                      "tracks/%d/loop_wrap = true" % i])

    order = ["root", "board", "foot_l", "foot_r", "rider"]
    for tgt in order:
        if tgt in clip.pos:
            head("position_3d", paths[tgt])
            keys = []
            for t, v in clip.pos[tgt]:
                keys += [fmt(t), "1", fmt(v[0]), fmt(v[1]), fmt(v[2])]
            lines.append("tracks/%d/keys = PackedFloat32Array(%s)" % (i, ", ".join(keys)))
            i += 1
        if tgt in clip.rot:
            head("rotation_3d", paths[tgt])
            keys = []
            qs = _qcanon([q for _, q in clip.rot[tgt]])
            for (t, _), q in zip(clip.rot[tgt], qs):
                keys += [fmt(t), "1", fmt(q[0]), fmt(q[1]), fmt(q[2]), fmt(q[3])]
            lines.append("tracks/%d/keys = PackedFloat32Array(%s)" % (i, ", ".join(keys)))
            i += 1
    for prop in sorted(clip.values):
        head("value", "%s:%s" % (paths["self"], prop))
        ks = clip.values[prop]
        lines.append("tracks/%d/keys = {\n\"times\": PackedFloat32Array(%s),\n\"transitions\": PackedFloat32Array(%s),\n\"update\": 0,\n\"values\": [%s]\n}" % (
            i, ", ".join(fmt(t) for t, _ in ks), ", ".join("1" for _ in ks), ", ".join(fmt(v) for _, v in ks)))
        i += 1
    if clip.events:
        head("method", paths["self"])
        ev = sorted(clip.events)
        lines.append("tracks/%d/keys = {\n\"times\": PackedFloat32Array(%s),\n\"transitions\": PackedFloat32Array(%s),\n\"values\": [%s]\n}" % (
            i, ", ".join(fmt(t) for t, _ in ev), ", ".join("1" for _ in ev),
            ", ".join("{\n\"args\": [\"%s\"],\n\"method\": &\"_on_skate_event\"\n}" % name for _, name in ev)))
        i += 1
    return lines, i


def animation_body(clip: Clip, target: str = "node") -> List[str]:
    out = ["resource_name = \"%s\"" % clip.name, "length = %s" % fmt(clip.length)]
    if clip.loop:
        out.append("loop_mode = 1")
    out.append("step = %s" % fmt(STEP))
    lines, _ = _tracks_text(clip, target)
    return out + lines


def animation_tres(clip: Clip, target: str = "node") -> str:
    return "[gd_resource type=\"Animation\" format=3]\n\n[resource]\n" + "\n".join(animation_body(clip, target)) + "\n"


def library_tres(clips: List[Clip], target: str = "node") -> str:
    parts = ["[gd_resource type=\"AnimationLibrary\" format=3]\n"]
    for c in clips:
        parts.append("[sub_resource type=\"Animation\" id=\"Animation_%s\"]\n%s\n" % (c.name, "\n".join(animation_body(c, target))))
    data = ",\n".join("&\"%s\": SubResource(\"Animation_%s\")" % (c.name, c.name) for c in clips)
    parts.append("[resource]\n_data = {\n%s\n}\n" % data)
    return "\n".join(parts)


# --------------------------------------------------------------------------------------------- from telemetry

def _downsample(ticks: List[dict], i0: int, i1: int) -> List[dict]:
    """30 Hz frames from 60 Hz ticks (every second tick, last tick always kept), plus both ticks either side of a
    discontinuity (grind snap, landing, manual pivot, bail, or any tick whose position / board pose jumps) so the
    linear interpolation never smears a snap across 33 ms."""
    sel = set(range(i0, i1 + 1, 2))
    sel.add(i1)
    for i in range(i0 + 1, i1 + 1):
        a, b = ticks[i - 1], ticks[i]
        jump = math.dist(a["pos"], b["pos"]) - math.hypot(*a["vel"]) * DT
        pose = abs(a["board"]["pitch"] - b["board"]["pitch"]) + abs(a["board"]["roll"] - b["board"]["roll"]) + \
            abs(a.get("board_lift", 0.0) - b.get("board_lift", 0.0)) * 4
        if jump > 0.01 or pose > 0.04 or a["state"] != b["state"] or any(e in DISCONTINUITY or e.startswith("bail:") for e in b["events"]):
            sel.update((i - 1, i))
    return [ticks[i] for i in sorted(sel)]


DISCONTINUITY = {"pop", "land", "grind_start", "grind_end", "manual_start", "manual_end", "wall_hit"}


def _local(dx, dz, heading0):
    s, c = math.sin(-heading0), math.cos(-heading0)
    return (dx * c + dz * s, -dx * s + dz * c)


def clip_from_window(name: str, ticks: List[dict], i0: int, i1: int, root_motion=True, loop=False, family="",
                     board_override=None, rider_override=None, source="") -> Clip:
    frames = _downsample(ticks, i0, i1)
    t0 = ticks[i0]["t"]
    h0 = ticks[i0]["heading"]
    p0 = ticks[i0]["pos"]
    length = max(STEP, round(ticks[i1]["t"] - t0, 5))
    clip = Clip(name, length, loop, source or ticks[i0]["run"], family)
    for k, tk in enumerate(frames):
        t = round(tk["t"] - t0, 5) if k < len(frames) - 1 else length
        if root_motion:
            lx, lz = _local(tk["pos"][0] - p0[0], tk["pos"][2] - p0[2], h0)
            clip.key_pos("root", t, (lx, tk["pos"][1] - p0[1], lz))
            clip.key_rot("root", t, _quat_yxz(tk["heading"] - h0, 0.0, 0.0))
        b = tk["board"]
        yaw_rel, pitch, roll = b["yaw"] - tk["heading"], b["pitch"], b["roll"]
        lift = tk.get("board_lift", 0.0)
        if board_override:
            yaw_rel, pitch, roll, lift = board_override(k, t, length, yaw_rel, pitch, roll, lift)
        clip.key_pos("board", t, (0.0, lift, 0.0))
        clip.key_rot("board", t, _quat_yxz(yaw_rel, pitch, roll))
        open_ = 0.0 if tk["ik_weight"] >= 1.0 else (0.12 if tk["state"] == "air" else 0.0)
        clip.key_pos("foot_l", t, (0.0, GRIP_Y + open_, FOOT_FRONT_Z))
        clip.key_pos("foot_r", t, (0.0, GRIP_Y + open_, FOOT_REAR_Z))
        r = tk["rider"]
        dy, lean = tk["pelvis_y"] - PELVIS_STAND, r["lean"]
        if rider_override:
            dy, lean = rider_override(k, t, length, dy, lean)
        clip.key_pos("rider", t, (0.0, dy, 0.0))
        clip.key_rot("rider", t, _quat_yxz(0.0, 0.0, lean))
        clip.key_val("ik_weight", t, tk["ik_weight"])
        clip.key_val("balance", t, max(-1.0, min(1.0, roll / 0.12)) if tk["state"] == "grind" else 0.0)
        clip.contacts.append(_contacts_frame(tk, t))
    for tk in ticks[i0:i1 + 1]:
        for e in tk["events"]:
            if e in EVENT_KEYS or e.startswith("bail:"):
                clip.events.append((round(min(length, tk["t"] - t0), 5), e))
    clip.meta = {"start_tick": ticks[i0]["tick"], "end_tick": ticks[i1]["tick"], "heading0": round(h0, 6), "origin": p0}
    return clip


def _contacts_frame(tk: dict, t: float) -> dict:
    q = tk["board"]["quat"]
    fwd = (math.sin(tk["heading"]), 0.0, math.cos(tk["heading"]))
    poles = {}
    for side, fp in tk["feet"].items():
        poles[side] = [round(fp[0] + fwd[0] * 0.5, 5), round(fp[1] + 0.5, 5), round(fp[2] + fwd[2] * 0.5, 5)]
    return {"t": t, "tick": tk["tick"], "FootSocket_L": tk["feet"]["l"], "FootSocket_R": tk["feet"]["r"],
            "FootSocket_L_board": [0.0, GRIP_Y, FOOT_FRONT_Z], "FootSocket_R_board": [0.0, GRIP_Y, FOOT_REAR_Z],
            "ball_of_foot": {"l": tk["ik_weight"] >= 1.0, "r": tk["ik_weight"] >= 1.0},
            "wheels": [{"id": w["id"], "grounded": w["grounded"], "pos": w["pos"], "n": w["n"]} for w in tk["wheels"]],
            "pelvis_y": tk["pelvis_y"], "ik_weight": tk["ik_weight"], "knee_poles": poles,
            "events": [e for e in tk["events"] if e in EVENT_KEYS or e.startswith("bail:")]}


def _find(ticks, event, start=0):
    for i in range(start, len(ticks)):
        if event in ticks[i]["events"]:
            return i
    return None


def _find_phase(ticks, phase, start=0):
    for i in range(start, len(ticks)):
        if ticks[i]["phase"] == phase:
            return i
    return None


def _smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def template_clips(runs: Dict[str, List[dict]]) -> List[Clip]:
    """Build the 26 starter-spec clip names from representative telemetry (board + root + pelvis corrections).
    `runs` maps a family key -> telemetry ticks of a PASS run: grind, gap_kickflip, manual, drop_ollie, bail, cruise."""
    clips: List[Clip] = []
    def with_runup(keys, ev="pop"):
        for k in keys:
            tk = runs.get(k)
            if tk:
                i = _find(tk, ev)
                if i is not None and i >= 20:
                    return tk
        return None
    g = with_runup(("grind", "grind_board", "valley_grind"), "pop") or runs.get("grind") or runs.get("drop_ollie")
    og = with_runup(("drop_ollie", "curb_hop", "grind", "grind_board")) or g
    # --- ride / carve / crouch / push: from the approach of any run
    base = runs.get("cruise") or g
    i0 = 0
    i1 = min(len(base) - 1, i0 + 30)

    def flat_board(roll=0.0, pitch=0.0):
        return lambda k, t, L, y, p, r, lift: (0.0, pitch, roll, 0.0)
    clips.append(clip_from_window("ride_idle", base, i0, i1, root_motion=False, loop=True, family="ride",
                                  board_override=flat_board(), rider_override=lambda k, t, L, dy, lean: (-0.0625 - 0.01 * math.sin(2 * math.pi * t / L), 0.0)))
    clips.append(clip_from_window("crouch_ride", base, i0, i1, root_motion=False, loop=True, family="ride",
                                  board_override=flat_board(), rider_override=lambda k, t, L, dy, lean: (-0.15, 0.0)))
    lean = math.radians(15.0)
    clips.append(clip_from_window("carve_l", base, i0, i1, root_motion=False, loop=True, family="ride",
                                  board_override=flat_board(roll=-lean * 0.6), rider_override=lambda k, t, L, dy, l: (-0.09, -lean)))
    clips.append(clip_from_window("carve_r", base, i0, i1, root_motion=False, loop=True, family="ride",
                                  board_override=flat_board(roll=lean * 0.6), rider_override=lambda k, t, L, dy, l: (-0.09, lean)))
    for name, dur in (("skate_push_l", 0.9), ("skate_push_fast", 0.6)):
        n = int(round(dur * 60))
        j0 = _find(base, "push") or 0
        j1 = min(len(base) - 1, j0 + n)
        clips.append(clip_from_window(name, base, j0, j1, root_motion=False, family="push", board_override=flat_board(),
                                      rider_override=lambda k, t, L, dy, l: (-0.0625 - 0.04 * math.sin(math.pi * min(1.0, t / L)), 0.0)))
        clips[-1].events = [(0.0, "push")]
    # --- ollie family from the grind (or drop) run
    pop = _find(og, "pop")
    crouch = _find(og, "crouch")
    land = _find(og, "grind_start", pop) or _find(og, "land", pop)
    if pop is not None:
        c0 = crouch if crouch is not None and pop - 18 <= crouch < pop - 9 else max(0, pop - 18)   # >= 0.15 s, <= 0.3 s wind-up
        clips.append(clip_from_window("ollie_charge", og, c0, pop, root_motion=False, loop=True, family="ollie"))
        p1 = min(len(og) - 1, pop + 21)   # 0.35 s
        clips.append(clip_from_window("ollie_pop", og, pop, p1, root_motion=True, family="ollie"))
        a0, a1 = p1, max(p1 + 6, (land or p1 + 30) - 12)
        clips.append(clip_from_window("air_hang", og, a0, min(len(og) - 1, a1), root_motion=False, loop=True, family="air"))
        if land:
            clips.append(clip_from_window("air_prep_land", og, max(pop, land - 12), land, root_motion=False, family="air"))
    # --- grind balance poses
    gs = _find(g, "grind_start")
    if gs is not None:
        ge = min(len(g) - 1, (_find(g, "grind_end", gs) or gs + 60))
        ge = min(ge, gs + 60)
        for name, off in (("grind_50_balance_l", -0.12), ("grind_50_balance_c", 0.0), ("grind_50_balance_r", 0.12)):
            clips.append(clip_from_window(name, g, gs, ge, root_motion=False, loop=True, family="grind",
                                          board_override=lambda k, t, L, y, p, r, lift, o=off: (y, p, o + 0.03 * math.sin(2 * math.pi * t / L), lift),
                                          rider_override=lambda k, t, L, dy, l, o=off: (dy, -o * 1.5)))
            clips[-1].values["balance"] = [(t, max(-1.0, min(1.0, off / 0.12))) for t, _ in clips[-1].values["balance"]]
    # --- flips over the measured air time (gap kickflip run, else the grind pop)
    # flat-ground-ish air for the generic flip clips; the big stair gap stays a signature clip
    kf = runs.get("curb_hop") or runs.get("drop_ollie") or runs.get("gap_kickflip") or g
    kp = _find(kf, "pop")
    kl = _find(kf, "land", kp or 0) or _find(kf, "grind_start", kp or 0)
    if kp is not None and kl is not None:
        air = kf[kl]["t"] - kf[kp]["t"]
        dur = min(0.30, max(0.25, air * 0.55))
        start = 0.06

        def flip(axis, total):
            def ov(k, t, L, y, p, r, lift):
                u = _smooth((t - start) / dur)
                ang = total * u
                if axis == "roll":
                    return (y, p, ang, lift)
                return (y + ang, p, r, lift)
            return ov
        for name, axis, total in (("kickflip", "roll", 2 * math.pi), ("heelflip", "roll", -2 * math.pi), ("shuvit", "yaw", math.pi)):
            clips.append(clip_from_window(name, kf, kp, kl, root_motion=True, family="trick", board_override=flip(axis, total)))
            clips[-1].meta.update({"measured_air_time": round(air, 5), "flip_duration": round(dur, 5),
                                   "level_before_land_s": round(air - start - dur, 5)})
        for name, (pp, rr) in (("grab_indy", (0.10, 0.18)), ("grab_melon", (0.10, -0.18))):
            def grab(k, t, L, y, p, r, lift, pp=pp, rr=rr):
                hold = min(_smooth(t / 0.2), _smooth((L - t) / 0.2))   # pose by frame 6, release 6 frames before landing
                return (y, p + pp * hold, r + rr * hold, lift)
            clips.append(clip_from_window(name, kf, kp, kl, root_motion=True, family="trick", board_override=grab,
                                          rider_override=lambda k, t, L, dy, l: (dy - 0.12 * min(_smooth(t / 0.2), _smooth((L - t) / 0.2)), l)))
    # --- manual poses
    m = runs.get("manual")
    if m:
        ms = _find(m, "manual_start")
        me = _find(m, "manual_end", ms or 0) or (ms or 0) + 30
        if ms is not None:
            me = min(me, ms + 45)
            for name, off in (("manual_l", -0.06), ("manual_c", 0.0), ("manual_r", 0.06)):
                clips.append(clip_from_window(name, m, ms, me, root_motion=False, loop=True, family="manual",
                                              board_override=lambda k, t, L, y, p, r, lift, o=off: (y, p, o, lift)))
                clips[-1].values["balance"] = [(t, off / 0.06) for t, _ in clips[-1].values["balance"]]
    # --- landings (soft from the lowest fall, heavy from the biggest)
    lands = []
    for key, tk in runs.items():
        i = _find(tk, "land")
        if i is not None and i + 21 < len(tk) and i > 0:
            fall_v = max(0.0, -(tk[i - 1]["vel"][1])) if i > 0 else 0.0
            lands.append((fall_v, key, i))
    lands.sort()
    if lands:
        for name, (fv, key, i) in (("land_soft", lands[0]), ("land_heavy", lands[-1])):
            tk = runs[key]
            clips.append(clip_from_window(name, tk, i, min(len(tk) - 1, i + 21), root_motion=True, family="land"))
            clips[-1].meta["fall_speed"] = round(fv, 5)
    # --- bail runout: the board shoots ahead and stops, rider stumbles
    b = runs.get("bail")
    if b:
        bi = next((i for i, t in enumerate(b) if any(e.startswith("bail:") for e in t["events"])), None)
        if bi is not None:
            b1 = min(len(b) - 1, bi + 60)

            def board_eject(k, t, L, y, p, r, lift):
                return (y + 1.2 * _smooth(t / L), p, r + 0.6 * _smooth(t / L), lift)
            c = clip_from_window("bail_runout", b, bi, b1, root_motion=True, family="bail", board_override=board_eject)
            c.pos["board"] = [(t, (0.0, 0.05 * math.sin(math.pi * min(1, t / 0.4)), 2.4 * _smooth(t / c.length))) for t, _ in c.pos["board"]]
            clips.append(c)
    # --- get-up and mount (board on the ground, rider rises / board drops from carry)
    base_i1 = min(len(base) - 1, 60)
    c = clip_from_window("getup_front", base, 0, base_i1, root_motion=False, family="bail", board_override=flat_board(),
                         rider_override=lambda k, t, L, dy, l: (-0.55 * (1 - _smooth(t / L)), 0.0))
    c.values["ik_weight"] = [(t, 0.0 if t < c.length * 0.8 else 1.0) for t, _ in c.values["ik_weight"]]
    clips.append(c)
    c = clip_from_window("board_drop_mount", base, 0, min(len(base) - 1, 30), root_motion=False, family="mount", board_override=flat_board())
    carry_q = _quat_yxz(0.0, math.pi / 2, 0.0)
    ride_q = _quat_yxz(0.0, 0.0, 0.0)
    keys = []
    for t, _ in c.rot["board"]:
        u = _smooth(t / c.length)
        keys.append((t, _slerp(carry_q, ride_q, u)))
    c.rot["board"] = keys
    c.pos["board"] = [(t, (0.36 * (1 - _smooth(t / c.length)), 0.55 * (1 - _smooth(t / c.length)), 0.0)) for t, _ in c.pos["board"]]
    c.values["ik_weight"] = [(t, _smooth(t / c.length)) for t, _ in c.values["ik_weight"]]
    clips.append(c)
    order = {n: i for i, n in enumerate(STARTER_CLIPS)}
    clips = [c for c in clips if c.name in order]
    clips.sort(key=lambda c: order[c.name])
    return clips


def _slerp(a, b, u):
    d = sum(x * y for x, y in zip(a, b))
    if d < 0:
        b, d = tuple(-x for x in b), -d
    if d > 0.9995:
        return _qnorm(tuple(x + (y - x) * u for x, y in zip(a, b)))
    th = math.acos(d)
    s = math.sin(th)
    return tuple((math.sin((1 - u) * th) * x + math.sin(u * th) * y) / s for x, y in zip(a, b))


def signature_clip(name: str, ticks: List[dict], envelope: dict) -> Clip:
    c = clip_from_window(name, ticks, 0, len(ticks) - 1, root_motion=True, family="signature")
    c.meta["validity_envelope"] = envelope
    return c


# --------------------------------------------------------------------------------------------- fit check (4.7)

def _lerp(a, b, u):
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def _sample(keys, t):
    if t <= keys[0][0]:
        return keys[0][1]
    for i in range(1, len(keys)):
        if t <= keys[i][0]:
            t0, v0 = keys[i - 1]
            t1, v1 = keys[i]
            u = (t - t0) / (t1 - t0) if t1 > t0 else 0.0
            return _lerp(v0, v1, u)
    return keys[-1][1]


def fit_check(clip: Clip, ticks: List[dict], world, stairs_info=None) -> dict:
    """Replay the baked clip at 60 Hz against the colliders: float, clip, foot-to-socket, pelvis floor, timing,
    plus the visual-stairs gap for runs on a smooth stair slab."""
    if "root" not in clip.pos:
        return {"checked": False}
    h0 = clip.meta["heading0"]
    p0 = clip.meta["origin"]
    s0 = clip.meta["start_tick"]
    rq = _qcanon([q for _, q in clip.rot["root"]])
    rkeys = list(zip([t for t, _ in clip.rot["root"]], rq))
    bq = _qcanon([q for _, q in clip.rot["board"]])
    bkeys = list(zip([t for t, _ in clip.rot["board"]], bq))
    worst_float = worst_clip = worst_foot = 0.0
    float_run = 0
    float_viol = clip_viol = foot_viol = pelvis_viol = 0
    stairs_gap = 0.0
    for tk in ticks[s0: clip.meta["end_tick"] + 1]:
        t = tk["t"] - ticks[s0]["t"]
        lp = _sample(clip.pos["root"], t)
        s, c = math.sin(h0), math.cos(h0)
        wx, wz = p0[0] + lp[0] * c + lp[2] * s, p0[2] - lp[0] * s + lp[2] * c
        wy = p0[1] + lp[1]
        q_root = _qnorm(_sample(rkeys, t))
        q_world = _qmul(_quat_yxz(h0, 0, 0), _qmul(q_root, _qnorm(_sample(bkeys, t))))
        lift = _sample(clip.pos["board"], t)[1]
        grounded = tk["state"] == "ride"
        gaps = []
        for wid, (bx, bz) in WHEELS.items():
            p = _rot(q_world, (bx, WHEEL_R, bz))
            px, py, pz = wx + p[0], wy + lift + p[1], wz + p[2]
            sup = world.support(px, pz, py + 0.1).y
            gaps.append(py - WHEEL_R - sup)
        if grounded and not tk["input"]["manual"]:
            mg = min(gaps)
            if mg > 0.03:
                float_run += 1
                worst_float = max(worst_float, mg)
                if float_run * DT > 0.3:
                    float_viol += 1
            else:
                float_run = 0
        if grounded and min(gaps) < -0.02:
            clip_viol += 1
            worst_clip = min(worst_clip, min(gaps))
        if tk["ik_weight"] >= 1.0:
            for side, lz in (("l", FOOT_FRONT_Z), ("r", FOOT_REAR_Z)):
                p = _rot(q_world, (0.0, GRIP_Y, lz))
                sock = (wx + p[0], wy + lift + p[1], wz + p[2])
                err = math.dist(sock, tk["feet"][side])
                worst_foot = max(worst_foot, err)
                if err > 0.02:
                    foot_viol += 1
        pel = wy + tk["pelvis_y"] - world.support(wx, wz, wy + 0.1).y
        if tk["state"] != "bail" and pel < 0.6:
            pelvis_viol += 1
        if stairs_info and tk["surface_tag"].startswith("stairs:") and grounded:
            for st in stairs_info:
                if st["name"] == tk["surface_tag"].split(":", 1)[1]:
                    run = abs(st["z_bottom"] - st["z_top"])
                    n = st["steps"]
                    u = abs(tk["pos"][2] - st["z_top"]) / run
                    i = min(n - 1, int(u * n))
                    tread_y = st["y_top"] + (st["y_bottom"] - st["y_top"]) * i / n
                    stairs_gap = max(stairs_gap, tread_y - tk["pos"][1])
    timing = []
    for te, name in clip.events:
        if name in ("pop", "land", "grind_start", "grind_end"):
            tick_t = round(te / DT)
            ref = [tk["tick"] - s0 for tk in ticks[s0: clip.meta["end_tick"] + 1] if name in tk["events"]]
            if ref:
                timing.append(abs(min(ref, key=lambda r: abs(r - tick_t)) - tick_t))
    out = {"checked": True, "float_violations": float_viol, "worst_float_m": round(worst_float, 4),
           "clip_violations": clip_viol, "worst_clip_m": round(worst_clip, 4), "foot_socket_violations": foot_viol,
           "worst_foot_socket_m": round(worst_foot, 4), "pelvis_floor_violations": pelvis_viol,
           "timing_max_ticks": max(timing) if timing else 0, "visual_stairs_gap_m": round(stairs_gap, 4)}
    out["green"] = clip_viol == 0 and float_viol == 0 and foot_viol == 0 and pelvis_viol == 0 and out["timing_max_ticks"] <= 2
    return out


# --------------------------------------------------------------------------------------------- export

def expected_samples(clip: Clip) -> List[dict]:
    """Three probe times per clip with the exact Board local transform the .tres encodes (Godot verify oracle)."""
    out = []
    for t in (0.0, round(clip.length / 2, 5), clip.length):
        pos = _sample(clip.pos["board"], t)
        bq = _qcanon([q for _, q in clip.rot["board"]])
        q = _qnorm(_sample(list(zip([tt for tt, _ in clip.rot["board"]], bq)), t))
        out.append({"t": t, "board_pos": [round(c, 5) for c in pos], "board_quat": [round(c, 5) for c in q]})
    return out


def finalize(clip: Clip) -> Clip:
    """Godot-safety pass (idempotent):
    * method keys: Godot keeps ONE method key per time (a second key at the same time replaces the first on load and
      leaves a dangling transition), so coincident events are spread 1 ms apart, in order, inside [0, length];
    * loop clips: Godot wraps t=length to t=0, so the last 25 % of every track is blended into the first key
      (seamless loop, and the sample at t=length equals the sample at t=0)."""
    if getattr(clip, "_final", False):
        return clip
    ev = sorted(clip.events, key=lambda e: (e[0], e[1]))
    out, last = [], -1.0
    for t, n in ev:
        t = max(t, last + 0.001) if last >= 0 else t
        out.append([t, n])
        last = t
    over = out[-1][0] - clip.length if out else 0.0
    if over > 1e-9:
        for i in range(len(out)):
            out[i][0] = round(max(0.0, out[i][0] - over), 5)
        for i in range(1, len(out)):   # re-spread if pushing back collided at 0
            if out[i][0] <= out[i - 1][0]:
                out[i][0] = round(out[i - 1][0] + 0.001, 5)
    clip.events = [(round(t, 5), n) for t, n in out]
    if clip.loop and clip.length > 0:
        L = clip.length
        w0 = 0.75 * L

        def blend(keys, is_quat=False):
            if not keys:
                return keys
            v0 = keys[0][1]
            res = []
            for t, v in keys:
                if t > w0:
                    u = _smooth((t - w0) / (L - w0))
                    if is_quat:
                        v = _slerp(_qnorm(v), _qnorm(v0), u)
                    elif isinstance(v, tuple):
                        v = _lerp(v, v0, u)
                    else:
                        v = v + (v0 - v) * u
                res.append((t, v))
            return res
        for k in clip.pos:
            clip.pos[k] = blend(clip.pos[k])
        for k in clip.rot:
            clip.rot[k] = blend(clip.rot[k], True)
        for k in clip.values:
            clip.values[k] = blend(clip.values[k])
    clip._final = True
    return clip


def export(clips: List[Clip], out_dir: str, fit: Dict[str, dict] = None, library_name="skate_gen", res_prefix="res://skate_gen") -> dict:
    for c in clips:
        finalize(c)
    os.makedirs(os.path.join(out_dir, "clips"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "contacts"), exist_ok=True)
    manifest = {"schema": SCHEMA_CLIPS, "tool": "skatepipe %s" % __version__, "fps": FPS, "library": library_name,
                "libraries": {"node": "%s.tres" % library_name, "bone": "%s_bone.tres" % library_name},
                "track_paths": TRACK_PATHS, "clips": []}
    for c in clips:
        text = animation_tres(c, "node")
        with open(os.path.join(out_dir, "clips", c.name + ".tres"), "w", newline="\n") as f:
            f.write(text)
        with open(os.path.join(out_dir, "contacts", c.name + ".contacts.json"), "w", newline="\n") as f:
            json.dump({"clip": c.name, "fps": FPS, "frames": c.contacts}, f, separators=(",", ":"), sort_keys=True)
        manifest["clips"].append({"name": c.name, "family": c.family, "length": c.length, "loop": c.loop, "source_run": c.source,
                                  "tracks": sum(len(d) for d in (c.pos, c.rot, c.values)) + (1 if c.events else 0),
                                  "keys": sum(len(v) for d in (c.pos, c.rot, c.values) for v in d.values()),
                                  "events": [[t, n] for t, n in sorted(c.events)], "meta": c.meta,
                                  "sha256": hashlib.sha256(text.encode()).hexdigest(), "expected": expected_samples(c),
                                  "fit_check": (fit or {}).get(c.name)})
    for target, fname in (("node", library_name + ".tres"), ("bone", library_name + "_bone.tres")):
        with open(os.path.join(out_dir, fname), "w", newline="\n") as f:
            f.write(library_tres(clips, target))
    with open(os.path.join(out_dir, "skate_clips.json"), "w", newline="\n") as f:
        json.dump(manifest, f, indent=1, sort_keys=True)
    return manifest


# --------------------------------------------------------------------------------------------- .tres reader (tests / tools)

def parse_tres(text: str) -> dict:
    """Tiny reader for the files this module writes: header, resources and tracks (type, path, keys)."""
    import re
    out = {"header": None, "resources": []}
    cur = None
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("[gd_resource"):
            out["header"] = ln
        elif ln.startswith("[sub_resource") or ln.startswith("[resource]"):
            m = re.search(r'id="([^"]+)"', ln)
            cur = {"id": m.group(1) if m else None, "props": {}, "tracks": {}}
            out["resources"].append(cur)
        elif cur is not None and " = " in ln:
            k, v = ln.split(" = ", 1)
            if v.startswith("{") and not v.endswith("}"):
                buf = [v]
                while not lines[i].rstrip().endswith("}") or lines[i] == v:
                    i += 1
                    buf.append(lines[i])
                    if lines[i] == "}":
                        break
                v = "\n".join(buf)
            m = re.match(r"tracks/(\d+)/(\w+)", k)
            if m:
                cur["tracks"].setdefault(int(m.group(1)), {})[m.group(2)] = v
            else:
                cur["props"][k] = v
        i += 1
    return out


def packed_floats(v: str) -> List[float]:
    inner = v[v.index("(") + 1: v.rindex(")")]
    return [float(x) for x in inner.split(",")] if inner.strip() else []
