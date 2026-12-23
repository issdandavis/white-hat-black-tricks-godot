"""Closed-loop A/B: ML-ON must beat ML-OFF on the skatepark courses."""
import json
from pathlib import Path

import numpy as np
import pytest

from skatepark_ml.courses import make_courses
from skatepark_ml.eval_skatepark_ab import CHECK_METRICS, evaluate
from skatepark_ml.policy import OUTPUT_NAMES, PolicyRunner, load_policy
from skatepark_ml.sim import rollout
from skatepark_ml.teacher import skatepark_teacher

HERE = Path(__file__).resolve().parents[1]
POLICY = HERE / "artifacts" / "ml_path_bend_policy_skatepark.json"
METRICS = HERE / "artifacts" / "skatepark_ab_metrics.json"


@pytest.fixture(scope="module")
def results():
    return evaluate(POLICY, seeds=(0, 1, 2))


def test_four_courses_present(results):
    assert set(results["courses"]) == {"flat_cruise", "bumpy_coping", "banked_carve", "trick_landing"}


def test_all_checks_improved(results):
    assert results["all_checks_improved"] is True
    for course, checks in ((c, v["checks"]) for c, v in results["courses"].items()):
        for m, chk in checks.items():
            assert chk["improved"], (course, m, chk)


@pytest.mark.parametrize("course", ["bumpy_coping", "banked_carve", "trick_landing"])
def test_lateral_and_heading_improve(results, course):
    chk = results["courses"][course]["checks"]
    assert chk["lateral_err_m"]["ml_on"] < 0.5 * chk["lateral_err_m"]["ml_off"]
    assert chk["heading_err_deg"]["ml_on"] < 0.5 * chk["heading_err_deg"]["ml_off"]


def test_bumpy_board_gap_and_chatter_improve(results):
    chk = results["courses"]["bumpy_coping"]["checks"]
    assert chk["board_gap_m"]["ml_on"] < chk["board_gap_m"]["ml_off"]
    assert chk["board_chatter_mps"]["ml_on"] < 0.6 * chk["board_chatter_mps"]["ml_off"]


def test_landing_shock_improves_and_recovers(results):
    c = results["courses"]["trick_landing"]
    chk = c["checks"]
    assert chk["landing_shock_mps"]["ml_on"] < 0.75 * chk["landing_shock_mps"]["ml_off"]
    assert chk["landing_lateral_err_m"]["ml_on"] < chk["landing_lateral_err_m"]["ml_off"]
    on = c["metrics"]["ml_on"]["post_landing_recovery_s"]
    assert on is not None and on < 3.0
    assert c["metrics"]["ml_off"]["post_landing_recovery_s"] is None  # base never re-settles in the window


def test_eval_is_deterministic():
    a = evaluate(POLICY, seeds=(0,))
    b = evaluate(POLICY, seeds=(0,))
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def test_saved_metrics_file_matches_fresh_eval(results):
    saved = json.loads(METRICS.read_text())
    assert saved["schema"] == "skatepark_ab_metrics/v1"
    assert saved["all_checks_improved"] is True
    for course in results["courses"]:
        for m in CHECK_METRICS[course]:
            assert saved["courses"][course]["checks"][m]["ml_on"] == results["courses"][course]["checks"][m]["ml_on"]


def test_rollout_metrics_finite():
    p = PolicyRunner(load_policy(POLICY))
    for c in make_courses().values():
        for on in (False, True):
            r = rollout(c, p if on else None, on)
            for k, v in r.items():
                if isinstance(v, float):
                    assert np.isfinite(v), (c.name, k)


def _course_inputs(name):
    import math
    c = make_courses()[name]
    s = np.linspace(0, c.length_m, 240)
    q = c.sample(s)
    ph = np.arange(len(s)) / 60 * 1.15 * 2 * math.pi
    z = np.zeros_like(s)
    return c, q, np.stack([z, z, q["curv"], q["pitch"], q["roll"], q["bump_l"], q["bump_r"],
                           z + c.speed, np.sin(ph), np.cos(ph), z + 1], axis=1)


def test_inside_carve_lean_follows_turn_direction():
    p = PolicyRunner(load_policy(POLICY))
    _, q, X = _course_inputs("banked_carve")
    Y = p(X)
    lean = Y[:, OUTPUT_NAMES.index("spine_lean_bend")]
    assert np.corrcoef(lean, q["curv"])[0, 1] > 0.9
    assert np.max(np.abs(lean)) > 0.08  # visible lean, rad


def test_counter_push_tapers_pelvis_roll_on_banks_vs_teacher_shape():
    # On the banked course the pelvis-roll residual stays smaller than the spine lean
    # (counter-push braces the hips) - matches the teacher's design.
    p = PolicyRunner(load_policy(POLICY))
    _, q, X = _course_inputs("banked_carve")
    Y = p(X)
    banked = np.abs(q["roll"]) > 0.3
    pr = np.abs(Y[banked, OUTPUT_NAMES.index("pelvis_roll_bend")]).mean()
    sl = np.abs(Y[banked, OUTPUT_NAMES.index("spine_lean_bend")]).mean()
    assert pr < sl


def test_landing_compression_knees_and_pelvis_drop():
    p = PolicyRunner(load_policy(POLICY))
    _, q, X = _course_inputs("trick_landing")
    Y = p(X)
    knee = 0.5 * (Y[:, OUTPUT_NAMES.index("l_knee_extra")] + Y[:, OUTPUT_NAMES.index("r_knee_extra")])
    py = Y[:, OUTPUT_NAMES.index("pelvis_y_bend")]
    land = (q["landing_zone"] > 0.5) | (q["impulse"] > 0.05)
    cruise = q["ground_y"] == 0.0
    cruise &= np.arange(len(cruise)) < 60
    assert knee[land].max() > knee[cruise].mean() + 0.15
    assert py[land].min() < py[cruise].mean() - 0.02


def test_teacher_outputs_within_scale():
    from skatepark_ml.policy import OUT_SCALE
    rng = np.random.default_rng(3)
    X = rng.normal(size=(2000, 11))
    X[:, 10] = 1.0
    Y = skatepark_teacher(X)
    assert np.all(np.abs(Y) <= OUT_SCALE * 0.96 + 1e-12)
