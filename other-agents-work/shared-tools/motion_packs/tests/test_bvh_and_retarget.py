"""Tests for BVH parsing and 20-DOF Jolt retargeting."""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pytest

from motion_packs.body_dofs import DOF_LOWER, DOF_NAMES, DOF_UPPER, NUM_DOFS, clamp_q, pose_dict_to_array, array_to_pose_dict
from motion_packs.bvh_parser import parse_bvh, euler_channels_to_matrices, matrix_to_euler_xzy
from motion_packs.retarget import retarget_bvh_to_20dof
from motion_packs.pack_loader import RAW_CMU_DIR


def test_body_dofs_spec_matches_jolt_20dof():
    assert NUM_DOFS == 20
    assert len(DOF_NAMES) == 20
    assert "spine_pitch" in DOF_NAMES and "spine_roll" in DOF_NAMES
    q = clamp_q(np.full(20, 99.0))
    assert np.allclose(q, DOF_UPPER)
    q2 = clamp_q(np.full(20, -99.0))
    assert np.allclose(q2, DOF_LOWER)
    d = array_to_pose_dict(pose_dict_to_array({"knee_l": 0.5, "elbow_r": -0.8}))
    assert pytest.approx(d["knee_l"], abs=1e-4) == 0.5
    assert pytest.approx(d["elbow_r"], abs=1e-4) == -0.8


def test_euler_xzy_roundtrip():
    rng = np.random.default_rng(42)
    rx = rng.uniform(-1.0, 1.0, size=50)
    rz = rng.uniform(-0.8, 0.8, size=50)
    ry = rng.uniform(-1.0, 1.0, size=50)
    vals_deg = np.rad2deg(np.column_stack([rx, rz, ry]))
    mats = euler_channels_to_matrices(["Xrotation", "Zrotation", "Yrotation"], vals_deg)
    rx2, rz2, ry2 = matrix_to_euler_xzy(mats)
    assert np.allclose(rx, rx2, atol=1e-6)
    assert np.allclose(rz, rz2, atol=1e-6)
    assert np.allclose(ry, ry2, atol=1e-6)


@pytest.mark.parametrize("clip_id", ["02_01", "02_05", "79_96", "13_07", "111_03", "111_06"])
def test_real_cmu_bvh_parse_and_retarget(clip_id: str):
    path = RAW_CMU_DIR / f"{clip_id}.bvh"
    assert path.exists(), f"Missing raw CMU BVH: {path}"
    bvh = parse_bvh(path)
    assert bvh.num_frames > 10
    assert bvh.fps > 20.0
    assert "Hips" in bvh.joint_index

    rc = retarget_bvh_to_20dof(bvh, clip_id=clip_id, description="test", target_fps=30.0)
    assert rc.q.ndim == 2 and rc.q.shape[1] == 20
    assert rc.dq.shape == rc.q.shape
    assert np.all(np.isfinite(rc.q)) and np.all(np.isfinite(rc.dq))
    assert np.all(rc.q >= DOF_LOWER - 1e-6)
    assert np.all(rc.q <= DOF_UPPER + 1e-6)
    assert set(rc.seed_states.keys()) == {"initial", "peak_action", "mid_cycle"}
    assert all(len(v) == 20 for v in rc.seed_states.values())
    # Human root height should be plausible (0.05m to 1.6m)
    assert 0.05 <= rc.features["root_y_mean"] <= 1.6


def test_walk_02_01_contralateral_arm_leg_phase():
    """Walk clip 02_01 must swing opposite-side arm and leg in phase (contralateral)."""
    from motion_packs.body_dofs import DOF_INDEX
    bvh = parse_bvh(RAW_CMU_DIR / "02_01.bvh")
    rc = retarget_bvh_to_20dof(bvh, clip_id="02_01", description="walk", target_fps=30.0)
    hl = rc.q[:, DOF_INDEX["hip_l_pitch"]]
    hr = rc.q[:, DOF_INDEX["hip_r_pitch"]]
    sl = rc.q[:, DOF_INDEX["shoulder_l_pitch"]]
    sr = rc.q[:, DOF_INDEX["shoulder_r_pitch"]]
    # Alternating legs and arms
    assert float(np.corrcoef(hl, hr)[0, 1]) < -0.5
    assert float(np.corrcoef(sl, sr)[0, 1]) < -0.5
    # Contralateral: left leg with right arm, right leg with left arm
    assert float(np.corrcoef(hl, sr)[0, 1]) > 0.5
    assert float(np.corrcoef(hr, sl)[0, 1]) > 0.5
    # Ipsilateral: same-side arm and leg out of phase
    assert float(np.corrcoef(hl, sl)[0, 1]) < -0.5
    assert float(np.corrcoef(hr, sr)[0, 1]) < -0.5
