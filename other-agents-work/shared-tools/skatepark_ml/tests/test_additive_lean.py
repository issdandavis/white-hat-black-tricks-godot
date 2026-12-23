"""Tests for the additive 23-bone Unreal-rig carve-lean + ML residual composer."""
from __future__ import annotations

import math

from skatepark_ml.mocap_blender import (
    BONE_AXIS_LIMIT_RAD,
    CARVE_ROLL_SHARES,
    UNREAL_RIG_BONES,
    compose_unreal_bone_rotations,
)


def test_carve_roll_shares_sum_to_one():
    assert abs(sum(CARVE_ROLL_SHARES.values()) - 1.0) < 1e-9


def test_zero_inputs_produce_zero_pose():
    out = compose_unreal_bone_rotations({}, {}, 0.0, 0.0, 0.0)
    assert set(out["bones"].keys()) == set(UNREAL_RIG_BONES)
    assert out["pelvis_drop_m"] == 0.0
    for rot in out["bones"].values():
        assert rot == (0.0, 0.0, 0.0)


def test_additive_carve_lean_preserved_over_base_pose():
    base = {"waist_roll": 0.05, "spine_roll": 0.04, "hip_l_pitch": -0.20, "knee_l": 0.35}
    no_lean = compose_unreal_bone_rotations(base, {}, carve_lean_deg=0.0)
    with_lean = compose_unreal_bone_rotations(base, {}, carve_lean_deg=22.0, counter_push=0.3)

    chain = ("pelvis", "spine_01", "spine_02", "spine_03")
    roll_before = sum(no_lean["bones"][b][2] for b in chain)
    roll_after = sum(with_lean["bones"][b][2] for b in chain)
    assert abs((roll_after - roll_before) - math.radians(22.0)) < 1e-6
    assert abs(with_lean["bones"]["thigh_l"][0] - (-0.20)) < 1e-6
    assert abs(with_lean["bones"]["calf_l"][0] - 0.35) < 1e-6
    assert with_lean["pelvis_drop_m"] > 0.14


def test_idempotent_no_frame_accumulation():
    base = {"waist_pitch": 0.1, "spine_pitch": 0.2, "knee_r": 0.4}
    ml = {"pelvis_roll_bend": 0.08, "spine_lean_bend": 0.12, "l_knee_extra": 0.15}
    first = compose_unreal_bone_rotations(base, ml, carve_lean_deg=-18.5, counter_push=0.5, ramp_crouch=0.4)
    for _ in range(50):
        again = compose_unreal_bone_rotations(base, ml, carve_lean_deg=-18.5, counter_push=0.5, ramp_crouch=0.4)
        assert again == first


def test_counter_push_tapers_twist_and_boosts_inside_arm():
    low_cp = compose_unreal_bone_rotations({}, {}, carve_lean_deg=20.0, counter_push=0.0)
    high_cp = compose_unreal_bone_rotations({}, {}, carve_lean_deg=20.0, counter_push=0.8)
    assert high_cp["bones"]["spine_03"][1] < low_cp["bones"]["spine_03"][1]
    assert abs(high_cp["bones"]["upperarm_r"][2]) > abs(low_cp["bones"]["upperarm_r"][2])


def test_extreme_inputs_stay_finite_and_clamped():
    extreme_base = {"waist_roll": 5.0, "knee_l": 4.0, "shoulder_l_roll": -6.0}
    extreme_ml = {"pelvis_y_bend": -2.0, "l_knee_extra": 3.0, "spine_lean_bend": 4.0}
    out = compose_unreal_bone_rotations(extreme_base, extreme_ml, carve_lean_deg=60.0, counter_push=2.0, ramp_crouch=2.0)
    assert -0.15 <= out["pelvis_drop_m"] <= 0.32
    for b, (rx, ry, rz) in out["bones"].items():
        for v in (rx, ry, rz):
            assert math.isfinite(v), f"non-finite on {b}"
            assert -BONE_AXIS_LIMIT_RAD <= v <= BONE_AXIS_LIMIT_RAD
