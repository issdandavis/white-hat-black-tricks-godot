"""Tests for Graphy 2's 5 mocap art packs merged into the bank (Dec 17, 2026): 9 packs / 146 clips."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pytest

from motion_packs.body_dofs import DOF_LOWER, DOF_NAMES, DOF_UPPER
from motion_packs.dispersion import FEATURE_KEYS, GOAL_PRESETS, Dispersion
from motion_packs.pack_loader import PACKAGE_DIR, PACKS_DIR, load_all_packs, load_pack, verify_pack
from motion_packs.trainer_bridge import resample_clip_trajectory

ORIGINAL_PACKS = {
    "locomotion": 6,
    "combat_ufc": 6,
    "tactical_fps": 6,
    "vr_interact": 6,
}
ART_PACKS = {
    "recovery_getup": 8,
    "parkour_agility": 8,
    "stealth_crouch": 9,
    "campus_social": 13,
    "universal_game_anims": 84,
}
RAW_ART_DIR = PACKAGE_DIR / "raw" / "art_packs"


def _clips(pack):
    return list(pack.clips)


def test_manifest_lists_all_nine_packs():
    manifest = json.loads((PACKS_DIR / "manifest.json").read_text(encoding="utf-8"))
    assert set(manifest["packs"]) == set(ORIGINAL_PACKS) | set(ART_PACKS)
    for name, n in {**ORIGINAL_PACKS, **ART_PACKS}.items():
        entry = manifest["packs"][name]
        assert entry["num_clips"] == n, name
        assert (PACKS_DIR / entry["file"]).exists(), name
        assert entry.get("license") and entry.get("attribution"), name


def test_load_all_packs_returns_nine_packs_146_clips():
    bank = load_all_packs()
    assert len(bank.packs) == 9
    assert len(bank.all_clips) == 146
    ids = [c.clip_id for c in bank.all_clips]
    assert len(set(ids)) == 146, "clip ids must be unique across the bank"
    for name, n in {**ORIGINAL_PACKS, **ART_PACKS}.items():
        assert bank.packs[name].num_clips == n, name


@pytest.mark.parametrize("pack_name", sorted(ART_PACKS))
def test_art_pack_verifies_clean(pack_name: str):
    pack = load_pack(pack_name)
    assert pack.num_clips == ART_PACKS[pack_name]
    assert pack.dof_names == DOF_NAMES
    assert verify_pack(pack) == []


def test_full_bank_finite_and_within_joint_limits():
    bank = load_all_packs()
    nan = 0
    lim = 0
    for c in bank.all_clips:
        assert c.q.ndim == 2 and c.q.shape[1] == 20, c.clip_id
        assert c.dq.shape == c.q.shape and c.root_pos.shape[0] == c.q.shape[0], c.clip_id
        nan += int(np.sum(~np.isfinite(c.q))) + int(np.sum(~np.isfinite(c.dq)))
        nan += int(np.sum(~np.isfinite(c.root_pos))) + int(np.sum(~np.isfinite(c.root_vel)))
        lim += int(np.sum((c.q < DOF_LOWER - 1e-6) | (c.q > DOF_UPPER + 1e-6)))
        feats = np.array([c.features.get(k, 0.0) for k in FEATURE_KEYS], dtype=np.float64)
        assert np.all(np.isfinite(feats)), c.clip_id
        q_ref, dq_ref = resample_clip_trajectory(c, control_dt=0.02)
        assert np.all(np.isfinite(q_ref)) and np.all(np.isfinite(dq_ref)), c.clip_id
    assert nan == 0
    assert lim == 0


def test_art_pack_raw_sources_present():
    for name in ART_PACKS:
        data = json.loads((PACKS_DIR / f"{name}.json").read_text(encoding="utf-8"))
        clips = data["clips"] if isinstance(data["clips"], list) else list(data["clips"].values())
        for c in clips:
            rel = c["source_file"].split("#")[0]
            assert rel.startswith("raw/"), (name, c["clip_id"], rel)
            # source_file is relative to Graphy 2's kit; we copied the kit's raw/ into raw/art_packs/
            assert (RAW_ART_DIR / rel[len("raw/"):]).exists(), (name, c["clip_id"], rel)


def test_art_pack_per_clip_licenses_are_permissive():
    allowed = ("CMU", "CC-BY-4.0", "CC0")
    for name in ART_PACKS:
        data = json.loads((PACKS_DIR / f"{name}.json").read_text(encoding="utf-8"))
        clips = data["clips"] if isinstance(data["clips"], list) else list(data["clips"].values())
        for c in clips:
            lic = c.get("license", data.get("license", ""))
            assert any(a in lic for a in allowed), (name, c["clip_id"], lic)
            assert "NC" not in lic.replace("CMU", ""), (name, c["clip_id"], lic)
            if c["clip_id"].startswith("100STYLE_"):
                assert "CC-BY-4.0" in lic and "100STYLE" in c.get("attribution", "")


def test_new_goal_presets_registered():
    assert GOAL_PRESETS["parkour_agility"] == {
        "max_horiz_speed": 1.4, "lower_energy": 1.2, "total_displacement": 0.8, "root_y_min": -0.5,
    }
    assert GOAL_PRESETS["stealth_crouch"] == {
        "knee_flex_mean": 1.4, "waist_bend_mean": 1.0, "mean_horiz_speed": 0.4,
        "root_y_mean": -0.6, "upper_energy": -0.4,
    }
    for preset in ("parkour_agility", "stealth_crouch"):
        assert set(GOAL_PRESETS[preset]) <= set(FEATURE_KEYS)


@pytest.mark.parametrize("goal", ["parkour_agility", "stealth_crouch"])
def test_dispersion_new_presets_on_full_bank(goal: str):
    bank = load_all_packs()
    d = Dispersion(bank, goal=goal)
    assert d.goal_name == goal
    assert d.goal_weights == GOAL_PRESETS[goal]
    assert np.isfinite(d.integral.integrate_surface())
    assert d.integral.integrate_surface() > 0
    seeds = d.sample_seeds(k=5, mode="ridge")
    assert len(seeds) == 5
    assert all("clip_id" in s for s in seeds)
    # Same goal weights as passing the preset dict directly. (Ridge order can differ slightly because a
    # named goal that matches a pack name gets the pack-tag bonus, while a dict goal is "custom".)
    d_dict = Dispersion(bank, goal=dict(GOAL_PRESETS[goal]))
    assert d_dict.goal_weights == d.goal_weights
    assert len(d.get_local_valleys()) >= 1 and len(d.get_nonlocal_valleys()) >= 1
    for mode in ("ridge", "local_valley", "nonlocal_valley", "mixed"):
        for sd in d.sample_seeds(k=4, mode=mode):
            assert np.all(np.isfinite(sd["q0"])) and sd["q0"].shape == (20,)


def test_stealth_preset_prefers_crouched_clips_over_walk():
    bank = load_all_packs()
    stealth = [s["clip_id"] for s in Dispersion(bank, goal="stealth_crouch").sample_seeds(k=10, mode="ridge")]
    walk = [s["clip_id"] for s in Dispersion(bank, goal="walk").sample_seeds(k=10, mode="ridge")]
    assert stealth != walk


@pytest.mark.parametrize("goal", ["walk", "stand", "crawl", "getup", "combat_ufc", "tactical_fps", "vr_interact"])
def test_existing_presets_still_work_on_full_bank(goal: str):
    d = Dispersion(load_all_packs(), goal=goal)
    assert np.isfinite(d.integral.integrate_surface())
    assert len(d.sample_seeds(k=3, mode="ridge")) == 3
    assert len(d.get_local_valleys()) >= 1 and len(d.get_nonlocal_valleys()) >= 1
    vp_p, vp_v = d.view_perspective("peak"), d.view_perspective("valley")
    assert vp_p["ranked_clip_ids"] == vp_v["ranked_clip_ids"]
    assert d.integral.integrate_surface() > d.integral.flat_area
