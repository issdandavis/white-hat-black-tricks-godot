import json

import pytest

from arcadeh.rubric import ITEMS, RubricInputError, evaluate, load_index
from arcadeh.vision import Budget, MockVision


def test_default_capture_passes_all_five(default_capture):
    r = evaluate(default_capture)
    assert ITEMS == ["V1", "V2", "V3", "V4", "V5"]
    assert {k: v["pass"] for k, v in r["items"].items()} == {k: True for k in ITEMS}
    assert r["passed"] == 5 and r["gate_pass"] and r["vision"]["backend"] == "offline"
    assert r["items"]["V4"]["script_only"]


def test_v1_tell_readability_fails_with_slow_fade_in(capture_with):
    r = evaluate(capture_with(tell_fade_in_s=0.5))
    v1 = r["items"]["V1"]
    assert not v1["pass"] and v1["metric"]["pass_episodes"] < 8


def test_v1_detects_exact_onset(default_capture):
    det = evaluate(default_capture)["items"]["V1"]["metric"]["detail"]
    assert all(d["detected"] == d["truth_index"] for d in det)


def test_v2_hud_legibility_fails_with_tiny_font(capture_with):
    r = evaluate(capture_with(hud_px=8))
    v2 = r["items"]["V2"]
    assert not v2["pass"]
    assert any(not v["legible"] for v in v2["metric"]["variants"])


def test_v3_juice_fails_without_flash_or_hitstop(capture_with):
    r = evaluate(capture_with(flash=False, hitstop_frames=0))
    v3 = r["items"]["V3"]
    assert not v3["pass"] and v3["metric"]["ratio_a_over_b"] < 1.5


def test_v3_hitstop_detected(default_capture):
    m = evaluate(default_capture)["items"]["V3"]["metric"]
    assert m["A"]["held_frames"] >= 2 and m["hitstop_ok"]


def test_v4_contrast_fails_for_dark_tells(capture_with):
    r = evaluate(capture_with(tell_color="#3A2030", ring_color="#2A2A20"))
    v4 = r["items"]["V4"]
    assert not v4["pass"] and v4["metric"]["worst_ratio"] < 3.0
    assert not r["gate_pass"]                  # V4 failing always fails P3


def test_v4_reports_cvd_ratios(default_capture):
    rows = evaluate(default_capture)["items"]["V4"]["metric"]["detail"]
    assert all(set(r["ratios"]) == {"normal", "protan", "deutan"} for r in rows)


def test_v5_clutter_fails_with_many_particles(capture_with):
    r = evaluate(capture_with(ambient_particles=9))
    v5 = r["items"]["V5"]
    assert not v5["pass"] and v5["metric"]["max_distractors"] >= 3


def test_gate_needs_four_of_five(capture_with):
    r = evaluate(capture_with(ambient_particles=9))
    assert r["passed"] == 4 and r["gate_pass"]


def test_mock_agree_and_budget(default_capture):
    mv = MockVision("agree", Budget(10))
    r = evaluate(default_capture, mv)
    assert r["passed"] == 5 and mv.budget.calls == 10
    assert r["items"]["V2"]["model"]["accuracy"] == 1.0
    assert r["items"]["V3"]["model"]["pass"] is True
    assert "model" not in r["items"]["V4"]


def test_mock_blind_fails_model_items(default_capture):
    r = evaluate(default_capture, MockVision("blind"))
    for it in ("V1", "V2", "V3", "V5"):
        assert not r["items"][it]["pass"], it
        assert r["items"][it]["disagreement"]
    assert r["items"]["V4"]["pass"]
    assert not r["gate_pass"]


def test_metric_policy_ignores_model(default_capture):
    r = evaluate(default_capture, MockVision("contrarian"), {"policy": "metric"})
    assert r["passed"] == 5


def test_v3_position_swap(default_capture):
    r = evaluate(default_capture, MockVision("agree"))
    sides = [v["a_side"] for v in r["items"]["V3"]["model"]["verdicts"]]
    assert "left" in sides and "right" in sides


def test_budget_exhaustion(default_capture):
    mv = MockVision("agree", Budget(2))
    r = evaluate(default_capture, mv)
    assert mv.budget.calls == 2 and mv.budget.skipped > 0
    assert r["vision"]["skipped_over_budget"] > 0


def test_bad_inputs(tmp_path):
    with pytest.raises(RubricInputError):
        load_index(tmp_path)
    (tmp_path / "frames.json").write_text("{nope")
    with pytest.raises(RubricInputError):
        load_index(tmp_path)
    (tmp_path / "frames.json").write_text(json.dumps({"schema": "other"}))
    with pytest.raises(RubricInputError):
        load_index(tmp_path)


def test_missing_frame_file(tmp_path, default_capture):
    idx = json.loads((default_capture / "frames.json").read_text())
    idx["hud"][0]["file"] = "frames/missing.png"
    (tmp_path / "frames.json").write_text(json.dumps(idx))
    import shutil
    shutil.copytree(default_capture / "frames", tmp_path / "frames")
    with pytest.raises(RubricInputError, match="missing"):
        evaluate(tmp_path)


def test_v3_position_bias_is_not_a_pass(default_capture):
    r = evaluate(default_capture, MockVision("blind"))      # always answers "left"
    m = r["items"]["V3"]["model"]
    assert m["pass_votes"] == 2 and m["pass"] is False and m["position_bias"] is True


def test_same_reading_rules():
    from arcadeh.rubric import same_reading
    assert same_reading("0.0", "00.0") and same_reading("150", "000150") and same_reading("3/3", "3/3")
    assert not same_reading("2/3", "3/3") and not same_reading("15.3", "15.8") and not same_reading(None, "1")


def test_hud_frame_has_nontrivial_truth(default_capture):
    idx = json.loads((default_capture / "frames.json").read_text())
    assert idx["hud"][0]["truth"]["score"] != "000000"
