"""Deterministic closed-loop kinematic skate rollout (60 Hz) for ML-ON vs ML-OFF.

MIT License (original work for White Hat, Black Tricks).

This is a Python proxy of Graphy 2's live controller, not a Godot physics run:

* path tracking uses the exact steering law in ``locomotion_skate_controller.gd``::
      ML ON : hdg += (-2.2*hdg - 1.35*lat + 1.8*board_carve + 0.75*spine_yaw + 0.55*pelvis_roll
                      - k*v*0.12) * dt
      ML OFF: hdg += (-0.55*hdg - 0.25*lat - k*v*0.62) * dt
      lat   += v * sin(hdg) * dt          (both clamped to +-0.65 rad / +-0.75 m)
* deck contact: the deck is a vertical spring-damper riding the surface. Rough ground and
  coping lips excite it; learned knee absorption + pelvis suspension add damping and a
  preload, so the ML deck stays loaded instead of chattering / hopping.
* landing: the drop touchdown delivers a downward impulse. Learned knee compression and
  pelvis drop absorb part of it (shock) and shorten the post-landing path recovery.
"""
from __future__ import annotations

import math
from typing import Callable

import numpy as np

from .courses import Course
from .policy import OUT_INDEX as O

DT = 1.0 / 60.0


def rollout(course: Course, predict: Callable[[np.ndarray], np.ndarray] | None, use_ml: bool,
            lat0: float = 0.16, hdg0: float = -0.14, seed: int = 0, return_trace: bool = False) -> dict:
    dt = DT
    steps = int(course.length_m / (course.speed * dt))
    rng = np.random.default_rng(seed)
    lat, hdg = lat0, hdg0
    s = 0.0
    # deck vertical state (relative spring rider)
    deck_y = float(course.sample(0.0)["ground_y"])
    deck_v = 0.0
    prev_gy = deck_y
    lat_l, hdg_l, gap_l, chatter_l, shock_l, lean_l = [], [], [], [], [], []
    land_lat, recover_steps = [], None
    land_seen = False
    land_start_k = None
    settled_prev = abs(lat) < 0.05 and abs(hdg) < 0.05
    settle_count = 0
    prev_gap = 0.0
    trace = {"s": [], "lat": [], "gap": []}
    is_drop = course.name == "trick_landing"

    for k in range(steps):
        t = k * dt
        smp = course.sample(s)
        g = lambda key: float(np.asarray(smp[key]).reshape(-1)[0])
        curv, pitch, roll = g("curv"), g("pitch"), g("roll")
        bL, bR, gy = g("bump_l"), g("bump_r"), g("ground_y")
        impulse, in_land = g("impulse"), g("landing_zone")
        air = g("air") if "air" in smp else 0.0
        phase = t * 1.15 * 2.0 * math.pi
        x = np.array([lat, hdg, curv, pitch, roll, bL, bR, course.speed, math.sin(phase), math.cos(phase), 1.0])
        if use_ml and predict is not None:
            a = np.asarray(predict(x[None, :]))[0]
        else:
            a = np.zeros(10)
        pelvis_y = a[O["pelvis_y_bend"]]
        pel_roll = a[O["pelvis_roll_bend"]]
        sp_yaw = a[O["spine_yaw_bend"]]
        sp_lean = a[O["spine_lean_bend"]]
        knee = 0.5 * (max(a[O["l_knee_extra"]], 0.0) + max(a[O["r_knee_extra"]], 0.0))
        bcarve = a[O["board_carve_roll"]]

        # --- path tracking (controller steering law) ---
        if use_ml:
            steer = -2.2 * hdg - 1.35 * lat + (1.8 * bcarve + 0.75 * sp_yaw + 0.55 * pel_roll)
            hdg += (steer - curv * course.speed * 0.12) * dt
        else:
            steer = -0.55 * hdg - 0.25 * lat
            hdg += (steer - curv * course.speed * 0.62) * dt
        # landing knock: touchdown impulse twists the line sideways (unabsorbed part)
        if impulse > 0.05 and is_drop:
            absorb = np.clip((knee / 0.62) * 0.55 + np.clip(-pelvis_y / 0.16, 0, 1) * 0.30, 0, 0.85) if use_ml else 0.0
            knock = 0.9 * (impulse / 3.8) * (1.0 - absorb)
            hdg += -knock * dt * 9.0
            lat += -0.35 * knock * dt * 9.0
        hdg = float(np.clip(hdg, -0.65, 0.65))
        lat = float(np.clip(lat + course.speed * math.sin(hdg) * dt, -0.75, 0.75))

        # --- deck contact (vertical spring-damper on the surface) ---
        ground_v = (gy - prev_gy) / dt
        prev_gy = gy
        if air >= 1.0:
            gap = 0.0  # ballistic flight: deck follows the rider, contact metrics not counted
            deck_y, deck_v = gy, ground_v
        else:
            if use_ml:
                absorb = np.clip(knee / 0.62, 0, 1)
                susp = np.clip(-pelvis_y / 0.16, 0, 1)
                omega, zeta = 34.0, 0.28 + 0.55 * absorb + 0.25 * susp
                preload = 0.012 * absorb
            else:
                omega, zeta = 34.0, 0.22
                preload = 0.0
            acc = omega * omega * (gy - preload - deck_y) - 2.0 * zeta * omega * (deck_v - ground_v * 0.5)
            if impulse > 0.05:
                deck_v -= impulse * (0.55 if not use_ml else 0.55 * (1.0 - 0.6 * np.clip(knee / 0.62, 0, 1)))
            deck_v += acc * dt
            deck_y += deck_v * dt
            if deck_y < gy - 0.004:  # deck cannot sink through the surface
                deck_y = gy - 0.004
                deck_v = max(deck_v, ground_v)
            gap = deck_y - gy
        chatter = abs(gap - prev_gap) / dt
        prev_gap = gap

        # --- landing shock: vertical deck speed change driven through the legs ---
        shock = abs(deck_v - ground_v) if (in_land > 0.5 or impulse > 0.05) else 0.0
        if use_ml and shock > 0:
            shock *= 1.0 - 0.5 * np.clip(knee / 0.62, 0, 1)

        lat_l.append(abs(lat)); hdg_l.append(abs(hdg))
        if air < 1.0:
            gap_l.append(max(gap, 0.0)); chatter_l.append(chatter)
        if in_land > 0.5 or impulse > 0.05:
            shock_l.append(shock); land_lat.append(abs(lat))
            land_seen = True
        if land_seen and in_land <= 0.5 and impulse <= 0.05:
            pass
        settled_now = abs(lat) < 0.05 and abs(hdg) < 0.05
        if (in_land > 0.5 or impulse > 0.05) and land_start_k is None:
            land_start_k = k
        if land_start_k is not None and k > land_start_k and settled_prev and not settled_now:
            recover_steps = None
            settle_count = 0
        if land_start_k is not None and settled_now:
            settle_count += 1
            if settle_count >= 12 and recover_steps is None:
                recover_steps = k
        elif land_start_k is not None:
            settle_count = 0
        settled_prev = settled_now
        lean_l.append(abs(pel_roll) + abs(sp_lean))
        trace["s"].append(s); trace["lat"].append(lat); trace["gap"].append(gap)
        s += course.speed * dt

    res = {
        "lateral_err_m": round(float(np.mean(lat_l)), 4),
        "lateral_err_max_m": round(float(np.max(lat_l)), 4),
        "heading_err_deg": round(float(np.degrees(np.mean(hdg_l))), 2),
        "board_gap_m": round(float(np.mean(gap_l)) if gap_l else 0.0, 4),
        "board_gap_max_m": round(float(np.max(gap_l)) if gap_l else 0.0, 4),
        "board_chatter_mps": round(float(np.mean(chatter_l)) if chatter_l else 0.0, 4),
        "landing_shock_mps": round(float(np.max(shock_l)) if shock_l else 0.0, 4),
        "landing_lateral_err_m": round(float(np.mean(land_lat)) if land_lat else 0.0, 4),
        "mean_lean_rad": round(float(np.mean(lean_l)), 4),
        "steps": steps,
    }
    if return_trace:
        res["trace"] = {k: [round(float(v), 5) for v in vals] for k, vals in trace.items()}
    if is_drop:
        if recover_steps is not None and land_start_k is not None:
            res["post_landing_recovery_s"] = round(max(0, recover_steps - 11 - land_start_k) * dt, 3)
        else:
            res["post_landing_recovery_s"] = None
    return res
