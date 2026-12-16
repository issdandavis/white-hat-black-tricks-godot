import os

import pytest

from world_build import BadInput, OpRejected, licenses as L
from world_build import export_godot as X
from world_build import validate as V
from conftest import place

ART = "/workspace/college-hacker-game/art-work"


def test_classify():
    assert L.classify_license("Ours (project)") == "original"
    assert L.classify_license("CC0 base + ours (project)") == "cc0"
    assert L.classify_license("CC0") == "cc0"
    assert L.classify_license("our own work, free to use") == "original"
    assert L.classify_license("Free use, no restrictions (credit line requested)") == "other"
    assert L.classify_license("not licensed for redistribution") == "forbidden"
    assert L.classify_license("") == "unknown"


@pytest.mark.skipif(not os.path.isfile(os.path.join(ART, "LICENSES.md")), reason="art-work not on this box")
def test_real_art_work_prop_licenses():
    recs = L.parse_markdown(open(os.path.join(ART, "LICENSES.md"), encoding="utf-8").read(), ART)
    idx = L.LicenseIndex(recs)
    for a in ("props/cafe/cafe_cup_saucer.glb", "props/hobby/practice_amp.glb",
              "props/gull/gull.glb", "props/quiet/carved_bird.glb"):
        r = idx.lookup(a)
        assert r["allowed"], (a, r)
        assert r["kind"] in ("original", "cc0")
    unknown = idx.lookup("vendor/secret/stolen.glb")
    assert unknown["kind"] == "unknown" and not unknown["allowed"]
    # Character glbs include CMU mocap (not original/CC0), so they must fail even though the mesh is CC0.
    jules = idx.lookup("characters/3d/jules.glb")
    assert not jules["allowed"] and jules["kind"] == "other"


def test_validate_and_export_fail_on_unknown_license(world, assets_dir):
    # a glb that exists but is not listed in LICENSES.md
    os.makedirs(os.path.join(assets_dir, "other"), exist_ok=True)
    open(os.path.join(assets_dir, "other", "stolen.glb"), "wb").write(b"glTF-not-really")
    world.claim("a", "r0_0")
    world.submit("a", place(5, 5, asset="other/stolen.glb", tags=["prop"]))
    snap = world.snapshot(write=False)
    issues = [i for i in V.validate_snapshot(world, snap) if i["rule"] == "asset_license"]
    assert issues and issues[0]["severity"] == "error" and "unknown licensing" in issues[0]["message"]
    with pytest.raises(OpRejected, match="unknown licensing"):
        X.export(snap, world.cfg, os.path.join(assets_dir, "out"))
    # --force-licenses still writes, and reports the issue
    m = X.export(snap, world.cfg, os.path.join(assets_dir, "out_force"), force_licenses=True)
    assert m["license_issues"]


def test_validate_fails_on_disallowed_license(world, assets_dir):
    open(os.path.join(assets_dir, "LICENSES.md"), "w").write(
        "| File / folder | What it is | Source | License |\n"
        "|---|---|---|---|\n"
        "| `props/` | test props | Written for tests | Ours (project) |\n"
        "| `props/crate.glb` | stolen pack | Some store | All rights reserved |\n")
    world.claim("a", "r0_0")
    world.submit("a", place(5, 5))
    issues = [i for i in V.validate_snapshot(world, world.snapshot(write=False)) if i["rule"] == "asset_license"]
    assert issues and "not allowed" in issues[0]["message"]


def test_builtins_are_placeholder_and_allowed(world, tmp_path):
    world.claim("a", "r0_0")
    world.submit("a", place(5, 5, asset="builtin:bench", tags=["bench"]))
    snap = world.snapshot(write=False)
    assert not [i for i in V.validate_snapshot(world, snap) if i["rule"] == "asset_license"]
    rec = L.record_for_export("builtin:bench", L.load_index(world.cfg))
    assert rec["placeholder"] and rec["allowed"] and rec["kind"] == "placeholder"
    m = X.export(snap, world.cfg, str(tmp_path / "out"))
    assets = m["chunks"][0]["manifest"] if False else None
    man = __import__("json").load(open(str(tmp_path / "out/world_build/chunks/r0_0.manifest.json")))
    assert man["assets"][0]["placeholder"] is True


def test_world_json_extra_and_missing_file(world, tmp_path):
    world.cfg.raw.setdefault("licenses", {})["extra"] = {
        "props/crate.glb": {"license": "CC0", "source": "override"}
    }
    # extra is read from cfg.raw at load time
    rec = L.load_index(world.cfg).lookup("props/crate.glb")
    # both original (from LICENSES.md) and CC0 (extra) are allowed
    assert rec["allowed"]
    world.cfg.raw["licenses"]["files"] = ["nope.md"]
    with pytest.raises(BadInput, match="not found"):
        L.load_index(world.cfg)
