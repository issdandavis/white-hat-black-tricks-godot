import copy
import json

import pytest

import input_script as isc
from helpers import spec, walk_scenario


def test_valid_spec_passes():
    isc.validate_script(spec())


@pytest.mark.parametrize("mut,msg", [
    (lambda s: s.update(format="nope"), "format"),
    (lambda s: s.update(name="has space"), "name"),
    (lambda s: s.update(physics_hz=5), "physics_hz"),
    (lambda s: s.update(seed="x"), "seed"),
    (lambda s: s.update(main_scene="scenes/main.tscn"), "main_scene"),
    (lambda s: s.update(window_size=[10, 10]), "window_size"),
    (lambda s: s.update(probes={}), "probes"),
    (lambda s: s.update(scenarios=[]), "scenarios"),
    (lambda s: s["scenarios"][0].update(duration=0), "duration"),
    (lambda s: s["scenarios"][0].update(control="jump"), "control"),
    (lambda s: s["scenarios"][0].update(id="bad id"), "identifier"),
    (lambda s: s["scenarios"][0]["timeline"].append({"t": 0.1, "op": "teleport"}), "unknown op"),
    (lambda s: s["scenarios"][0]["timeline"].append({"t": 0.1, "tick": 3, "op": "release_all"}), "exactly one"),
    (lambda s: s["scenarios"][0]["timeline"].append({"t": -1, "op": "release_all"}), ">= 0"),
    (lambda s: s["scenarios"][0]["timeline"].append({"t": 0, "op": "key"}), "needs 'key'"),
    (lambda s: s["scenarios"][0]["timeline"].append({"t": 0, "op": "joy_axis", "axis": "left_x", "value": 3}), "[-1, 1]"),
    (lambda s: s["scenarios"][0]["timeline"].append({"t": 0, "op": "mouse_button", "button": "x"}), "left/right/middle"),
    (lambda s: s["scenarios"][0]["timeline"].append({"t": 0, "op": "release_all", "repeat": 3}), "every"),
    (lambda s: s["scenarios"][0]["metrics"].update(bad={"nofn": 1}), "needs 'fn'"),
    (lambda s: s["scenarios"][0]["asserts"].append({"metric": "plateau"}), "metric and op"),
    (lambda s: s["scenarios"].append(copy.deepcopy(s["scenarios"][0])), "duplicate"),
    (lambda s: s.update(bindings={"a": "W"}), "bindings"),
    (lambda s: s.update(signals=[{"id": "x"}]), "signal"),
])
def test_invalid_specs_are_rejected(mut, msg):
    s = spec()
    mut(s)
    with pytest.raises(isc.ScriptError, match=msg):
        isc.validate_script(s)


def test_load_script_errors(tmp_path):
    with pytest.raises(isc.ScriptError, match="not found"):
        isc.load_script(tmp_path / "nope.json")
    bad = tmp_path / "bad.json"
    bad.write_text("{oops")
    with pytest.raises(isc.ScriptError, match="invalid JSON"):
        isc.load_script(bad)
    good = tmp_path / "good.json"
    good.write_text(json.dumps(spec()))
    assert isc.load_script(good)["name"] == "demo"


def test_compile_converts_seconds_to_ticks_and_sorts():
    s = spec([walk_scenario(timeline=[{"t": 1.0, "op": "key", "key": "A", "pressed": False},
                                      {"t": 0.5, "op": "key", "key": "A"}])])
    c = isc.compile_script(s)
    tl = c["scenarios"][0]["timeline"]
    assert [e["tick"] for e in tl] == [30, 60]
    assert c["scenarios"][0]["duration_ticks"] == 120
    assert "t" not in tl[0]
    assert "asserts" not in c["scenarios"][0] and "metrics" not in c["scenarios"][0]


def test_compile_expands_repeat_and_keeps_same_tick_order():
    s = spec([walk_scenario(timeline=[
        {"tick": 6, "op": "mouse_motion", "dx": 5, "dy": 0, "repeat": 4, "every_ticks": 3},
        {"tick": 6, "op": "note", "text": "first"}, {"tick": 6, "op": "note", "text": "second"}])])
    tl = isc.compile_script(s)["scenarios"][0]["timeline"]
    assert [e["tick"] for e in tl if e["op"] == "mouse_motion"] == [6, 9, 12, 15]
    notes = [e["text"] for e in tl if e["op"] == "note"]
    assert notes == ["first", "second"]


def test_compile_every_seconds_and_rounding_guard():
    s = spec([walk_scenario(timeline=[{"t": 0, "op": "release_all", "repeat": 3, "every": 0.5}])])
    assert [e["tick"] for e in isc.compile_script(s)["scenarios"][0]["timeline"]] == [0, 30, 60]
    s = spec([walk_scenario(timeline=[{"t": 0, "op": "release_all", "repeat": 3, "every": 0.001}])])
    with pytest.raises(isc.ScriptError, match="rounds to 0"):
        isc.compile_script(s)


def test_event_after_end_is_an_error():
    s = spec([walk_scenario(duration=1.0, timeline=[{"t": 2.0, "op": "release_all"}])])
    with pytest.raises(isc.ScriptError, match="after the end"):
        isc.compile_script(s)


def test_compile_is_pure_and_deterministic():
    s = spec()
    before = json.dumps(s, sort_keys=True)
    a = isc.dumps(isc.compile_script(s))
    b = isc.dumps(isc.compile_script(s))
    assert a == b and json.dumps(s, sort_keys=True) == before


def test_driver_implements_every_op_the_validator_allows():
    from pathlib import Path
    gd = (Path(isc.__file__).parent / "godot" / "controls_driver.gd").read_text()
    for op in isc.OPS:
        assert f'"{op}":' in gd, f"controls_driver.gd has no handler for op {op!r}"
