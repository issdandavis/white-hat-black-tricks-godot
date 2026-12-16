"""External prop catalog (World Graphics Kit): loading, license rejection, builtin replacement, wiring."""
import copy
import json
import os

import pytest

from world_build import BadInput
from world_build import catalog as CAT
from world_build import export_godot as X
from world_build import licenses as Lic
from world_build import validate as V
from conftest import place


def kit_dict():
    return {
        "kit": "Test Kit", "install_path": "res://world_kit/",
        "props": [
            {"id": "fir_a", "glb_path": "props/fir_a.glb", "license": "CC0", "visibility_range": 220,
             "visibility_range_margin": 30, "multimesh": True, "replaces": "builtin:tree"},
            {"id": "fir_b", "glb_path": "props/fir_b.glb", "license": "CC0", "visibility_range": 220,
             "visibility_range_margin": 30, "multimesh": True, "replaces": "builtin:tree", "replace_weight": 3},
            {"id": "sign", "glb_path": "props/sign.glb", "license": "original", "visibility_range": 100,
             "visibility_range_margin": 15, "multimesh": False},
            {"id": "lamp", "glb_path": "props/lamp.glb", "license": "original", "visibility_range": 120,
             "visibility_range_margin": 15, "multimesh": True, "replaces": "builtin:lamp",
             "light_anchor": [0, 8.2, 2.75], "light_color": "#FF9A3C"},
            {"id": "rock", "glb_path": "props/rock.glb", "license": "CC0", "visibility_range": 150,
             "visibility_range_margin": 15, "multimesh": True},
        ]}


@pytest.fixture
def kit(tmp_path):
    d = tmp_path / "kit"
    (d / "props").mkdir(parents=True)
    for n in ("fir_a", "fir_b", "sign", "lamp", "rock"):
        (d / "props" / f"{n}.glb").write_bytes(b"glTF-not-really")
    (d / "prop_catalog.json").write_text(json.dumps(kit_dict()))
    return d


def test_load_kit_catalog(kit):
    c = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    assert sorted(c.props) == ["fir_a", "fir_b", "lamp", "rock", "sign"]
    assert c.install_path == "res://world_kit/" and c.kit == "Test Kit"
    assert c.res_path(c.props["fir_a"]) == "res://world_kit/props/fir_a.glb"
    assert c.vis(c.props["fir_a"]) == {"begin": 0.0, "end": 220.0, "end_margin": 30.0, "fade_mode": 0}
    assert not c.can_batch(c.props["sign"]) and not c.can_batch(c.props["lamp"]) and c.can_batch(c.props["rock"])
    assert c.summary()["replaces"] == {"builtin:lamp": ["lamp"], "builtin:tree": ["fir_a", "fir_b"]}
    assert c.light(c.props["lamp"])["anchor"] == [0.0, 8.2, 2.75] and c.light(c.props["rock"]) is None


@pytest.mark.parametrize("lic", ["CC-BY-4.0", "MIT", "proprietary", "", None, "CC0 + CC-BY", "all rights reserved", 5])
def test_license_outside_original_cc0_is_rejected(kit, lic):
    d = kit_dict()
    d["props"][0]["license"] = lic
    with pytest.raises(BadInput) as ei:
        CAT.Catalog.from_dict(d, path=str(kit / "prop_catalog.json"))
    assert "fir_a" in ei.value.message and "not allowed" in ei.value.message


def test_missing_license_key_rejected_and_good_props_do_not_save_it(kit):
    d = kit_dict()
    del d["props"][2]["license"]
    with pytest.raises(BadInput, match="sign"):
        CAT.Catalog.from_dict(d, path=str(kit / "prop_catalog.json"))


def test_license_match_is_case_insensitive_but_exact(kit):
    d = kit_dict()
    d["props"][0]["license"] = " cc0 "
    c = CAT.Catalog.from_dict(d, path=str(kit / "prop_catalog.json"))
    assert c.props["fir_a"]["license_kind"] == "cc0" and c.props["fir_a"]["license"] == "cc0"


def test_allowed_set_can_narrow_but_never_widen(kit):
    d = kit_dict()
    with pytest.raises(BadInput, match="original"):
        CAT.Catalog.from_dict(d, path=str(kit / "prop_catalog.json"), allowed=("cc0",))  # 'original' props now fail
    with pytest.raises(BadInput, match="subset"):
        CAT.Catalog.from_dict(d, allowed=("original", "cc0", "cc-by"), check_files=False)


@pytest.mark.parametrize("mut,msg", [
    (lambda p: p.update(glb_path="../evil.glb"), "glb_path"),
    (lambda p: p.update(glb_path="/etc/passwd.glb"), "glb_path"),
    (lambda p: p.update(glb_path="props/fir_a.png"), ".glb"),
    (lambda p: p.update(visibility_range=0), "visibility_range"),
    (lambda p: p.update(visibility_range="far"), "visibility_range"),
    (lambda p: p.update(visibility_range_margin=-1), "margin"),
    (lambda p: p.update(multimesh="yes"), "multimesh"),
    (lambda p: p.update(replaces="builtin:spaceship"), "replaces"),
    (lambda p: p.update(id="bad id!"), "id"),
    (lambda p: p.update(light_anchor=[1, 2]), "light_anchor"),
    (lambda p: p.update(replace_weight=0), "replace_weight"),
])
def test_malformed_props_are_rejected(kit, mut, msg):
    d = kit_dict()
    mut(d["props"][0])
    with pytest.raises(BadInput, match=msg):
        CAT.Catalog.from_dict(d, path=str(kit / "prop_catalog.json"))


def test_duplicate_ids_missing_files_and_bad_files(kit, tmp_path):
    d = kit_dict()
    d["props"][1]["id"] = "fir_a"
    with pytest.raises(BadInput, match="duplicate"):
        CAT.Catalog.from_dict(d, path=str(kit / "prop_catalog.json"))
    (kit / "props" / "rock.glb").unlink()
    with pytest.raises(BadInput, match="not found"):
        CAT.Catalog.load(str(kit / "prop_catalog.json"))
    CAT.Catalog.load(str(kit / "prop_catalog.json"), check_files=False)   # opt-out for tests / CI without the kit
    for bad in ("{not json", "[]", '{"props": []}'):
        (tmp_path / "bad.json").write_text(bad)
        with pytest.raises(BadInput):
            CAT.Catalog.load(str(tmp_path / "bad.json"))
    with pytest.raises(BadInput, match="not found"):
        CAT.Catalog.load(str(tmp_path / "nope.json"))
    with pytest.raises(BadInput, match="res://"):
        CAT.Catalog.from_dict(dict(kit_dict(), install_path="/abs/"), check_files=False)


def test_replacement_is_deterministic_weighted_and_only_for_known_builtins(kit):
    c = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    picks = [c.pick_replacement("builtin:tree", f"tree.{i}")["id"] for i in range(400)]
    assert picks == [c.pick_replacement("builtin:tree", f"tree.{i}")["id"] for i in range(400)]  # stable
    a, b = picks.count("fir_a"), picks.count("fir_b")
    assert a + b == 400 and 0.15 < a / 400 < 0.35 and b > 2 * a      # weights 1 : 3
    assert c.pick_replacement("builtin:lamp", "x")["id"] == "lamp"
    assert c.pick_replacement("builtin:bench", "x") is None


def test_match_asset_direct_and_relative_to_asset_root(kit, tmp_path):
    c = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    assert c.match_asset("props/rock.glb")["id"] == "rock"
    assert c.match_asset("props/nothing.glb") is None and c.match_asset("builtin:tree") is None
    assert c.match_asset("kit/props/rock.glb") is None                      # no asset_root: not a catalog path
    assert c.match_asset("kit/props/rock.glb", asset_root=str(tmp_path))["id"] == "rock"
    assert c.match_asset("kit/props/../props/rock.glb", asset_root=str(tmp_path))["id"] == "rock"
    assert c.match_asset("other/props/rock.glb", asset_root=str(tmp_path)) is None


# ---- through the world / export ---------------------------------------------------------------------

@pytest.fixture
def kit_world(tmp_path, kit):
    from world_build import init_world
    w = init_world(str(tmp_path / "kw"), name="kw", cols=2, rows=1, region_size=40.0, seam_width=3.0, npc_per_region=4,
                   npc_total=6, asset_root=str(kit),
                   assets={"props/sign.glb": {"footprint": [1.0, 0.3], "height": 2.0},
                           "props/rock.glb": {"footprint": [1.0, 1.0], "height": 1.0}},
                   godot={"asset_res_prefix": "res://world_build/assets/", "multimesh_threshold": 3})
    return w


def _populate(w, n_trees=6, n_rocks=4):
    w.claim("a", "r0_0")
    ops = [place(5 + 4 * i, 5, asset="builtin:tree", id=f"tree.{i}", tags=["tree"]) for i in range(n_trees)]
    ops += [place(5 + 4 * i, 20, asset="props/rock.glb", id=f"rock.{i}", tags=["prop"]) for i in range(n_rocks)]
    ops += [place(5, 30, asset="props/sign.glb", id="sign.0", tags=["prop"]),
            place(10, 30, asset="builtin:lamp", id="lamp.0", tags=["lamp"]),
            place(15, 30, asset="builtin:bench", id="bench.0", tags=["bench"])]
    w.submit("a", ops)
    return w.snapshot(name="s", force=True)


def test_export_replaces_builtins_and_references_kit_glbs(kit_world, kit, tmp_path):
    snap = _populate(kit_world)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    out = str(tmp_path / "out")
    m = X.export(snap, kit_world.cfg, out, catalog=cat)
    pkg = tmp_path / "out" / "world_build"
    tscn = (pkg / "chunks" / "r0_0.tscn").read_text()
    # trees became kit firs: referenced under res://world_kit/, never copied
    assert 'path="res://world_kit/props/fir_a.glb"' in tscn or 'path="res://world_kit/props/fir_b.glb"' in tscn
    assert "builtin:tree" not in tscn.split("[node")[0]
    assert not (pkg / "assets" / "props" / "fir_a.glb").exists()
    assert not (pkg / "assets" / "props" / "rock.glb").exists()           # explicit catalog placement: referenced too
    assert m["assets_copied"] == [] and m["assets_missing"] == []
    # the un-replaced builtin stays a placeholder box
    assert "builtin:bench" in tscn and "kit:" in tscn
    c = m["catalog"]
    assert c["kit"] == "Test Kit" and c["replaced"] == {"builtin:lamp": 1, "builtin:tree": 6}
    assert sum(c["used"].values()) == 6 + 4 + 1 + 1
    assert c["used"]["rock"] == 4 and c["used"]["sign"] == 1 and c["used"]["lamp"] == 1


def test_licenses_recorded_in_chunk_sidecar_and_export_manifest(kit_world, kit, tmp_path):
    snap = _populate(kit_world)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    m = X.export(snap, kit_world.cfg, str(tmp_path / "o"), catalog=cat)
    side = json.loads((tmp_path / "o" / "world_build" / "chunks" / "r0_0.manifest.json").read_text())
    recs = {a["path"]: a for a in side["assets"]}
    assert recs["kit:rock"]["license"] == "CC0" and recs["kit:rock"]["kind"] == "cc0" and recs["kit:rock"]["allowed"]
    assert recs["kit:rock"]["res_path"] == "res://world_kit/props/rock.glb"
    assert recs["kit:rock"]["placed_as"] == ["props/rock.glb"]
    assert recs["kit:sign"]["kind"] == "original" and recs["kit:sign"]["multimesh"] is False
    assert recs["kit:lamp"]["replaces"] == "builtin:lamp" and recs["kit:lamp"]["placed_as"] == ["builtin:lamp"]
    assert recs["builtin:bench"]["placeholder"] is True
    assert side["catalog"]["kit_props"] == sorted(k[4:] for k in recs if k.startswith("kit:"))
    assert side["catalog"]["replaced_builtins"] == 7
    top = {a["path"]: a for a in m["assets"]}
    assert top["kit:fir_a"]["license"] == "CC0" or top["kit:fir_b"]["license"] == "CC0"
    em = json.loads((tmp_path / "o" / "world_build" / "EXPORT_MANIFEST.json").read_text())
    assert em["catalog"]["kit"] == "Test Kit" and em["catalog"]["allowed_licenses"] == ["original", "cc0"]
    assert em["license_issues"] == [] and all(a["allowed"] for a in em["assets"])


def test_visibility_range_and_multimesh_are_wired_from_the_catalog(kit_world, kit, tmp_path):
    snap = _populate(kit_world, n_trees=9, n_rocks=4)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    X.export(snap, kit_world.cfg, str(tmp_path / "o"), catalog=cat)
    tscn = (tmp_path / "o" / "world_build" / "chunks" / "r0_0.tscn").read_text()
    side = json.loads((tmp_path / "o" / "world_build" / "chunks" / "r0_0.manifest.json").read_text())
    mms = {m["asset"]: m for m in side["multimeshes"]}
    # rock (multimesh=true, 4 >= threshold 3) is batched with the catalog's 150 m / 15 m margin
    assert "kit:rock" in mms and mms["kit:rock"]["count"] == 4 and mms["kit:rock"]["visibility_range"] == [0.0, 150.0, 15.0]
    node = tscn.split('[node name="mm_kit_rock"')[1].split("[node")[0]
    assert "visibility_range_end = 150\n" in node and "visibility_range_end_margin = 15\n" in node
    assert "metadata/wb_vis_end = 150" in node and 'metadata/wb_catalog = "rock"' in node
    assert "source_scene = ExtResource" in node
    # trees: 220 m / 30 m; any batched fir uses the catalog range too
    for k, m in mms.items():
        if k.startswith("kit:fir"):
            assert m["visibility_range"] == [0.0, 220.0, 30.0]
    # the sign is multimesh=false: a single instance with its own range, no MultiMeshInstance3D
    sign = tscn.split('[node name="sign_0"')[1].split("[node")[0]
    assert "metadata/wb_vis_end = 100" in sign and "metadata/wb_vis_end_margin = 15" in sign
    assert "kit:sign" not in mms


def test_multimesh_false_is_never_batched_even_above_threshold(kit_world, kit, tmp_path):
    kit_world.claim("a", "r0_0")
    kit_world.submit("a", [place(5 + 4 * i, 5, asset="props/sign.glb", id=f"sign.{i}", tags=["prop"]) for i in range(8)])
    snap = kit_world.snapshot(name="s2", force=True)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    X.export(snap, kit_world.cfg, str(tmp_path / "o"), catalog=cat)
    side = json.loads((tmp_path / "o" / "world_build" / "chunks" / "r0_0.manifest.json").read_text())
    assert side["multimeshes"] == [] and side["counts"]["instanced"] == 8
    assert Lic.load_index(kit_world.cfg, cat).lookup("props/sign.glb")["allowed"]


def test_lamp_gets_a_sodium_spotlight_and_is_not_batched(kit_world, kit, tmp_path):
    kit_world.claim("a", "r0_0")
    kit_world.submit("a", [place(4 + 5 * i, 8, asset="builtin:lamp", id=f"lamp.{i}", tags=["lamp"]) for i in range(7)])
    snap = kit_world.snapshot(name="s4", force=True)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    X.export(snap, kit_world.cfg, str(tmp_path / "o"), catalog=cat)
    tscn = (tmp_path / "o" / "world_build" / "chunks" / "r0_0.tscn").read_text()
    assert tscn.count('type="SpotLight3D"') == 7 and tscn.count('groups=["wk_sodium_light"]') == 7
    assert "metadata/base_energy = 5" in tscn and "spot_angle = 68" in tscn and "spot_range = 26" in tscn
    assert "Transform3D(1, 0, 0, 0, 0, 1, 0, -1, 0, 0, 8.2, 2.75)" in tscn          # anchor, pointing down
    assert 'name="mm_kit_lamp"' not in tscn and "kit:lamp" not in tscn.split("[node name=\"MultiMeshes\"")[1].split("[node name=\"NPCSpawns\"")[0]
    X.export(snap, kit_world.cfg, str(tmp_path / "o2"), catalog=cat, lamp_lights=False)
    assert "SpotLight3D" not in (tmp_path / "o2" / "world_build" / "chunks" / "r0_0.tscn").read_text()


def test_validate_accepts_catalog_glbs_only_with_the_catalog(kit_world, kit):
    snap = _populate(kit_world)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    plain = [i for i in V.validate_snapshot(kit_world, snap) if i["rule"] == "asset_license"]
    assert plain and all("unknown licensing" in i["message"] for i in plain)       # no catalog: unlisted glbs refused
    with_cat = [i for i in V.validate_snapshot(kit_world, snap, catalog=cat) if i["rule"] == "asset_license"]
    assert with_cat == []


def test_export_without_catalog_still_refuses_unlisted_kit_glbs(kit_world, tmp_path):
    snap = _populate(kit_world)
    from world_build import OpRejected
    with pytest.raises(OpRejected, match="unknown licensing"):
        X.export(snap, kit_world.cfg, str(tmp_path / "o"))


def test_catalog_refuses_to_launder_a_forbidden_license(kit_world, kit, tmp_path):
    """A LICENSES.md that forbids a path wins over a catalog claiming it is CC0."""
    (kit / "LICENSES.md").write_text("| File / folder | What it is | Source | License |\n|---|---|---|---|\n"
                                     "| `props/rock.glb` | x | y | not licensed for redistribution |\n")
    snap = _populate(kit_world)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    issues = [i for i in V.validate_snapshot(kit_world, snap, catalog=cat) if i["rule"] == "asset_license"]
    assert issues and all("rock" in i["message"] for i in issues)


def test_no_catalog_means_unchanged_export(kit_world, tmp_path):
    """Regression: without --catalog/--heightmap the export has no kit: assets and no new node types."""
    kit_world.claim("a", "r0_0")
    kit_world.submit("a", [place(5, 5, asset="builtin:tree", id="t0", tags=["tree"]),
                           place(9, 5, asset="props/rock.glb", id="r0", tags=["prop"]),
                           {"type": "add_path", "kind": "road", "width": 3, "points": [[0, 15], [10, 15]]}])
    # the unlisted rock glb needs a licence record: use world.json `licenses.extra` through force
    snap = kit_world.snapshot(name="s5", force=True)
    m = X.export(snap, kit_world.cfg, str(tmp_path / "o"), force_licenses=True)
    tscn = (tmp_path / "o" / "world_build" / "chunks" / "r0_0.tscn").read_text()
    assert "kit:" not in tscn and "SpotLight3D" not in tscn and "wb_ground_y" not in tscn
    assert m["catalog"] is None and m["heightmap"] is None
    assert "0, 0, 0, 0, 0, 0, 0, 0.05, 15" in tscn                       # flat path points unchanged


def test_export_is_deterministic_with_a_catalog(kit_world, kit, tmp_path):
    snap = _populate(kit_world)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    X.export(snap, kit_world.cfg, str(tmp_path / "a"), catalog=cat)
    X.export(snap, kit_world.cfg, str(tmp_path / "b"), catalog=cat)
    for rel in ("chunks/r0_0.tscn", "chunks/r0_0.manifest.json", "EXPORT_MANIFEST.json"):
        assert (tmp_path / "a" / "world_build" / rel).read_text() == (tmp_path / "b" / "world_build" / rel).read_text()


def test_catalog_dict_is_not_mutated_by_export(kit_world, kit, tmp_path):
    snap = _populate(kit_world)
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    before = copy.deepcopy(cat.props)
    X.export(snap, kit_world.cfg, str(tmp_path / "a"), catalog=cat)
    assert cat.props == before
