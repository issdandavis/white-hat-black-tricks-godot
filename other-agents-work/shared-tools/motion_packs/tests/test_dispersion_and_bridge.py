"""Tests for Dispersion inclined manifold, valley detection, perspective duality, and trainer_bridge."""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pytest

from motion_packs import Dispersion, jack_in
from motion_packs.body_dofs import DOF_LOWER, DOF_UPPER, NUM_DOFS
from motion_packs.trainer_bridge import get_seeded_stage_config, trajectory_tracking_reward

# The >=2 local / >=2 non-local valley counts were calibrated on the original 4-pack (24-clip) bank.
# Since Graphy 2's 5 art packs were merged (9 packs / 146 clips) some goals show 1 valley of a kind,
# so these valley-count checks stay pinned to the original 4 packs; the full bank is covered in
# test_art_packs_merge.py.
ORIGINAL_PACKS = ["locomotion", "combat_ufc", "tactical_fps", "vr_interact"]


@pytest.mark.parametrize("goal", ["walk", "stand", "crawl", "getup", "combat_ufc", "tactical_fps", "vr_interact"])
def test_dispersion_manifold_invariants_across_goals(goal: str):
    bank = jack_in(ORIGINAL_PACKS)
    disp = Dispersion(bank, goal=goal)

    # Embedded skills are sorted descending by goal_score and advance monotonically in x toward the goal
    scores = [e.goal_score for e in disp.embedded]
    xs = [e.x for e in disp.embedded]
    assert scores == sorted(scores, reverse=True)
    assert xs == sorted(xs, reverse=True)

    # Both local and non-local hidden-state valleys are detected
    loc_v = disp.get_local_valleys()
    non_v = disp.get_nonlocal_valleys()
    assert len(loc_v) >= 2, f"Expected >=2 local valleys for {goal}"
    assert len(non_v) >= 2, f"Expected >=2 non-local valleys for {goal}"
    assert all(v.locality == "local" for v in loc_v)
    assert all(v.locality == "nonlocal" for v in non_v)

    # Perspective-tilt duality: goal is highest peak in 'peak' mode and lowest incline in 'valley' mode
    vp_p = disp.view_perspective("peak")
    vp_v = disp.view_perspective("valley")
    assert vp_p["goal_is_extreme"] == "highest_peak"
    assert vp_v["goal_is_extreme"] == "lowest_incline"
    assert vp_p["goal_cell"] == vp_v["goal_cell"]
    assert vp_p["ranked_clip_ids"] == vp_v["ranked_clip_ids"]
    assert pytest.approx(vp_p["Z"][vp_p["goal_cell"]], abs=1e-12) == float(np.max(vp_p["Z"]))
    assert pytest.approx(vp_v["Z"][vp_v["goal_cell"]], abs=1e-12) == float(np.min(vp_v["Z"]))

    # Warped surface integral strictly exceeds flat rectangle area
    assert disp.integral.integrate_surface() > disp.integral.flat_area


def test_sample_seeds_modes():
    bank = jack_in(ORIGINAL_PACKS)
    disp = Dispersion(bank, goal="combat_ufc")
    for mode in ("ridge", "local_valley", "nonlocal_valley", "mixed"):
        seeds = disp.sample_seeds(goal="combat_ufc", k=4, mode=mode)
        assert len(seeds) >= 2
        for s in seeds:
            q0 = s["q0"]
            assert q0.shape == (NUM_DOFS,)
            assert np.all(q0 >= DOF_LOWER - 1e-5) and np.all(q0 <= DOF_UPPER + 1e-5)
            assert len(s["pose_dict"]) == NUM_DOFS


def test_trainer_bridge_and_reward():
    bundle = get_seeded_stage_config("walk", packs=ORIGINAL_PACKS, k=4, mode="mixed", control_dt=0.02)
    assert bundle.stage_name == "walk"
    assert bundle.goal_name == "walk"
    assert len(bundle.seeds) == 4
    assert bundle.reference_q.ndim == 2 and bundle.reference_q.shape[1] == NUM_DOFS
    assert bundle.reference_dq.shape == bundle.reference_q.shape
    assert bundle.surface_integral_area > 1.0
    assert bundle.local_valley_count >= 2 and bundle.nonlocal_valley_count >= 2

    # Perfect tracking gives reward == weight; perturbed tracking gives strictly smaller reward
    q_ref = bundle.reference_q[0]
    r_exact = trajectory_tracking_reward(q_ref, q_ref, weight=2.0)
    r_off = trajectory_tracking_reward(q_ref + 0.5, q_ref, weight=2.0)
    assert pytest.approx(float(r_exact), abs=1e-12) == 2.0
    assert 0.0 < float(r_off) < 2.0


def test_plot_manifold_saves_png(tmp_path: Path):
    bank = jack_in(ORIGINAL_PACKS)
    disp = Dispersion(bank, goal="walk")
    out = disp.plot_manifold(tmp_path / "manifold.png")
    assert out.exists() and out.stat().st_size > 10_000
