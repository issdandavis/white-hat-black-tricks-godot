import math

import pytest

import evaluate as ev
from helpers import HZ, samples


def ctx(sm=None, signals=None):
    return {"samples": sm if sm is not None else samples(), "signals": signals or [], "hz": HZ}


def test_hspeed_metrics():
    c = ctx()
    assert ev.m_max_hspeed(c, {"probe": "vel"}) == pytest.approx(1.5)
    assert ev.m_mean_hspeed(c, {"probe": "vel", "t0": 0.5, "t1": 1.4}) == pytest.approx(1.5)
    assert ev.m_final_hspeed(c, {"probe": "vel"}) == 0.0
    assert ev.m_time_to_hspeed(c, {"probe": "vel", "value": 1.5}) == pytest.approx(0.2, abs=0.02)
    assert ev.m_time_to_hspeed(c, {"probe": "vel", "value": 9.0}) == -1.0


def test_hspeed_ignores_vertical_component():
    sm = [{"t": 0.0, "vel": [0, 9.0, 0]}, {"t": 0.1, "vel": [3, 9.0, 4]}]
    assert ev.m_max_hspeed(ctx(sm), {"probe": "vel"}) == pytest.approx(5.0)


def test_displacement_metrics():
    c = ctx(samples(speed=2.0, direction=(0.0, -1.0)))
    assert ev.m_distance(c, {"probe": "pos"}) == pytest.approx(2.0 * 1.5 - 2.0 * 0.1, abs=0.1)
    assert ev.m_heading_dot(c, {"probe": "pos", "dir": [0, -1]}) == pytest.approx(1.0)
    assert ev.m_heading_dot(c, {"probe": "pos", "dir": [0, 1]}) == pytest.approx(-1.0)
    assert ev.m_heading_dot(c, {"probe": "pos", "dir": [1, 0]}) == pytest.approx(0.0, abs=1e-9)
    assert ev.m_lateral_drift(c, {"probe": "pos", "dir": [0, -1]}) == pytest.approx(0.0, abs=1e-9)
    assert ev.m_lateral_drift(c, {"probe": "pos", "dir": [1, 0]}) > 1.0


def test_heading_dot_zero_when_not_moving():
    sm = [{"t": 0.0, "pos": [1, 0, 1]}, {"t": 1.0, "pos": [1, 0, 1]}]
    assert ev.m_heading_dot(ctx(sm), {"probe": "pos", "dir": [1, 0]}) == 0.0


def test_scalar_aggregates_and_components():
    sm = [{"t": i / 10, "pitch": v, "pos": [i, 2 * i, 3 * i]} for i, v in enumerate([0.1, 0.3, -0.2, 0.25])]
    c = ctx(sm)
    assert ev.m_min(c, {"probe": "pitch"}) == -0.2
    assert ev.m_max(c, {"probe": "pitch"}) == 0.3
    assert ev.m_mean(c, {"probe": "pitch"}) == pytest.approx(0.1125)
    assert ev.m_first(c, {"probe": "pitch"}) == 0.1
    assert ev.m_last(c, {"probe": "pitch"}) == 0.25
    assert ev.m_delta(c, {"probe": "pitch"}) == pytest.approx(0.15)
    assert ev.m_delta(c, {"probe": "pos", "comp": "y"}) == 6
    assert ev.m_delta(c, {"probe": "pos", "comp": 2}) == 9
    assert ev.m_max_abs_step(c, {"probe": "pitch"}) == pytest.approx(0.5)
    assert ev.m_min(c, {"probe": "pitch", "t0": 0.2, "t1": 0.3}) == -0.2


def test_windows_are_inclusive_and_empty_window_is_an_error():
    sm = samples()
    assert len(ev.window(sm, 0.5, 0.5)) == 1
    with pytest.raises(ev.EvalError, match="no data"):
        ev.m_max(ctx(sm), {"probe": "yaw", "t0": 50, "t1": 60})


def test_unknown_probe_is_an_error():
    with pytest.raises(ev.EvalError, match="not in the trace"):
        ev.m_max(ctx(), {"probe": "nope"})


def test_bool_and_string_metrics():
    sm = [{"t": 0.0, "open": False, "gait": "walk", "hint": "[E] sit"},
          {"t": 0.5, "open": True, "gait": "jog", "hint": "[E] use PC"},
          {"t": 1.0, "open": True, "gait": "sprint", "hint": ""}]
    c = ctx(sm)
    assert ev.m_any_true(c, {"probe": "open"}) == 1.0
    assert ev.m_any_true(c, {"probe": "open", "t1": 0.2}) == 0.0
    assert ev.m_first_true_time(c, {"probe": "open"}) == 0.5
    assert ev.m_first_true_time(c, {"probe": "open", "t1": 0.2}) == -1.0
    assert ev.m_final_string(c, {"probe": "gait"}) == "sprint"
    assert ev.m_final_string(c, {"probe": "gait", "t1": 0.6}) == "jog"
    assert ev.m_any_string(c, {"probe": "hint", "contains": "use pc"}) == 1.0
    assert ev.m_any_string(c, {"probe": "hint", "contains": "zzz"}) == 0.0


def test_signal_count_and_const():
    c = ctx(signals=[{"id": "a", "k": 3}, {"id": "b", "k": 4}, {"id": "a", "k": 9}])
    assert ev.m_signal_count(c, {"id": "a"}) == 2.0
    assert ev.m_signal_count(c, {"id": "zzz"}) == 0.0
    assert ev.m_const(c, {"value": 4}) == 4.0


@pytest.mark.parametrize("yaw", [0.0, 1.0, -2.0, 3.0])
def test_follow_alignment_is_one_when_camera_is_behind_the_yaw(yaw):
    sm = [{"t": 0.0, "pos": [5, 0, 5], "yaw": yaw, "cam": [5 + 4 * math.sin(yaw), 2, 5 + 4 * math.cos(yaw)]}]
    c = ctx(sm)
    assert ev.m_follow_alignment(c, {}) == pytest.approx(1.0)
    assert ev.m_follow_distance(c, {}) == pytest.approx(math.hypot(4, 2))


def test_follow_alignment_is_minus_one_in_front():
    sm = [{"t": 0.0, "pos": [0, 0, 0], "yaw": 0.0, "cam": [0, 1, -4]}]
    assert ev.m_follow_alignment(ctx(sm), {}) == pytest.approx(-1.0)


def test_compute_metrics_wraps_errors_with_context():
    sc = {"id": "s1", "metrics": {"m": {"fn": "max", "probe": "yaw", "t0": 99}}}
    with pytest.raises(ev.EvalError, match=r"scenario s1, metric m"):
        ev.compute_metrics(sc, {"samples": samples()}, HZ)
    with pytest.raises(ev.EvalError, match="unknown fn"):
        ev.compute_metrics({"id": "s", "metrics": {"m": {"fn": "nope"}}}, {"samples": samples()}, HZ)
    with pytest.raises(ev.EvalError, match="missing parameter"):
        ev.compute_metrics({"id": "s", "metrics": {"m": {"fn": "time_to_hspeed"}}}, {"samples": samples()}, HZ)


@pytest.mark.parametrize("op,got,val,tol,ok", [
    ("approx", 1.5, 1.5, 0.1, True), ("approx", 1.7, 1.5, 0.1, False),
    ("rel", 105, 100, 0.1, True), ("rel", 120, 100, 0.1, False),
    ("gt", 2, 1, None, True), ("gt", 1, 1, None, False), ("ge", 1, 1, None, True),
    ("lt", 0, 1, None, True), ("le", 1, 1, None, True), ("le", 1.1, 1, None, False),
    ("eq", 3, 3, None, True), ("ne", 3, 3, None, False),
    ("between", 2, [1, 3], None, True), ("between", 4, [1, 3], None, False),
    ("true", 1.0, None, None, True), ("true", 0.0, None, None, False),
    ("false", 0.0, None, None, True), ("false", 1.0, None, None, False),
    ("contains", "town:Gus", "town:", None, True), ("contains", "pc", "town:", None, False),
])
def test_assert_ops(op, got, val, tol, ok):
    a = {"metric": "m", "op": op}
    if val is not None:
        a["value"] = val
    if tol is not None:
        a["tol"] = tol
    r = ev.check_assert(a, {"m": got}, {})
    assert r["status"] == ("pass" if ok else "fail")
    assert r["measured"] == got


def test_assert_refs_across_scenarios_and_scaling():
    allm = {"walk.speed": 1.5, "jog.speed": 3.3}
    a = {"metric": "speed", "op": "gt", "value": {"ref": "walk.speed", "mul": 2.0}}
    assert ev.check_assert(a, {"speed": 3.3}, allm)["status"] == "pass"
    assert ev.check_assert(a, {"speed": 2.9}, allm)["status"] == "fail"
    a2 = {"metric": "speed", "op": "between", "value": [{"ref": "walk.speed"}, {"ref": "walk.speed", "add": 5}]}
    assert ev.check_assert(a2, {"speed": 3.0}, allm)["expected"] == [1.5, 6.5]
    with pytest.raises(ev.EvalError, match="not a numeric metric"):
        ev.check_assert({"metric": "speed", "op": "gt", "value": {"ref": "ghost.x"}}, {"speed": 1}, allm)


def test_assert_bad_inputs():
    with pytest.raises(ev.EvalError, match="unknown assert op"):
        ev.check_assert({"metric": "m", "op": "zz"}, {"m": 1}, {})
    with pytest.raises(ev.EvalError, match="unknown metric"):
        ev.check_assert({"metric": "ghost", "op": "true"}, {"m": 1}, {})
    with pytest.raises(ev.EvalError, match="needs 'tol'"):
        ev.check_assert({"metric": "m", "op": "approx", "value": 1}, {"m": 1}, {})


def test_baseline_compare_and_track_spec():
    tr = ev.track_spec({"track": {"abs": 0.1, "rel": 0.0}})
    assert ev.compare_baseline("a.b", 1.05, 1.0, tr)["status"] == "pass"
    assert ev.compare_baseline("a.b", 1.2, 1.0, tr)["status"] == "drift"
    assert ev.compare_baseline("a.b", 1.2, None, tr)["status"] == "no_baseline"
    rel = ev.track_spec({"track": {"abs": 0.0, "rel": 0.1}})
    assert ev.compare_baseline("x", 109, 100, rel)["status"] == "pass"
    assert ev.compare_baseline("x", 111, 100, rel)["status"] == "drift"
    assert ev.track_spec({}) is None
    assert ev.track_spec({"track": True}) == ev.DEFAULT_TRACK
    with pytest.raises(ev.EvalError):
        ev.track_spec({"track": "yes"})


def test_check_bindings():
    seen = {"jump": {"exists": True, "events": ["Space", "JOY_BTN_0"]}, "run": {"exists": True, "events": ["Ctrl"]}}
    out = {b["action"]: b for b in ev.check_bindings({"jump": ["Space"], "run": ["Shift"], "gone": ["X"]}, seen)}
    assert out["jump"]["status"] == "pass"
    assert out["run"]["status"] == "fail" and "Shift" in out["run"]["why"]
    assert out["gone"]["status"] == "fail" and "missing from the InputMap" in out["gone"]["why"]
