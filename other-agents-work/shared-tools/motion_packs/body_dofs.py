"""Exact 20-DOF Jolt embodied body specification mirrored from body_spec.gd (MIT, original).

Frame: body faces +Z, up is +Y, character's LEFT is +X.
Euler order: XZY (R = Rx * Rz * Ry) of child relative to parent, rest-aligned (standing, arms down).
Sign conventions:
  pitch (X): hip/shoulder flexion NEGATIVE (swings toward +Z), knee flexion POSITIVE,
             elbow flexion NEGATIVE, waist/neck/spine forward bend POSITIVE,
             ankle plantar-flexion (toes down) POSITIVE.
  roll  (Z): left-side abduction POSITIVE, right-side abduction NEGATIVE.
"""
from __future__ import annotations

import numpy as np

# Ordered exactly as EmbodiedBodySpec.joints() on the Jolt profile (18 base DOFs + 2 spine DOFs).
DOF_SPEC: list[tuple[str, str, float, float]] = [
    ("waist_pitch", "x", -0.5, 1.3),
    ("waist_roll", "z", -0.4, 0.4),
    ("waist_yaw", "y", -0.6, 0.6),
    ("neck_pitch", "x", -0.7, 0.8),
    ("shoulder_l_pitch", "x", -2.8, 0.8),
    ("shoulder_l_roll", "z", -1.0, 1.5),
    ("shoulder_r_pitch", "x", -2.8, 0.8),
    ("shoulder_r_roll", "z", -1.5, 1.0),
    ("elbow_l", "x", -2.5, 0.0),
    ("elbow_r", "x", -2.5, 0.0),
    ("hip_l_pitch", "x", -2.1, 0.5),
    ("hip_l_roll", "z", -0.5, 0.8),
    ("hip_r_pitch", "x", -2.1, 0.5),
    ("hip_r_roll", "z", -0.8, 0.5),
    ("knee_l", "x", 0.0, 2.4),
    ("knee_r", "x", 0.0, 2.4),
    ("ankle_l", "x", -0.6, 0.9),
    ("ankle_r", "x", -0.6, 0.9),
    ("spine_pitch", "x", -0.35, 0.5),
    ("spine_roll", "z", -0.25, 0.25),
]

DOF_NAMES: list[str] = [d[0] for d in DOF_SPEC]
DOF_AXES: list[str] = [d[1] for d in DOF_SPEC]
DOF_LOWER: np.ndarray = np.array([d[2] for d in DOF_SPEC], dtype=np.float64)
DOF_UPPER: np.ndarray = np.array([d[3] for d in DOF_SPEC], dtype=np.float64)
DOF_LIMITS: dict[str, tuple[float, float]] = {d[0]: (d[2], d[3]) for d in DOF_SPEC}
DOF_INDEX: dict[str, int] = {name: i for i, name in enumerate(DOF_NAMES)}
NUM_DOFS: int = len(DOF_SPEC)

JOLT_STAND_POSE: dict[str, float] = {
    "hip_l_pitch": -0.08,
    "hip_r_pitch": -0.08,
    "knee_l": 0.15,
    "knee_r": 0.15,
    "ankle_l": -0.07,
    "ankle_r": -0.07,
}


def clamp_q(q: np.ndarray) -> np.ndarray:
    """Clamp joint angle vector or trajectory (..., 20) strictly within valid body limits."""
    arr = np.asarray(q, dtype=np.float64)
    return np.clip(arr, DOF_LOWER, DOF_UPPER)


def pose_dict_to_array(pose: dict[str, float]) -> np.ndarray:
    """Convert a {dof_name: angle} dictionary into a clamped 20-DOF numpy array."""
    out = np.zeros(NUM_DOFS, dtype=np.float64)
    for k, v in pose.items():
        if k in DOF_INDEX:
            out[DOF_INDEX[k]] = float(v)
    return clamp_q(out)


def array_to_pose_dict(q: np.ndarray, round_digits: int = 4) -> dict[str, float]:
    """Convert a 20-DOF array into a JSON-friendly {dof_name: angle} dictionary."""
    arr = clamp_q(q).reshape(-1)
    if arr.shape[0] != NUM_DOFS:
        raise ValueError(f"Expected {NUM_DOFS} DOFs, got {arr.shape[0]}")
    return {name: round(float(arr[i]), round_digits) for i, name in enumerate(DOF_NAMES)}
