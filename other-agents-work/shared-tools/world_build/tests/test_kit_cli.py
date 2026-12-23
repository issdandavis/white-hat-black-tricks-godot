"""`wb export --catalog/--heightmap`, `wb validate --catalog`, world.json defaults, and the kit demo."""
import json
import os
import re
import struct
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WB = os.path.join(HERE, "wb")
KIT = "/workspace/college-hacker-game/studio/handoff/codet/world_graphics_kit"


def wb(world, *args, agent="alice", check=None):
    env = dict(os.environ, WB_WORLD=world, WB_AGENT=agent)
    p = subprocess.run([WB, *args], capture_output=True, text=True, env=env, timeout=120)
    if check is not None:
        assert p.returncode == check, (p.returncode, p.stdout, p.stderr)
    return p


@pytest.fixture
def kit(tmp_path):
    d = tmp_path / "kit"
    (d / "props").mkdir(parents=True)
    (d / "terrain").mkdir()
    for n in ("fir", "rock"):
        (d / "props" / f"{n}.glb").write_bytes(b"glTF-not-really")
    (d / "prop_catalog.json").write_text(json.dumps({"kit": "CLI Kit", "props": [
        {"id": "fir", "glb_path": "props/fir.glb", "license": "CC0", "visibility_range": 200, "visibility_range_margin": 20,
         "multimesh": True, "replaces": "builtin:tree"},
        {"id": "rock", "glb_path": "props/rock.glb", "license": "original", "visibility_range": 90, "visibility_range_margin": 9,
         "multimesh": False}]}))
    # 5 x 3 grid, 20 m spacing (x 0..80, z 0..40), a plane rising 1 m per metre of x (0..80 m)
    vals = [round((20.0 * c) / 100.0 * 65535) for r in range(3) for c in range(5)]
    (d / "terrain" / "hm.r16").write_bytes(struct.pack("<15H", *vals))
    (d / "terrain" / "heightmap_meta.json").write_text(json.dumps({
        "width": 5, "height": 3, "min_x": 0.0, "max_x": 80.0, "min_z": 0.0, "max_z": 40.0, "spacing_m": 20.0,
        "min_elevation_m": 0.0, "max_elevation_m": 100.0}))
    return d


@pytest.fixture
def w(tmp_path, kit):
    d = str(tmp_path / "w")
    wb(d, "init", "--name", "kitcli", "--cols", "2", "--rows", "1", "--region-size", "40", "--asset-root", str(kit), check=0)
    wb(d, "claim", "r0_0", check=0)
    wb(d, "claim", "r1_0", check=0)
    wb(d, "op", "place", "--asset", "builtin:tree", "--pos", "10,10", "--id", "t0", "--tags", "tree", check=0)
    wb(d, "op", "place", "--asset", "props/rock.glb", "--pos", "30,10", "--id", "r0", "--footprint", "1,1", "--height", "1", check=0)
    wb(d, "op", "place", "--asset", "builtin:tree", "--pos", "60,10", "--id", "t1", "--tags", "tree", check=0)
    return d


def exported(w, tmp_path, *extra, check=0, name="o"):
    out = str(tmp_path / name)
    p = wb(w, "export", "--out", out, "--json", *extra, check=check)
    return out, p


def test_export_without_options_refuses_the_unlisted_kit_glb(w, tmp_path):
    p = wb(w, "export", "--out", str(tmp_path / "o"), check=2)
    assert "unknown licensing" in p.stdout + p.stderr


def test_validate_with_catalog(w, kit):
    assert wb(w, "validate", check=1).returncode == 1                                   # unlisted licence without a catalog
    p = wb(w, "validate", "--catalog", str(kit / "prop_catalog.json"), "--json")
    assert p.returncode == 0, p.stdout
    assert json.loads(p.stdout)["errors"] == 0


def test_export_with_catalog_and_heightmap_flags(w, kit, tmp_path):
    out, p = exported(w, tmp_path, "--catalog", str(kit / "prop_catalog.json"),
                      "--heightmap", str(kit / "terrain" / "hm.r16"), "--format", "all")
    m = json.loads(p.stdout)
    assert m["catalog"]["kit"] == "CLI Kit" and m["catalog"]["used"] == {"fir": 2, "rock": 1}
    assert m["heightmap"]["y_range"] == pytest.approx([10.0, 60.0], abs=0.01)
    data = json.loads(open(os.path.join(out, "world_build", "kitcli.world.json")).read())
    ys = {e["id"]: e["pos"][1] for e in data["entities"]}
    assert ys == pytest.approx({"t0": 10.0, "r0": 30.0, "t1": 60.0}, abs=0.01)           # meta auto-detected beside the r16
    assert all(e["res_path"].startswith("res://world_kit/props/") for e in data["entities"])
    assert "res://world_build/assets" not in open(os.path.join(out, "world_build", "chunks", "r0_0.tscn")).read()


def test_explicit_heightmap_meta_flag_and_strict(w, kit, tmp_path):
    other = tmp_path / "other_meta.json"
    meta = json.loads((kit / "terrain" / "heightmap_meta.json").read_text())
    meta["max_elevation_m"] = 200.0                                                     # doubles every height
    other.write_text(json.dumps(meta))
    out, p = exported(w, tmp_path, "--catalog", str(kit / "prop_catalog.json"), "--heightmap", str(kit / "terrain" / "hm.r16"),
                      "--heightmap-meta", str(other), "--format", "loader", name="o2")
    data = json.loads(open(os.path.join(out, "world_build", "kitcli.world.json")).read())
    assert {e["id"]: e["pos"][1] for e in data["entities"]}["t1"] == pytest.approx(120.0, abs=0.02)
    # strict: a point outside the 80 m x 40 m heightmap fails with exit 2
    wb(w, "op", "place", "--asset", "builtin:bench", "--pos", "70,35", "--id", "b0", check=0)
    wb(w, "export", "--out", str(tmp_path / "o3"), "--catalog", str(kit / "prop_catalog.json"),
       "--heightmap", str(kit / "terrain" / "hm.r16"), "--heightmap-strict", check=0)       # everything inside: fine
    # shrink the heightmap's meta bounds so x 60..70 is outside
    meta2 = json.loads((kit / "terrain" / "heightmap_meta.json").read_text())
    meta2.update(max_x=60.0, width=4)
    small = tmp_path / "small_meta.json"
    small.write_text(json.dumps(meta2))
    (kit / "terrain" / "small.r16").write_bytes(struct.pack("<12H", *([1000] * 12)))
    p3 = wb(w, "export", "--out", str(tmp_path / "o4"), "--catalog", str(kit / "prop_catalog.json"),
            "--heightmap", str(kit / "terrain" / "small.r16"), "--heightmap-meta", str(small), "--heightmap-strict", check=2)
    assert "outside the heightmap" in p3.stdout + p3.stderr


def test_world_json_defaults_for_catalog_and_heightmap(w, kit, tmp_path):
    wj = os.path.join(w, "world.json")
    d = json.load(open(wj))
    d["catalog"] = str(kit / "prop_catalog.json")
    d["heightmap"] = {"r16": str(kit / "terrain" / "hm.r16")}
    json.dump(d, open(wj, "w"))
    out, p = exported(w, tmp_path, name="o5")
    m = json.loads(p.stdout)
    assert m["catalog"]["kit"] == "CLI Kit" and m["heightmap"]["grid"] == [5, 3]
    rel = os.path.join(w, "cat.json")                                                   # relative paths resolve against the world dir
    open(rel, "w").write(open(kit / "prop_catalog.json").read())
    d["catalog"] = "cat.json"
    json.dump(d, open(wj, "w"))
    p2 = wb(w, "export", "--out", str(tmp_path / "o6"), "--json")
    assert p2.returncode == 2 and "not found next to the catalog" in p2.stdout + p2.stderr   # props/ lives in the kit, not the world dir


def test_bad_catalog_and_heightmap_inputs_exit_2(w, kit, tmp_path):
    bad = tmp_path / "bad.json"
    d = json.loads((kit / "prop_catalog.json").read_text())
    d["props"][0]["license"] = "CC-BY-4.0"
    bad.write_text(json.dumps(d))
    p = wb(w, "export", "--out", str(tmp_path / "x"), "--catalog", str(bad), check=2)
    assert "not allowed" in p.stdout + p.stderr
    p = wb(w, "export", "--out", str(tmp_path / "x"), "--catalog", str(tmp_path / "missing.json"), check=2)
    assert "not found" in p.stdout + p.stderr
    p = wb(w, "export", "--out", str(tmp_path / "x"), "--catalog", str(kit / "prop_catalog.json"),
           "--heightmap", str(tmp_path / "nope.r16"), check=2)
    assert "not found" in p.stdout + p.stderr
    p = wb(w, "export", "--out", str(tmp_path / "x"), "--catalog", str(kit / "prop_catalog.json"),
           "--heightmap-meta", str(kit / "terrain" / "heightmap_meta.json"), check=2)
    assert "needs --heightmap" in p.stdout + p.stderr


# ---- generated GDScript sanity (the real engine run is godot_verify) ---------------------------------

def test_exported_gdscripts_are_the_fixed_versions(tmp_path):
    sys.path.insert(0, HERE)
    from world_build import export_godot as X
    assert "n is GeometryInstance3D" in X.CHUNK_GD and "VisualInstance3D" not in X.CHUNK_GD
    assert "set_instance_transform" in X.MULTIMESH_GD and "_collect" in X.MULTIMESH_GD
    # instance_count is reset BEFORE transform_format is changed (Godot errors otherwise)
    fill = X.MULTIMESH_GD.split("func _fill")[1]
    assert fill.index("instance_count = 0") < fill.index("transform_format")
    assert "wk_sodium_light" in X.LOADER_GD and "points_y" in X.LOADER_GD


# ---- the demo with the real kit (skipped when the kit is not on this box) ----------------------------

@pytest.mark.skipif(not os.path.isfile(os.path.join(KIT, "prop_catalog.json")), reason="World Graphics Kit not on this box")
def test_kit_demo_builds_validates_and_exports(tmp_path):
    sys.path.insert(0, os.path.join(HERE, "demo"))
    import kit_demo
    r = kit_demo.build(KIT, str(tmp_path / "d"), seed=7)
    assert r["validate"]["errors"] == 0 and r["validate"]["warnings"] == 0
    m = r["manifest"]
    assert m["counts"]["entities"] > 150 and len(m["chunks"]) == 48
    assert m["catalog"]["replaced"]["builtin:tree"] >= 100 and m["catalog"]["replaced"]["builtin:lamp"] >= 5
    assert {"footbridge", "trailhead_sign", "boulder_a", "fir_a", "sodium_streetlamp"} <= set(m["catalog"]["used"])
    assert m["license_issues"] == [] and all(a["allowed"] for a in m["assets"])
    assert m["heightmap"]["y_range"][1] - m["heightmap"]["y_range"][0] > 5
    # deterministic: same seed, same export
    r2 = kit_demo.build(KIT, str(tmp_path / "d2"), seed=7)
    def body(res):   # the ops hash covers log timestamps; everything else must match byte for byte
        t = open(os.path.join(res["export"], "world_build", "chunks", "r2_1.tscn")).read()
        return re.sub(r'metadata/wb_ops_hash = "[0-9a-f]*"\n', "", t)
    assert body(r) == body(r2)
