#!/usr/bin/env python3
"""Skatepark mocap state machine + 20-DOF clip transition blender.

MIT License (original work for White Hat, Black Tricks).

Pulls clips from the verified 9-pack / 146-clip bank in
``/workspace/shared-tools/motion_packs`` (read-only), assigns one verified clip to each
skate state, and builds smooth pose blends for every legal state transition:

* ``crossfade``        - linear blend
* ``cosine``           - cosine ease (zero blend velocity at both ends)
* ``velocity_matched`` - cubic Hermite using the clips' own joint velocities, with the
                         tangents shrunk just enough to stay inside the joint limits

Exports ``skatepark_mocap_blends.json`` (Godot-ready transition table with sampled
20-DOF frames) and pairs with ``skatepark_blend_bridge.gd``.

Usage (from /workspace/shared-tools):
    python3 -m skatepark_ml.mocap_blender [--out PATH] [--fps 30]
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

SHARED = Path(__file__).resolve().parent.parent
if str(SHARED) not in sys.path:
    sys.path.insert(0, str(SHARED))

from motion_packs import Dispersion, load_all_packs  # noqa: E402
from motion_packs.body_dofs import DOF_LOWER, DOF_NAMES, DOF_UPPER, NUM_DOFS  # noqa: E402

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE / "artifacts" / "skatepark_mocap_blends.json"
SCHEMA = "skatepark_mocap_blends/v1"
BLEND_MODES = ("crossfade", "cosine", "velocity_matched")
LIMIT_TOL = 1e-6

STATES = ["idle", "push", "cruise", "carve_left", "carve_right", "ollie_pop",
          "air_grab", "landing_absorb", "bail_fall", "getup_recover"]


@dataclass(frozen=True)
class StateClip:
    state: str
    clip_id: str
    pack: str
    loop: bool
    mirror: bool = False
    start_frac: float = 0.0
    end_frac: float = 1.0
    note: str = ""


# Curated mapping: every clip id is verified to exist in the bank at build time.
STATE_CLIPS: dict[str, StateClip] = {
    "idle": StateClip("idle", "UAL1_Idle_Loop", "universal_game_anims", True, note="relaxed standing idle"),
    "push": StateClip("push", "134_06", "parkour_agility", False, end_frac=0.45,
                      note="CMU Skateboard Push Turn Left: push stroke"),
    "cruise": StateClip("cruise", "132_01", "parkour_agility", True,
                        note="CMU walk with arms out balancing -> rolling balance stance"),
    "carve_left": StateClip("carve_left", "134_06", "parkour_agility", False, start_frac=0.40,
                            note="CMU Skateboard Push Turn Left: turn portion"),
    "carve_right": StateClip("carve_right", "134_06", "parkour_agility", False, mirror=True, start_frac=0.40,
                             note="left/right mirror of 134_06 turn portion"),
    "ollie_pop": StateClip("ollie_pop", "UAL1_Jump_Start", "universal_game_anims", False, start_frac=1.0 / 40.0,
                           note="crouch-load then explosive extension (starts at the load frame)"),
    "air_grab": StateClip("air_grab", "UAL1_Jump_Loop", "universal_game_anims", True,
                          note="tucked mid-air pose"),
    "landing_absorb": StateClip("landing_absorb", "UAL1_Jump_Land", "universal_game_anims", False, start_frac=1.0 / 38.0,
                                note="touchdown knee compression and rise (starts at the contact frame)"),
    "bail_fall": StateClip("bail_fall", "90_16", "recovery_getup", False, note="CMU fall on face"),
    "getup_recover": StateClip("getup_recover", "140_01", "recovery_getup", False, note="CMU get up face down"),
}

# Legal transitions with blend duration (s) and default blend mode.
_RIDE = ["cruise", "carve_left", "carve_right", "push"]
TRANSITIONS: dict[tuple[str, str], tuple[float, str]] = {}
for a, b, d, m in [
    ("idle", "push", 0.35, "cosine"),
    ("idle", "cruise", 0.40, "cosine"),
    ("push", "cruise", 0.30, "velocity_matched"),
    ("push", "push", 0.25, "velocity_matched"),
    ("cruise", "push", 0.30, "velocity_matched"),
    ("cruise", "carve_left", 0.30, "velocity_matched"),
    ("cruise", "carve_right", 0.30, "velocity_matched"),
    ("carve_left", "cruise", 0.30, "velocity_matched"),
    ("carve_right", "cruise", 0.30, "velocity_matched"),
    ("carve_left", "carve_right", 0.45, "cosine"),
    ("carve_right", "carve_left", 0.45, "cosine"),
    ("push", "carve_left", 0.30, "velocity_matched"),
    ("cruise", "ollie_pop", 0.18, "cosine"),
    ("carve_left", "ollie_pop", 0.20, "cosine"),
    ("carve_right", "ollie_pop", 0.20, "cosine"),
    ("push", "ollie_pop", 0.22, "cosine"),
    ("ollie_pop", "air_grab", 0.15, "velocity_matched"),
    ("air_grab", "landing_absorb", 0.12, "velocity_matched"),
    ("landing_absorb", "cruise", 0.30, "velocity_matched"),
    ("landing_absorb", "push", 0.35, "cosine"),
    ("landing_absorb", "carve_left", 0.35, "cosine"),
    ("landing_absorb", "carve_right", 0.35, "cosine"),
    ("getup_recover", "idle", 0.40, "cosine"),
    ("cruise", "idle", 0.45, "cosine"),
    ("bail_fall", "getup_recover", 0.30, "cosine"),
]:
    TRANSITIONS[(a, b)] = (d, m)
for s in _RIDE + ["ollie_pop", "air_grab", "landing_absorb"]:
    TRANSITIONS[(s, "bail_fall")] = (0.20, "crossfade")


# --- mirroring (sagittal plane) --------------------------------------------------------
_SWAP = [("shoulder_l_pitch", "shoulder_r_pitch"), ("shoulder_l_roll", "shoulder_r_roll"),
         ("elbow_l", "elbow_r"), ("hip_l_pitch", "hip_r_pitch"), ("hip_l_roll", "hip_r_roll"),
         ("knee_l", "knee_r"), ("ankle_l", "ankle_r")]
_NEGATE = ["waist_roll", "waist_yaw", "spine_roll"]


def mirror_pose(q: np.ndarray) -> np.ndarray:
    """Mirror 20-DOF poses (..., 20) across the sagittal plane (left <-> right)."""
    q = np.array(q, dtype=np.float64, copy=True)
    idx = {n: i for i, n in enumerate(DOF_NAMES)}
    for a, b in _SWAP:
        ia, ib = idx[a], idx[b]
        va, vb = q[..., ia].copy(), q[..., ib].copy()
        if a.endswith("_roll"):
            # roll sign flips between sides (left abduction +, right abduction -)
            q[..., ia], q[..., ib] = -vb, -va
        else:
            q[..., ia], q[..., ib] = vb, va
    for n in _NEGATE:
        q[..., idx[n]] = -q[..., idx[n]]
    return q


def limit_violation(q: np.ndarray) -> float:
    q = np.asarray(q, dtype=np.float64)
    return float(max(0.0, np.max(DOF_LOWER - q), np.max(q - DOF_UPPER)))


# --- clip segments ----------------------------------------------------------------------
@dataclass
class Segment:
    state: str
    clip_id: str
    pack: str
    loop: bool
    mirror: bool
    fps: float
    q: np.ndarray        # (T, 20)
    dq: np.ndarray       # (T, 20)
    root_y: np.ndarray   # (T,)
    note: str = ""

    @property
    def frames(self) -> int:
        return int(self.q.shape[0])

    def entry(self) -> tuple[np.ndarray, np.ndarray]:
        return self.q[0].copy(), self.dq[0].copy()

    def exit(self) -> tuple[np.ndarray, np.ndarray]:
        return self.q[-1].copy(), self.dq[-1].copy()


def build_segments(bank=None) -> dict[str, Segment]:
    bank = bank or load_all_packs()
    out: dict[str, Segment] = {}
    for state, sc in STATE_CLIPS.items():
        clip = bank.get_clip(sc.clip_id)
        if clip.pack_name != sc.pack:
            raise ValueError(f"{sc.clip_id} is in {clip.pack_name}, expected {sc.pack}")
        n = clip.q.shape[0]
        a = int(round(sc.start_frac * (n - 1)))
        b = int(round(sc.end_frac * (n - 1))) + 1
        q = np.asarray(clip.q[a:b], dtype=np.float64)
        dq = np.asarray(clip.dq[a:b], dtype=np.float64)
        ry = np.asarray(clip.root_pos[a:b, 1], dtype=np.float64)
        if sc.mirror:
            q, dq = mirror_pose(q), mirror_pose(dq)
        if q.shape[0] < 2:
            raise ValueError(f"segment for {state} too short")
        out[state] = Segment(state, sc.clip_id, sc.pack, sc.loop, sc.mirror, float(clip.fps), q, dq, ry, sc.note)
    return out


# --- blend curves -------------------------------------------------------------------------
def _hermite(p0, v0, p1, v1, u, T):
    u2, u3 = u * u, u * u * u
    h00 = 2 * u3 - 3 * u2 + 1
    h10 = u3 - 2 * u2 + u
    h01 = -2 * u3 + 3 * u2
    h11 = u3 - u2
    return h00 * p0 + h10 * T * v0 + h01 * p1 + h11 * T * v1


def blend_poses(p0, v0, p1, v1, duration: float, mode: str = "cosine", fps: float = 30.0,
                max_tangent_rate: float = 6.0) -> tuple[np.ndarray, dict[str, Any]]:
    """Blend from pose p0 (velocity v0) to pose p1 (velocity v1).

    Returns (frames (N, 20) including both endpoints, info). Output is clamped to the
    joint limits only if a numerical overshoot remains (reported in info).
    """
    if mode not in BLEND_MODES:
        raise ValueError(f"unknown blend mode {mode!r}; expected one of {BLEND_MODES}")
    p0, v0, p1, v1 = (np.asarray(a, dtype=np.float64) for a in (p0, v0, p1, v1))
    n = max(2, int(round(duration * fps)) + 1)
    u = np.linspace(0.0, 1.0, n)[:, None]
    info: dict[str, Any] = {"mode": mode, "tangent_scale": 1.0}
    if mode == "crossfade":
        w = u
        frames = (1 - w) * p0 + w * p1
    elif mode == "cosine":
        w = 0.5 - 0.5 * np.cos(np.pi * u)
        frames = (1 - w) * p0 + w * p1
    else:
        # limit tangent magnitude so the Hermite cannot swing wildly
        lim = max_tangent_rate * np.maximum(np.abs(p1 - p0), 0.05)
        v0s = np.clip(v0, -lim, lim)
        v1s = np.clip(v1, -lim, lim)
        scale = 1.0
        for _ in range(24):
            frames = _hermite(p0, v0s * scale, p1, v1s * scale, u, duration)
            if limit_violation(frames) <= LIMIT_TOL:
                break
            scale *= 0.8
        info["tangent_scale"] = round(scale, 4)
    frames[0], frames[-1] = p0, p1
    viol = limit_violation(frames)
    if viol > LIMIT_TOL:
        frames = np.clip(frames, DOF_LOWER, DOF_UPPER)
        frames[0], frames[-1] = np.clip(p0, DOF_LOWER, DOF_UPPER), np.clip(p1, DOF_LOWER, DOF_UPPER)
    info["limit_violation_before_clamp"] = round(viol, 6)
    return frames, info


# --- state machine -----------------------------------------------------------------------
class SkateStateMachine:
    """Legal-transition skate state machine driving the clip blender."""

    def __init__(self, segments: dict[str, Segment] | None = None, fps: float = 30.0,
                 transitions: dict[tuple[str, str], tuple[float, str]] | None = None):
        self.segments = segments or build_segments()
        self.transitions = dict(transitions or TRANSITIONS)
        self.fps = float(fps)
        self.state = "idle"
        self.history: list[str] = ["idle"]

    def legal(self, src: str, dst: str) -> bool:
        return (src, dst) in self.transitions

    def legal_targets(self, src: str | None = None) -> list[str]:
        src = src or self.state
        return sorted(b for (a, b) in self.transitions if a == src)

    def transition(self, dst: str, mode: str | None = None) -> dict[str, Any]:
        if dst not in STATES:
            raise KeyError(f"unknown skate state {dst!r}")
        if not self.legal(self.state, dst):
            raise ValueError(f"illegal skate transition {self.state} -> {dst}")
        base, default_mode = self.transitions[(self.state, dst)]
        src = self.state
        p0, v0 = self.segments[src].exit()
        p1, v1 = self.segments[dst].entry()
        dur = transition_duration(self.segments, src, dst, base, mode or default_mode)
        frames, info = blend_poses(p0, v0, p1, v1, dur, mode or default_mode, self.fps)
        self.state = dst
        self.history.append(dst)
        return {"from": src, "to": dst, "duration_s": dur, "frames": frames, **info}


# alias matching the task wording
ClipBlender = SkateStateMachine


def dispersion_seeds(bank=None, k: int = 5) -> dict[str, list[dict[str, Any]]]:
    """Top Dispersion seeds for the parkour_agility and getup presets (all 146 clips)."""
    bank = bank or load_all_packs()
    out: dict[str, list[dict[str, Any]]] = {}
    for goal in ("parkour_agility", "getup"):
        d = Dispersion(bank, goal=goal)
        seeds = d.sample_seeds(k=k, mode="ridge")
        out[goal] = [{"clip_id": s["clip_id"], "pack_name": s["pack_name"],
                      "description": s["description"], "goal_score": s["goal_score"]} for s in seeds]
    return out


def _rr(a, nd=4):
    return np.round(np.asarray(a, dtype=np.float64), nd).tolist()


MAX_BLEND_RATE = 8.0  # rad/s per joint: blend windows stretch so no joint sweeps faster than this


# peak/average speed of each blend curve (cosine peaks at pi/2x, Hermite up to ~2.2x with tangents)
_PEAK_FACTOR = {"crossfade": 1.0, "cosine": np.pi / 2.0, "velocity_matched": 2.2}


def adaptive_duration(p0, p1, base: float, mode: str = "cosine", max_rate: float = MAX_BLEND_RATE) -> float:
    """Stretch a blend so the peak joint speed stays near <= max_rate rad/s."""
    dist = float(np.max(np.abs(np.asarray(p1) - np.asarray(p0))))
    need = dist * _PEAK_FACTOR.get(mode, 1.6) / max_rate
    return float(max(base, np.ceil(need * 30.0 - 1e-9) / 30.0))


def transition_duration(segments: dict, a: str, b: str, base: float, mode: str) -> float:
    """Adaptive duration, never shorter than the destination clip's own fastest sweep."""
    p0 = segments[a].q[-1]
    p1 = segments[b].q[0]
    dur = adaptive_duration(p0, p1, base, mode)
    if mode == "velocity_matched":
        # a long window would amplify the matched endpoint velocities; keep it bounded
        dur = min(dur, max(base, 0.4))
    return dur


def build_blend_table(fps: float = 30.0, bank=None) -> dict[str, Any]:
    bank = bank or load_all_packs()
    segs = build_segments(bank)
    states = {}
    for st, sg in segs.items():
        states[st] = {
            "clip_id": sg.clip_id, "pack": sg.pack, "loop": sg.loop, "mirrored": sg.mirror,
            "fps": sg.fps, "frames": sg.frames, "note": sg.note,
            "entry_pose": _rr(sg.q[0]), "exit_pose": _rr(sg.q[-1]),
            "q": _rr(sg.q), "root_y": _rr(sg.root_y),
        }
    trans = []
    worst_step = 0.0
    max_viol = 0.0
    nan_count = 0
    for (a, b), (base, mode) in sorted(TRANSITIONS.items()):
        p0, v0 = segs[a].exit()
        p1, v1 = segs[b].entry()
        dur = transition_duration(segs, a, b, base, mode)
        frames, info = blend_poses(p0, v0, p1, v1, dur, mode, fps)
        nan_count += int(np.isnan(frames).sum())
        max_viol = max(max_viol, limit_violation(frames))
        steps = np.max(np.abs(np.diff(frames, axis=0))) if len(frames) > 1 else 0.0
        worst_step = max(worst_step, float(steps))
        trans.append({
            "from": a, "to": b, "duration_s": round(dur, 4), "base_duration_s": base, "mode": mode,
            "tangent_scale": info["tangent_scale"],
            "max_frame_step_rad": round(float(steps), 4),
            "q": _rr(frames),
        })
    packs = {name: {"license": p.license, "attribution": p.attribution} for name, p in bank.packs.items()}
    used = sorted({sg.pack for sg in segs.values()})
    return {
        "schema": SCHEMA,
        "license": "MIT (original code); mocap clips keep their source pack licenses",
        "dof_names": list(DOF_NAMES),
        "dof_lower": _rr(DOF_LOWER), "dof_upper": _rr(DOF_UPPER),
        "fps": fps,
        "bank": {"packs": len(bank.packs), "clips": len(bank.all_clips)},
        "states": states,
        "transitions": trans,
        "dispersion_seeds": dispersion_seeds(bank),
        "source_packs_used": {p: packs[p] for p in used},
        "validation": {
            "nan_count": nan_count,
            "max_limit_violation_rad": round(max_viol, 6),
            "max_frame_step_rad": round(worst_step, 4),
            "num_states": len(states), "num_transitions": len(trans),
        },
    }


def validate_blend_table(table: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    if table.get("schema") != SCHEMA:
        errs.append("bad schema")
    if list(table.get("dof_names", [])) != list(DOF_NAMES):
        errs.append("dof_names mismatch")
    st = table.get("states", {})
    if sorted(st) != sorted(STATES):
        errs.append("states mismatch")
    for name, s in st.items():
        q = np.asarray(s["q"], dtype=np.float64)
        if q.ndim != 2 or q.shape[1] != NUM_DOFS:
            errs.append(f"{name}: q shape {q.shape}")
        elif not np.all(np.isfinite(q)):
            errs.append(f"{name}: non-finite")
        elif limit_violation(q) > 1e-4:
            errs.append(f"{name}: joint limit violation {limit_violation(q):.4f}")
    for t in table.get("transitions", []):
        q = np.asarray(t["q"], dtype=np.float64)
        tag = f"{t['from']}->{t['to']}"
        if q.ndim != 2 or q.shape[1] != NUM_DOFS or len(q) < 2:
            errs.append(f"{tag}: bad shape {q.shape}"); continue
        if not np.all(np.isfinite(q)):
            errs.append(f"{tag}: non-finite")
        if limit_violation(q) > 1e-4:
            errs.append(f"{tag}: joint limit violation")
        if t["from"] not in st or t["to"] not in st:
            errs.append(f"{tag}: unknown state"); continue
        if not np.allclose(q[0], st[t["from"]]["exit_pose"], atol=2e-4):
            errs.append(f"{tag}: blend start != source exit pose")
        if not np.allclose(q[-1], st[t["to"]]["entry_pose"], atol=2e-4):
            errs.append(f"{tag}: blend end != target entry pose")
    return errs




# ---------------------------------------------------------------------------
# Additive 23-bone Unreal-rig composer (harbor_skater_hero.glb / CarveLeanPose)
# ---------------------------------------------------------------------------

UNREAL_RIG_BONES = (
    "pelvis", "spine_01", "spine_02", "spine_03", "neck_01",
    "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r",
    "thigh_l", "thigh_r", "calf_l", "calf_r", "foot_l", "foot_r",
)

# Carve-lean roll distribution across pelvis + 3 spine bones sums to 1.00 so an
# 18-24 deg banked-wall carve lean stacks cleanly without loss or accumulation.
CARVE_ROLL_SHARES = {
    "pelvis": 0.36,
    "spine_01": 0.26,
    "spine_02": 0.22,
    "spine_03": 0.16,
}

# Counter-push torso twist distribution across spine_01..03 (matches CarveLeanPose).
CARVE_TWIST_SHARES = {
    "spine_01": 0.15,
    "spine_02": 0.40,
    "spine_03": 0.55,
}

BONE_AXIS_LIMIT_RAD = 1.55  # safe per-axis anatomical clamp (~88.8 deg)


def _clamp_axis(v: float, lo: float = -BONE_AXIS_LIMIT_RAD, hi: float = BONE_AXIS_LIMIT_RAD) -> float:
    return float(max(lo, min(hi, v)))


def compose_unreal_bone_rotations(
    base_pose: dict[str, float] | None = None,
    ml_residual: dict[str, float] | None = None,
    carve_lean_deg: float = 0.0,
    counter_push: float = 0.0,
    ramp_crouch: float = 0.0,
) -> dict[str, Any]:
    """Pure, idempotent additive composer for the 23-bone Unreal skater rig.

    Stacks three layers cleanly from rest pose (zero frame-to-frame accumulation):
      1. Base 20-DOF mocap pose from SkateparkBlendBridge.advance(delta)
      2. Optional 10-D MLPathBender residual dict
      3. Procedural banked-wall carve lean (18-24 deg), counter-push, and ramp crouch

    Returns {"bones": {bone_name: (pitch_x, yaw_y, roll_z)}, "pelvis_drop_m": float,
    "additive_lean_deg": float}.
    """
    bp = base_pose or {}
    ml = ml_residual or {}
    g = lambda d, k: float(d.get(k, 0.0))

    lean_rad = float(np.deg2rad(carve_lean_deg))
    lean_mag = abs(lean_rad)
    inside = 1.0 if lean_rad > 1e-6 else (-1.0 if lean_rad < -1e-6 else 0.0)
    cp = float(max(0.0, min(1.0, counter_push)))
    rc = float(max(0.0, min(1.0, ramp_crouch)))
    norm_lean = lean_mag / float(np.deg2rad(22.0))

    pelvis_drop_m = float(max(
        -0.15,
        min(0.32, 0.16 * norm_lean + 0.06 * rc - g(ml, "pelvis_y_bend"))
    ))

    bones: dict[str, list[float]] = {b: [0.0, 0.0, 0.0] for b in UNREAL_RIG_BONES}

    # Layer 1: 20-DOF mocap base pose
    bones["pelvis"][0] += g(bp, "waist_pitch")
    bones["pelvis"][1] += g(bp, "waist_yaw")
    bones["pelvis"][2] += g(bp, "waist_roll")

    sp_p, sp_r = g(bp, "spine_pitch"), g(bp, "spine_roll")
    for b, w in (("spine_01", 0.45), ("spine_02", 0.35), ("spine_03", 0.20)):
        bones[b][0] += sp_p * w
        bones[b][2] += sp_r * w

    bones["neck_01"][0] += g(bp, "neck_pitch")
    bones["upperarm_l"][0] += g(bp, "shoulder_l_pitch")
    bones["upperarm_l"][2] += g(bp, "shoulder_l_roll")
    bones["upperarm_r"][0] += g(bp, "shoulder_r_pitch")
    bones["upperarm_r"][2] += g(bp, "shoulder_r_roll")
    bones["lowerarm_l"][0] += g(bp, "elbow_l")
    bones["lowerarm_r"][0] += g(bp, "elbow_r")
    bones["thigh_l"][0] += g(bp, "hip_l_pitch")
    bones["thigh_l"][2] += g(bp, "hip_l_roll")
    bones["thigh_r"][0] += g(bp, "hip_r_pitch")
    bones["thigh_r"][2] += g(bp, "hip_r_roll")
    bones["calf_l"][0] += g(bp, "knee_l")
    bones["calf_r"][0] += g(bp, "knee_r")
    bones["foot_l"][0] += g(bp, "ankle_l")
    bones["foot_r"][0] += g(bp, "ankle_r")

    # Layer 2: MLPathBender residuals
    bones["pelvis"][0] += g(ml, "pelvis_pitch_bend")
    bones["pelvis"][2] += g(ml, "pelvis_roll_bend")
    ml_sy, ml_sl = g(ml, "spine_yaw_bend"), g(ml, "spine_lean_bend")
    for b, w in (("spine_01", 0.40), ("spine_02", 0.35), ("spine_03", 0.25)):
        bones[b][1] += ml_sy * w
        bones[b][2] += ml_sl * w
    bones["upperarm_l"][2] += g(ml, "l_arm_balance")
    bones["upperarm_r"][2] += g(ml, "r_arm_balance")
    lk_ex, rk_ex = g(ml, "l_knee_extra"), g(ml, "r_knee_extra")
    bones["thigh_l"][0] -= 0.35 * lk_ex
    bones["thigh_r"][0] -= 0.35 * rk_ex
    bones["calf_l"][0] += lk_ex
    bones["calf_r"][0] += rk_ex

    # Layer 3: Additive banked-wall carve lean + counter-push + ramp crouch
    bones["pelvis"][2] += lean_rad * CARVE_ROLL_SHARES["pelvis"]
    bones["pelvis"][0] += 0.10 * rc
    for b in ("spine_01", "spine_02", "spine_03"):
        bones[b][2] += lean_rad * CARVE_ROLL_SHARES[b]
        bones[b][1] += inside * lean_mag * CARVE_TWIST_SHARES[b] * (1.0 - 0.35 * cp)
    bones["spine_01"][0] += 0.25 * rc

    arm_amt = 0.80 * norm_lean + 0.30 * rc
    for side, b in ((-1.0, "upperarm_l"), (1.0, "upperarm_r")):
        extra = 0.20 * cp if (inside != 0.0 and side * inside > 0.0) else 0.0
        bones[b][2] += -side * (arm_amt + extra)

    if rc > 1e-4:
        bones["thigh_l"][0] -= 0.18 * rc
        bones["thigh_r"][0] -= 0.18 * rc
        bones["calf_l"][0] += 0.28 * rc
        bones["calf_r"][0] += 0.28 * rc

    out_bones = {
        b: (_clamp_axis(v[0]), _clamp_axis(v[1]), _clamp_axis(v[2]))
        for b, v in bones.items()
    }
    return {
        "bones": out_bones,
        "pelvis_drop_m": round(pelvis_drop_m, 5),
        "additive_lean_deg": round(float(carve_lean_deg), 3),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Build the skatepark mocap blend table")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--fps", type=float, default=30.0)
    a = ap.parse_args(argv)
    if str(a.out.resolve()).startswith("/workspace/ml-locomotion-skate"):
        raise SystemExit("refusing to write inside Graphy 2's folder")
    table = build_blend_table(a.fps)
    errs = validate_blend_table(table)
    if errs:
        print("blend table invalid:", errs)
        return 1
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(table, separators=(",", ":")), encoding="utf-8")
    print(f"saved {a.out} ({a.out.stat().st_size} bytes) validation={table['validation']}")
    for st, s in table["states"].items():
        print(f"  {st:15s} {s['pack']:20s} {s['clip_id']:16s} frames={s['frames']} loop={s['loop']} mirror={s['mirrored']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
