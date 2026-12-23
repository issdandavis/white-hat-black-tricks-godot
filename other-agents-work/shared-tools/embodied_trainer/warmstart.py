"""Warm-start an embodied-body CPG policy from motion_packs + Dispersion mocap references (MIT, original).

Pipeline:
  1. jack_in(packs) -> Dispersion(goal) ranks every 20-DOF clip on the inclined goal manifold; sample_seeds(...) gives the
     top ridge seeds. The reference clip is the top-ranked clip, or one picked by id (e.g. "111_03" crawl, "02_01" walk).
  2. The clip's joint trajectory q_ref(t) is resampled to the control rate, mapped into the policy's action space
     (inverse of EmbodiedBody's target mapping) and pre-tanh space z = atanh(a).
  3. The gait frequency f is the strongest common Fourier peak in [fmin, fmax]; per DOF a least-squares fit of
     z(t) ~ c + s sin(2 pi f t) + k cos(2 pi f t) gives the CPG amplitude sqrt(s^2+k^2) and phase atan2(k, s).
  4. Those are written into theta's CPG block (amp, phase, offset, log-freq). Offsets blend the body's own start pose
     (stable) with the mocap mean; amplitudes are scaled (mocap amplitudes on a weak servo tend to topple the body).
The MLP stays as init_theta made it (last layer zero), so at gen 0 the policy plays the fitted mocap cycle open-loop.
"""
from __future__ import annotations

import math
import os
import sys
from dataclasses import dataclass, field

import numpy as np

SHARED = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SHARED not in sys.path:
    sys.path.insert(0, SHARED)


@dataclass
class CpgFit:
    freq_hz: float
    amp: np.ndarray
    phase: np.ndarray
    offset: np.ndarray          # pre-tanh mean
    r2: np.ndarray              # per-dof fit quality of the 1st harmonic
    clip_id: str = ""
    seeds: list = field(default_factory=list)


def q_to_action(q: np.ndarray, lo: np.ndarray, hi: np.ndarray, margin: float = 0.05) -> np.ndarray:
    """Inverse of the body's action -> joint-target mapping (same as train.py's pose_a)."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float)
    m = np.minimum(margin, 0.25 * (hi - lo))
    return np.clip(2 * (np.asarray(q, float) - lo - m) / (hi - lo - 2 * m) - 1, -1, 1)


def dominant_freq(z: np.ndarray, dt: float, fmin: float = 0.3, fmax: float = 2.5) -> float:
    """Strongest shared spectral peak of the detrended columns of z (T, D), searched on a fine grid in [fmin, fmax]."""
    z = np.asarray(z, float)
    t = np.arange(z.shape[0]) * dt
    zc = z - z.mean(0)
    # remove linear drift so slow posture changes do not dominate
    A = np.column_stack([np.ones_like(t), t])
    zc = zc - A @ np.linalg.lstsq(A, zc, rcond=None)[0]
    best, bf = -1.0, fmin
    for f in np.linspace(fmin, fmax, 221):
        w = 2 * math.pi * f
        p = (np.sin(w * t) @ zc) ** 2 + (np.cos(w * t) @ zc) ** 2
        s = float(p.sum())
        if s > best:
            best, bf = s, float(f)
    return bf


def fit_cpg(q_ref: np.ndarray, dt: float, lo, hi, margin: float = 0.05, freq: float | None = None,
            fmin: float = 0.3, fmax: float = 2.5) -> CpgFit:
    a = np.clip(q_to_action(q_ref, lo, hi, margin), -0.95, 0.95)
    z = np.arctanh(a)
    f = float(freq) if freq else dominant_freq(z, dt, fmin, fmax)
    t = np.arange(z.shape[0]) * dt
    w = 2 * math.pi * f
    B = np.column_stack([np.ones_like(t), np.sin(w * t), np.cos(w * t)])
    coef, *_ = np.linalg.lstsq(B, z, rcond=None)
    c, s, k = coef
    pred = B @ coef
    ss_res = ((z - pred) ** 2).sum(0)
    ss_tot = ((z - z.mean(0)) ** 2).sum(0) + 1e-12
    return CpgFit(f, np.sqrt(s * s + k * k), np.arctan2(k, s), c, 1 - ss_res / ss_tot)


def reference_from_dispersion(goal: str, packs="all", clip_id: str | None = None, k: int = 4,
                              control_dt: float = 0.02, max_seconds: float | None = None):
    """Returns (clip, q_ref (T,20), seeds) using the Dispersion manifold for goal."""
    from motion_packs.dispersion import Dispersion
    from motion_packs.pack_loader import jack_in
    from motion_packs.trainer_bridge import resample_clip_trajectory
    bank = jack_in(packs)
    disp = Dispersion(bank, goal=goal)
    seeds = disp.sample_seeds(goal=goal, k=k, mode="ridge")
    clip = bank.get_clip(clip_id) if clip_id else disp.embedded[0].clip
    q_ref, _ = resample_clip_trajectory(clip, control_dt=control_dt, max_seconds=max_seconds)
    return clip, q_ref, seeds


def apply_fit(policy, theta: np.ndarray, fit: CpgFit, pose_a: np.ndarray, amp_scale: float = 0.5,
              offset_blend: float = 0.0, dof_mask: np.ndarray | None = None) -> np.ndarray:
    """Write the fitted CPG into a copy of theta. offset = atanh((1-b)*pose_a + b*tanh(fit.offset))."""
    th = np.array(theta, float, copy=True)
    a = policy.act_dim
    d = fit.amp.size
    if d > a:
        raise ValueError("fit has %d dofs, policy has %d" % (d, a))
    mask = np.ones(d) if dof_mask is None else np.asarray(dof_mask, float)[:d]
    k = policy.n_mlp
    th[k:k + d] = amp_scale * fit.amp * mask
    th[k + a:k + a + d] = np.where(mask > 0, fit.phase, th[k + a:k + a + d])
    off = (1 - offset_blend) * np.asarray(pose_a, float)[:d] + offset_blend * np.tanh(fit.offset)
    th[k + 2 * a:k + 2 * a + d] = np.arctanh(np.clip(off, -0.95, 0.95))
    if a > d:
        th[k + d:k + a] = 0.0
        th[k + 2 * a + d:k + 3 * a] = 0.0
    th[k + 3 * a] = math.log(min(max(fit.freq_hz, 0.2), 3.0) / policy.base_freq)
    return th


def warm_start_theta(policy, theta0, info: dict, pose: str, goal: str, packs="all", clip_id: str | None = None,
                     amp_scale: float = 0.5, offset_blend: float = 0.0, freq: float | None = None,
                     margin: float = 0.05, control_dt: float = 0.02):
    lo, hi = np.array(info["lo"], float), np.array(info["hi"], float)
    pose_a = q_to_action(np.array(info["poses"][pose], float), lo, hi, margin)
    clip, q_ref, seeds = reference_from_dispersion(goal, packs, clip_id, control_dt=control_dt)
    fit = fit_cpg(q_ref, control_dt, lo, hi, margin, freq=freq)
    fit.clip_id, fit.seeds = clip.clip_id, [s["clip_id"] for s in seeds]
    return apply_fit(policy, theta0, fit, pose_a, amp_scale, offset_blend), fit
