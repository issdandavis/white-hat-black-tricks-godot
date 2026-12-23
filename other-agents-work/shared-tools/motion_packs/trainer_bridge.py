"""Bridge connecting motion_packs + Dispersion to /workspace/shared-tools/embodied_trainer/ (MIT, original)."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any
import numpy as np

from .body_dofs import DOF_NAMES, NUM_DOFS, clamp_q
from .dispersion import Dispersion
from .pack_loader import ClipRecord, SkillBank, jack_in


@dataclass
class SeededStageBundle:
    stage_name: str
    goal_name: str
    pack_names: list[str]
    seeds: list[dict[str, Any]]
    reference_q: np.ndarray        # (T_ref, 20) resampled to control_dt
    reference_dq: np.ndarray       # (T_ref, 20)
    control_dt: float
    surface_integral_area: float
    local_valley_count: int
    nonlocal_valley_count: int


def resample_clip_trajectory(clip: ClipRecord, control_dt: float = 0.02, max_seconds: float | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Resample a retargeted 20-DOF clip trajectory to the trainer's control_dt (default 50 Hz)."""
    dur = clip.duration_s if max_seconds is None else min(clip.duration_s, float(max_seconds))
    n_src = clip.q.shape[0]
    t_src = np.linspace(0.0, clip.duration_s, n_src)
    n_out = max(2, int(round(dur / control_dt)) + 1)
    t_out = np.linspace(0.0, dur, n_out)
    q_res = np.column_stack([np.interp(t_out, t_src, clip.q[:, j]) for j in range(NUM_DOFS)])
    q_res = clamp_q(q_res)
    dq_res = np.gradient(q_res, control_dt, axis=0)
    return q_res, dq_res


def get_seeded_stage_config(
    stage_name: str,
    packs: list[str] | str = "all",
    k: int = 4,
    mode: str = "mixed",
    control_dt: float = 0.02,
    bank: SkillBank | None = None,
) -> SeededStageBundle:
    """Pull top Dispersion-ranked 20-DOF initial seed poses & reference trajectory for an embodied_trainer stage."""
    skill_bank = bank if bank is not None else jack_in(packs)
    goal_map = {
        "roll": "crawl",
        "crawl": "crawl",
        "stand": "stand",
        "getup": "getup",
        "walk": "walk",
        "combat": "combat_ufc",
        "combat_ufc": "combat_ufc",
        "tactical": "tactical_fps",
        "tactical_fps": "tactical_fps",
        "vr": "vr_interact",
        "vr_interact": "vr_interact",
    }
    goal_name = goal_map.get(stage_name, "walk")
    disp = Dispersion(skill_bank, goal=goal_name)
    seeds = disp.sample_seeds(goal=goal_name, k=k, mode=mode)
    top_clip = disp.embedded[0].clip
    q_ref, dq_ref = resample_clip_trajectory(top_clip, control_dt=control_dt)

    return SeededStageBundle(
        stage_name=stage_name,
        goal_name=goal_name,
        pack_names=skill_bank.pack_names,
        seeds=seeds,
        reference_q=q_ref,
        reference_dq=dq_ref,
        control_dt=control_dt,
        surface_integral_area=disp.integral.integrate_surface(),
        local_valley_count=len(disp.get_local_valleys()),
        nonlocal_valley_count=len(disp.get_nonlocal_valleys()),
    )


def trajectory_tracking_reward(q_actual: np.ndarray, q_ref: np.ndarray, weight: float = 1.0, sigma: float = 0.65) -> np.ndarray:
    """Pure-numpy imitation reward in (0, weight] comparing batch joint angles (..., 20) against reference q_ref."""
    diff = np.asarray(q_actual, dtype=np.float64) - np.asarray(q_ref, dtype=np.float64)
    mse = np.mean(diff ** 2, axis=-1)
    return weight * np.exp(-mse / (2.0 * sigma * sigma))
