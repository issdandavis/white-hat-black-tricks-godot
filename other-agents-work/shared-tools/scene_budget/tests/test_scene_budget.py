import json
import subprocess
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[1]
CLI = HERE / "scene_budget.py"


@pytest.fixture
def proj(tmp_path):
    p = tmp_path / "proj"
    (p / "scenes").mkdir(parents=True)
    (p / "scripts").mkdir()
    (p / "project.godot").write_text("config_version=5\n")
    (p / "scenes/main.tscn").write_text('[gd_scene format=3]\n\n[node name="Main" type="Node3D"]\n')
    (p / "scenes/room.tscn").write_text(
        '[gd_scene format=3]\n\n'
        '[ext_resource type="PackedScene" path="res://scenes/lamp.tscn" id="1"]\n\n'
        '[node name="Room" type="Node3D"]\n\n'
        '[node name="Lamp" type="OmniLight3D" parent="."]\nshadow_enabled = true\n\n'
        '[node name="Fill" type="OmniLight3D" parent="."]\n\n'
        '[node name="Sun" type="DirectionalLight3D" parent="."]\nshadow_enabled = true\n\n'
        '[node name="Box" type="MeshInstance3D" parent="."]\n\n'
        '[node name="HiddenShadow" type="MeshInstance3D" parent="."]\ncast_shadow = 0\n\n'
        '[node name="Prop" parent="." instance=ExtResource("1")]\n')
    (p / "scripts/builder.gd").write_text(
        "extends Node3D\nfunc build():\n\tfor i in 4:\n\t\tvar l := OmniLight3D.new()\n"
        "\t\tl.shadow_enabled = true\n\tvar m := MeshInstance3D.new()\n\t# var x := SpotLight3D.new()\n")
    return p


def run(*args):
    return subprocess.run([sys.executable, str(CLI), *map(str, args)], capture_output=True, text=True)


def test_static_counts(proj, tmp_path):
    r = run(proj, "--json-out", tmp_path / "r.json", "--md-out", tmp_path / "r.md", "--quiet")
    assert r.returncode == 0, r.stderr
    rep = json.loads((tmp_path / "r.json").read_text())
    room = [s for s in rep["scenes_static"] if s["scene"] == "res://scenes/room.tscn"][0]
    assert room["nodes"] == 7
    assert room["lights"] == 3 and room["shadow_lights"] == 2
    assert room["mesh_instances"] == 2 and room["shadow_casters"] == 1
    assert room["instances"] == ["res://scenes/lamp.tscn"]
    sc = rep["scripts"]
    assert sc["light_constructors"] == 1  # the commented-out constructor is ignored
    assert sc["shadow_enabled_assignments"] == 1
    assert "scene_budget" in (tmp_path / "r.md").read_text()


def test_runtime_budget(proj, tmp_path):
    rt = tmp_path / "rt.json"
    rt.write_text(json.dumps({"scenes": [
        {"scene": "res://scenes/main.tscn", "nodes": 4200, "lights": 30, "shadow_lights": 6,
         "mesh_instances": 1500, "draw_calls": 900, "primitives": 1000000},
        {"scene": "res://scenes/room.tscn", "nodes": 300, "lights": 80, "shadow_lights": 20,
         "mesh_instances": 100, "draw_calls": 100, "primitives": 50000}], "godot": "4.7.2"}))
    r = run(proj, "--runtime", rt, "--out", tmp_path / "o", "--quiet")
    assert r.returncode == 1
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert {(o["scene"], o["metric"]) for o in rep["over_budget"]} == {
        ("res://scenes/room.tscn", "lights"), ("res://scenes/room.tscn", "shadow_lights")}
    b = tmp_path / "b.json"
    b.write_text('{"lights": 100, "shadow_lights": 30}')
    assert run(proj, "--runtime", rt, "--budget", b, "--quiet").returncode == 0


def test_deterministic(proj, tmp_path):
    run(proj, "--json-out", tmp_path / "a.json", "--quiet")
    run(proj, "--json-out", tmp_path / "b.json", "--quiet")
    assert (tmp_path / "a.json").read_bytes() == (tmp_path / "b.json").read_bytes()


def test_read_only(proj, tmp_path):
    before = sorted((p.relative_to(proj).as_posix(), p.stat().st_mtime_ns) for p in proj.rglob("*"))
    run(proj, "--out", tmp_path / "o", "--quiet")
    after = sorted((p.relative_to(proj).as_posix(), p.stat().st_mtime_ns) for p in proj.rglob("*"))
    assert before == after


def test_bad_input_exit_2(proj, tmp_path):
    assert run(tmp_path / "nope").returncode == 2
    assert run(tmp_path).returncode == 2
    assert run(proj, "--runtime", tmp_path / "missing.json").returncode == 2
    bad = tmp_path / "bad.json"
    bad.write_text("{")
    assert run(proj, "--runtime", bad).returncode == 2
    bad.write_text('{"x": 1}')
    assert run(proj, "--runtime", bad).returncode == 2
    bad.write_text('{"unknown": 1}')
    assert run(proj, "--budget", bad).returncode == 2
    assert run().returncode == 2


def test_capture_script_present():
    gd = (HERE / "capture_counts.gd").read_text()
    assert "RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME" in gd and "extends SceneTree" in gd
