"""Mocap state machine + transition blender over the 146-clip bank."""
import json
from pathlib import Path

import numpy as np
import pytest

from motion_packs import load_all_packs
from motion_packs.body_dofs import DOF_LOWER, DOF_NAMES, DOF_UPPER
from skatepark_ml import mocap_blender as mb

HERE = Path(__file__).resolve().parents[1]
TABLE = HERE / "artifacts" / "skatepark_mocap_blends.json"


@pytest.fixture(scope="module")
def bank():
    return load_all_packs()


@pytest.fixture(scope="module")
def segs(bank):
    return mb.build_segments(bank)


@pytest.fixture(scope="module")
def table():
    return json.loads(TABLE.read_text())


def test_bank_is_9_packs_146_clips(bank):
    assert len(bank.packs) == 9
    assert len(bank.all_clips) == 146


def test_every_state_has_a_verified_clip(bank, segs):
    assert sorted(segs) == sorted(mb.STATES)
    for st, sg in segs.items():
        clip = bank.get_clip(sg.clip_id)
        assert clip.pack_name == sg.pack
        assert sg.frames >= 2


def test_state_segments_finite_and_within_limits(segs):
    for sg in segs.values():
        assert np.all(np.isfinite(sg.q)) and np.all(np.isfinite(sg.dq))
        assert mb.limit_violation(sg.q) == 0.0


def test_mirror_is_involutive_and_swaps_sides():
    rng = np.random.default_rng(0)
    q = rng.uniform(-0.3, 0.3, size=(5, 20))
    assert np.allclose(mb.mirror_pose(mb.mirror_pose(q)), q)
    idx = {n: i for i, n in enumerate(DOF_NAMES)}
    m = mb.mirror_pose(q)
    assert np.allclose(m[:, idx["knee_l"]], q[:, idx["knee_r"]])
    assert np.allclose(m[:, idx["shoulder_l_roll"]], -q[:, idx["shoulder_r_roll"]])
    assert np.allclose(m[:, idx["waist_yaw"]], -q[:, idx["waist_yaw"]])


def test_carve_right_is_mirror_of_carve_left(segs):
    assert np.allclose(segs["carve_right"].q, mb.mirror_pose(segs["carve_left"].q))
    assert mb.limit_violation(segs["carve_right"].q) == 0.0


@pytest.mark.parametrize("mode", mb.BLEND_MODES)
def test_blend_modes_endpoints_limits_and_finite(segs, mode):
    for (a, b), (base, _) in mb.TRANSITIONS.items():
        p0, v0 = segs[a].exit()
        p1, v1 = segs[b].entry()
        dur = mb.transition_duration(segs, a, b, base, mode)
        frames, info = mb.blend_poses(p0, v0, p1, v1, dur, mode)
        assert np.all(np.isfinite(frames)), (a, b, mode)
        assert np.allclose(frames[0], p0) and np.allclose(frames[-1], p1)
        assert mb.limit_violation(frames) <= 1e-6, (a, b, mode)


def test_cosine_blend_is_monotone_in_weight():
    p0 = np.zeros(20)
    p1 = np.full(20, 0.2)
    f, _ = mb.blend_poses(p0, np.zeros(20), p1, np.zeros(20), 0.3, "cosine")
    assert np.all(np.diff(f[:, 0]) >= -1e-12)
    # ease: first step smaller than a linear step
    lin, _ = mb.blend_poses(p0, np.zeros(20), p1, np.zeros(20), 0.3, "crossfade")
    assert f[1, 0] < lin[1, 0]


def test_velocity_matched_follows_endpoint_velocity():
    n = 31
    dur = 1.0
    from motion_packs.body_dofs import DOF_LOWER, DOF_UPPER
    mid = 0.5 * (DOF_LOWER + DOF_UPPER)  # interior pose, away from the limits
    p0 = mid.copy(); p1 = mid.copy()
    v0 = np.full(20, 0.3); v1 = np.zeros(20)
    f, _ = mb.blend_poses(p0, v0, p1, v1, dur, "velocity_matched", fps=30)
    dt = dur / (len(f) - 1)
    start_vel = (f[1] - f[0]) / dt
    assert np.all(start_vel > 0.1)  # leaves p0 moving in the direction of v0
    cos, _ = mb.blend_poses(p0, v0, p1, v1, dur, "cosine", fps=30)
    assert np.allclose(cos, mid)  # cosine with equal endpoints stays put


def test_velocity_matched_respects_limits_near_boundary():
    p0 = DOF_UPPER.copy() - 0.01
    p1 = DOF_UPPER.copy() - 0.01
    v = np.full(20, 20.0)
    f, info = mb.blend_poses(p0, v, p1, -v, 0.4, "velocity_matched")
    assert mb.limit_violation(f) <= 1e-6
    assert np.all(f >= DOF_LOWER - 1e-9)


def test_unknown_blend_mode_raises():
    with pytest.raises(ValueError):
        mb.blend_poses(np.zeros(20), np.zeros(20), np.zeros(20), np.zeros(20), 0.3, "bogus")


def test_state_machine_legal_sequence_and_continuity(segs):
    sm = mb.SkateStateMachine(segs)
    seq = ["push", "cruise", "carve_left", "cruise", "carve_right", "cruise", "ollie_pop",
           "air_grab", "landing_absorb", "cruise", "bail_fall", "getup_recover", "idle"]
    prev_end = None
    for dst in seq:
        src = sm.state
        r = sm.transition(dst)
        f = r["frames"]
        assert np.allclose(f[0], segs[src].exit()[0])
        assert np.allclose(f[-1], segs[dst].entry()[0])
        assert np.all(np.isfinite(f)) and mb.limit_violation(f) <= 1e-6
        # blend boundary continuity: consecutive blend frames never jump more than 0.26 rad
        assert np.max(np.abs(np.diff(f, axis=0))) <= 0.26, (src, dst)
        prev_end = f[-1]
    assert sm.history[0] == "idle" and sm.state == "idle"


def test_state_machine_rejects_illegal_transition(segs):
    sm = mb.SkateStateMachine(segs)
    with pytest.raises(ValueError):
        sm.transition("landing_absorb")  # idle -> landing_absorb is not legal
    with pytest.raises(KeyError):
        sm.transition("fly")
    assert sm.state == "idle"


def test_every_state_is_reachable_and_has_exit():
    srcs = {a for a, _ in mb.TRANSITIONS}
    dsts = {b for _, b in mb.TRANSITIONS}
    for s in mb.STATES:
        assert s in srcs and s in dsts, s


def test_exported_table_valid(table):
    assert mb.validate_blend_table(table) == []
    assert table["bank"] == {"packs": 9, "clips": 146}
    assert table["validation"]["nan_count"] == 0
    assert table["validation"]["max_limit_violation_rad"] == 0.0
    assert table["validation"]["num_transitions"] == len(mb.TRANSITIONS)


def test_exported_table_matches_rebuild(table):
    fresh = mb.build_blend_table()
    assert json.dumps(fresh, sort_keys=True) == json.dumps(table, sort_keys=True)


def test_exported_transitions_boundaries_continuous_with_state_clips(table):
    st = table["states"]
    for t in table["transitions"]:
        q = np.asarray(t["q"])
        assert np.allclose(q[0], st[t["from"]]["exit_pose"], atol=2e-4)
        assert np.allclose(q[-1], st[t["to"]]["entry_pose"], atol=2e-4)
        assert t["max_frame_step_rad"] <= 0.26


def test_validator_detects_corruption(table):
    bad = json.loads(json.dumps(table))
    bad["transitions"][0]["q"][0][0] += 0.5
    assert mb.validate_blend_table(bad)
    bad2 = json.loads(json.dumps(table))
    bad2["states"]["idle"]["q"][0][14] = 9.0  # knee beyond limit
    assert mb.validate_blend_table(bad2)


def test_dispersion_seeds_recorded(table):
    ds = table["dispersion_seeds"]
    assert set(ds) == {"parkour_agility", "getup"}
    for goal, seeds in ds.items():
        assert len(seeds) == 5
        for s in seeds:
            assert {"clip_id", "pack_name", "goal_score"} <= set(s)


def test_source_pack_licenses_recorded(table):
    used = table["source_packs_used"]
    assert set(used) <= {"universal_game_anims", "parkour_agility", "recovery_getup"}
    for p, info in used.items():
        assert info["license"]


def test_bridge_gdscript_present_and_references_schema():
    gd = (HERE / "skatepark_blend_bridge.gd").read_text()
    assert "class_name SkateparkBlendBridge" in gd
    assert mb.SCHEMA in gd
    for fn in ["func load_table", "func request_state", "func advance", "func sample_transition", "func sample_state"]:
        assert fn in gd
    for dof in DOF_NAMES:
        assert f'"{dof}"' in gd
