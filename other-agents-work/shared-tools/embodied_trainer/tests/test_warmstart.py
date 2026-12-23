"""Warm-start from motion_packs + Dispersion (pure numpy, no Godot)."""
import math
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)

import warmstart as W  # noqa: E402
from policy import CpgMlpPolicy  # noqa: E402


def _synthetic(f=0.9, dt=0.02, T=300, d=4):
    lo, hi = -np.ones(d) * 2, np.ones(d) * 2
    t = np.arange(T) * dt
    amp = np.array([0.3, 0.5, 0.2, 0.4])
    ph = np.array([0.0, math.pi, 1.0, -2.0])
    off = np.array([0.1, -0.2, 0.0, 0.3])
    z = off + amp * np.sin(2 * math.pi * f * t[:, None] + ph)
    a = np.tanh(z)
    m = 0.05
    q = lo + m + (a + 1) / 2 * (hi - lo - 2 * m)
    return q, lo, hi, amp, ph, off


def test_q_to_action_roundtrip_and_clip():
    q, lo, hi, *_ = _synthetic()
    a = W.q_to_action(q, lo, hi)
    assert a.shape == q.shape and np.all(np.abs(a) <= 1)
    assert np.all(W.q_to_action(hi + 5, lo, hi) == 1)


def test_fit_recovers_frequency_amp_phase():
    q, lo, hi, amp, ph, off = _synthetic()
    fit = W.fit_cpg(q, 0.02, lo, hi)
    assert abs(fit.freq_hz - 0.9) < 0.03
    np.testing.assert_allclose(fit.amp, amp, atol=0.03)
    dphi = (fit.phase - ph + math.pi) % (2 * math.pi) - math.pi
    assert np.all(np.abs(dphi) < 0.1)
    np.testing.assert_allclose(fit.offset, off, atol=0.03)
    assert np.all(fit.r2 > 0.98)


def test_apply_fit_writes_cpg_block_only():
    d = 4
    pol = CpgMlpPolicy(6, d, (8,))
    rng = np.random.default_rng(0)
    pose_a = np.array([0.1, -0.1, 0.0, 0.2])
    th0 = pol.init_theta(rng, pose_a, amp=0.2)
    q, lo, hi, *_ = _synthetic(d=d)
    fit = W.fit_cpg(q, 0.02, lo, hi)
    th = W.apply_fit(pol, th0, fit, pose_a, amp_scale=0.5, offset_blend=0.0)
    np.testing.assert_array_equal(th[:pol.n_mlp], th0[:pol.n_mlp])
    _, amp, phase, offset, freq = pol.unpack(th)
    np.testing.assert_allclose(amp[0], 0.5 * fit.amp)
    np.testing.assert_allclose(np.tanh(offset[0]), pose_a, atol=1e-9)
    assert abs(freq[0] - fit.freq_hz) < 1e-9
    # gen-0 action at t: tanh(offset + amp sin(...)) because the last MLP layer is zero
    a = pol.act(th, np.zeros((1, 6)), 0.3, np.zeros(6), np.ones(6))
    exp = np.tanh(offset[0] + amp[0] * np.sin(2 * math.pi * freq[0] * 0.3 + phase[0]))
    np.testing.assert_allclose(a[0], exp, atol=1e-9)


def test_apply_fit_rejects_wrong_dofs():
    pol = CpgMlpPolicy(6, 3, (8,))
    q, lo, hi, *_ = _synthetic(d=4)
    fit = W.fit_cpg(q, 0.02, lo, hi)
    with pytest.raises(ValueError):
        W.apply_fit(pol, pol.init_theta(np.random.default_rng(0)), fit, np.zeros(3))


def test_real_walk_clip_from_dispersion():
    pytest.importorskip("motion_packs")
    from motion_packs.body_dofs import DOF_LOWER, DOF_UPPER, DOF_INDEX
    clip, q, seeds = W.reference_from_dispersion("walk", "locomotion", "02_01")
    assert clip.clip_id == "02_01" and q.shape[1] == 20 and len(seeds) >= 1
    fit = W.fit_cpg(q, 0.02, DOF_LOWER, DOF_UPPER)
    assert 0.6 < fit.freq_hz < 1.3                      # human stride ~1 Hz
    dphi = (fit.phase[DOF_INDEX["hip_l_pitch"]] - fit.phase[DOF_INDEX["hip_r_pitch"]]) % (2 * math.pi)
    assert abs(dphi - math.pi) < 0.6                     # legs swing in anti-phase


def test_walk_fall_penalty_penalizes_dive():
    from curriculum import STAGES, Tracker
    names = ["com_x", "com_y", "com_z", "com_vx", "com_vy", "com_vz", "head_y", "pelvis_y", "chest_up", "spine_up",
             "energy_step", "energy_total", "fallen", "trunk_contact", "n_support", "max_limit_violation"]
    ex0 = np.zeros((2, len(names)))
    ex0[:, names.index("head_y")] = 1.65
    ex0[:, names.index("spine_up")] = 1.0
    tr = Tracker(STAGES["walk"], names, ex0, n_steps=10)
    # Body 0 stays upright all 10 steps (+0.5 m); Body 1 dives +1.5 m then falls at step 3
    for k in range(10):
        ex = ex0.copy()
        ex[0, names.index("com_z")] = 0.05 * (k + 1)
        ex[1, names.index("com_z")] = 0.5 * min(k + 1, 3)
        if k >= 2:
            ex[1, names.index("head_y")] = 0.5
        tr.step(ex)
    R, st = tr.returns(10.0)
    assert not st["fell"][0] and st["fell"][1]
    assert R[0] > R[1], f"upright walk ({R[0]:.2f}) should beat diving fall ({R[1]:.2f})"


def test_apply_fit_active_tendons_24dof():
    from policy import CpgMlpPolicy
    from warmstart import CpgFit, apply_fit
    pol = CpgMlpPolicy(64, 24, (32,))
    rng = np.random.default_rng(0)
    th0 = pol.init_theta(rng, np.zeros(24), amp=0.0)
    fit = CpgFit(freq_hz=0.9, amp=np.full(20, 0.2), phase=np.zeros(20), offset=np.zeros(20), r2=np.ones(20))
    th1 = apply_fit(pol, th0, fit, np.zeros(20), amp_scale=0.5)
    k = pol.n_mlp
    assert np.allclose(th1[k:k + 20], 0.1)
    assert np.allclose(th1[k + 20:k + 24], 0.0)
    assert np.allclose(th1[k + 2 * 24 + 20:k + 3 * 24], 0.0)
