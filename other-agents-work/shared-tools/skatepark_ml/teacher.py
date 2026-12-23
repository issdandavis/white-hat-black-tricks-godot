"""Skatepark residual teacher for the 11 -> 32 -> 32 -> 10 MLPathBender policy.

MIT License (original work for White Hat, Black Tricks).

The teacher maps the 11-D MLPathBender input to the 10 residual outputs. It keeps
Graphy 2's sign conventions (so the existing controller applies the residuals the
same way) and balances tight line tracking with skatepark-specific behaviour:

* carve: deep inside lean grows with centripetal demand k * v^2 (pelvis roll,
  spine lean, deck carve roll), torso pre-rotates into the turn (spine yaw);
* counter-push taper: on banked walls / steep transitions the rider braces smoothly
  while holding ~12-22 deg visual carve lean;
* bumps / coping: asymmetric knee absorption + pelvis suspension follow the bump deltas
  and the pitch rate so the deck stays loaded without chatter;
* trick landing: descending pitch (drop / landing ramp) pre-loads a crouch; a touchdown
  compression signature (sharp upward deck pitch + symmetric bump slap) drives deep
  knee compression, pelvis drop and arm counter-balance, then releases cleanly.

IMPORTANT: the input vector has no airborne / trick-phase channel and the policy is
memoryless, so air phase is carried by the mocap state machine (see mocap_blender.py).
The landing response is driven only by signals the raycast terrain sampler produces.
"""
from __future__ import annotations

import numpy as np

from .policy import OUT_SCALE


def skatepark_teacher(X: np.ndarray) -> np.ndarray:
    X = np.atleast_2d(np.asarray(X, dtype=np.float64))
    lat, hdg, curv, pitch, roll = X[:, 0], X[:, 1], X[:, 2], X[:, 3], X[:, 4]
    bL, bR, spd, psin, pcos, skate = X[:, 5], X[:, 6], X[:, 7], X[:, 8], X[:, 9], X[:, 10]

    v2 = np.clip(spd * spd, 0.0, 42.0)
    centripetal = curv * v2 / 12.0            # lateral accel demand, normalised
    inside = np.sign(curv)

    # --- bumps / coping -----------------------------------------------------------
    bump_max = np.maximum(np.abs(bL), np.abs(bR))
    bump_sym = 0.5 * (bL + bR)                  # symmetric slap (tail pop / touchdown)
    coping = np.clip((np.abs(pitch) - 0.18) / 0.35, 0.0, 1.0)

    # --- bank / transition zones --------------------------------------------------
    bank = np.clip(np.abs(roll) / 0.70, 0.0, 1.0) * skate
    ramp = np.clip((np.abs(pitch) - 0.12) / 0.40, 0.0, 1.0) * skate
    zone = np.maximum(bank, ramp)
    cp = zone * np.clip(np.abs(curv) / 0.26 + 0.35 * bank + 0.25 * ramp, 0.0, 1.0)

    # --- landing signature --------------------------------------------------------
    descend = np.clip((-pitch - 0.04) / 0.30, 0.0, 1.0) * skate          # drop face / landing ramp
    touch = np.clip((pitch - 0.08) / 0.18, 0.0, 1.0) * np.clip(bump_sym / 0.035, 0.0, 1.0) * skate
    land = np.maximum(descend * 0.55, touch)

    # 1. pelvis vertical suspension
    pelvis_y = (-0.58 * bump_max + 0.30 * np.minimum(bL, bR)
                - 0.038 * skate * np.abs(curv) * np.clip(spd, 0, 7)
                - 0.045 * cp - 0.032 * coping - 0.12 * land)

    # 2. pelvis pitch: brace into slope, forward drive when skating, crouch on landing
    pelvis_pitch = -0.55 * pitch - 0.06 * skate * np.clip(spd / 5.0, 0, 1.2) + 0.02 * pcos + 0.22 * land

    # 3. pelvis roll: strong inside carve lean + tight error correction
    steer_bank = 0.55 * centripetal - 0.65 * lat - 0.45 * hdg
    pelvis_roll = steer_bank * (0.50 + 0.50 * skate) - 0.04 * roll
    pelvis_roll = pelvis_roll - inside * 0.06 * cp

    # 4. spine yaw: tight heading/lateral alignment with subtle turn pre-rotation
    spine_yaw = -0.95 * hdg - 0.85 * lat + 0.28 * curv * (1.0 + 0.4 * skate)
    spine_yaw = spine_yaw * (1.0 - 0.12 * cp)

    # 5. spine lean: deep visual carve banking (14-22 deg on walls) + gentle error trim
    spine_lean = 0.95 * centripetal - 0.38 * lat - 0.06 * roll + 0.08 * psin * (1.0 - skate)
    spine_lean = spine_lean - inside * 0.03 * cp

    # 6/7. knees: asymmetric bump absorption, crouch in carves, coping preload, landing compression
    base = 0.20 * skate * (0.4 + np.abs(curv) * 1.5)
    lk = 1.72 * np.maximum(bL, 0) - 0.45 * np.minimum(bL, 0) + 0.36 * np.maximum(pitch, 0) + base
    rk = 1.72 * np.maximum(bR, 0) - 0.45 * np.minimum(bR, 0) + 0.36 * np.maximum(pitch, 0) + base
    lk = lk + 0.22 * cp + 0.24 * np.maximum(-roll, 0) * bank + 0.22 * coping + 0.58 * land + 0.26 * descend
    rk = rk + 0.22 * cp + 0.24 * np.maximum(roll, 0) * bank + 0.22 * coping + 0.58 * land + 0.26 * descend
    l_knee = np.clip(lk, -0.15, 0.62)
    r_knee = np.clip(rk, -0.15, 0.62)

    # 8/9. arms: counter-balance, spread on landing for stability
    imbalance = roll + 0.6 * (bR - bL) + 0.35 * steer_bank
    spread = 0.25 * bump_max + 0.20 * skate * np.abs(centripetal) + 0.30 * land + 0.08 * coping
    l_arm = np.clip(0.55 * imbalance + spread, -0.65, 0.65)
    r_arm = np.clip(-0.55 * imbalance + spread, -0.65, 0.65)

    # 10. deck carve roll: tight lateral/heading tracking, balanced bank edge, settles flat on touchdown
    board_roll = skate * np.clip(0.24 * centripetal - 0.90 * lat - 0.58 * hdg + 0.14 * roll, -0.40, 0.40)
    board_roll = board_roll + skate * 0.08 * roll * bank
    board_roll = board_roll * (1.0 - 0.55 * touch)

    Y = np.stack([pelvis_y, pelvis_pitch, pelvis_roll, spine_yaw, spine_lean,
                  l_knee, r_knee, l_arm, r_arm, board_roll], axis=-1)
    return np.clip(Y, -OUT_SCALE * 0.96, OUT_SCALE * 0.96)
