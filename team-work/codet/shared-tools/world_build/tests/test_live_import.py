"""wb import-live: player live builds (in-game Build Mode JSON, schema player_build/live/1) -> world_build ops."""
import copy
import glob
import json
import os
import re
import subprocess

import pytest

from world_build import BadInput, init_world
from world_build import export_godot as X
from world_build import live_import as LI
from world_build import model as M
from world_build import validate as V
from world_build.errors import LeaseConflict, OpRejected

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WB = os.path.join(HERE, "wb")
PIECES_JSON = "/workspace/college-hacker-game/tools/player_build_godot/addon/player_build/pieces.json"


def S(piece, pid, pos, rot=0.0, **kw):
    spec = M.STRUCTURE_PIECES["builtin:build_" + piece]
    d = {"id": pid, "category": "structures", "piece": piece, "pos": list(pos), "rot_y": rot,
         "footprint": list(spec["footprint"]), "height": spec["height"], "solid": True, "by": "player",
         "wb_asset": "builtin:build_" + piece}
    d.update(kw)
    return d


def P(cid, pid, pos, rot=0.0, **kw):
    d = {"id": pid, "category": "props", "piece": cid, "catalog_id": cid, "pos": list(pos), "rot_y": rot,
         "glb_path": f"props/{cid}.glb", "wb_builtin": "builtin:crate", "solid": True, "by": "player"}
    d.update(kw)
    return d


def live(pieces, bid="Test Build 01"):
    return {"schema": LI.SCHEMA, "build_id": bid, "slot": "t", "author": "player", "count": len(pieces),
            "grid": {"cell": 4.0, "level": 4.0, "thickness": 0.2, "origin": [0, 0, 0]}, "pieces": pieces}


def tower():
    """Floor + ramp + walled room in r0_0 (regions are 16 m; cells on the 4 m grid)."""
    return [S("floor", "p0001", (6, -0.2, 6)), S("ramp", "p0002", (6, 0, 6)),
            S("floor", "p0003", (6, 3.8, 2), ), S("wall", "p0004", (4.1, 0, 2), 90.0),
            S("wall", "p0005", (7.9, 0, 2), 270.0), S("doorway", "p0006", (6, 0, 0.1), 0.0),
            S("roof", "p0007", (6, 7.8, 2))]


def write(tmp_path, data, name="live.json"):
    p = tmp_path / name
    p.write_text(json.dumps(data))
    return str(p)


@pytest.fixture
def lw(tmp_path, assets_dir):
    """2x2 regions of 16 m from (0,0); assets_dir has props/crate.glb + props/lamp.glb (original)."""
    return init_world(str(tmp_path / "lw"), name="live", cols=2, rows=2, region_size=16.0, seam_width=3.0,
                      min_clearance=0.5, npc_per_region=4, npc_total=6, asset_root=assets_dir, seam_ttl=30)


def ents(w, tag):
    out = {}
    for rid in w.cfg.region_ids():
        for e in w.region_state(rid)["entities"].values():
            if f"live:{tag}" in (e.get("tags") or []):
                out[e["id"]] = dict(e, region=rid)
    return out


def errors(w, catalog=None):
    snap = w.snapshot(name=None, write=False, force=True)
    return [i for i in V.validate_snapshot(w, snap, catalog=catalog) if i["severity"] == "error"]


# ------------------------------------------------------------------ parsing / validation

@pytest.mark.parametrize("mut,msg", [
    (lambda d: d.update(schema="player_build/live/0"), "schema"),
    (lambda d: d.update(build_id=""), "build_id"),
    (lambda d: d.update(pieces={}), "pieces must be a list"),
    (lambda d: d["pieces"].append(copy.deepcopy(d["pieces"][0])), "duplicate piece id"),
    (lambda d: d["pieces"][0].update(id="bad id!"), "id must be"),
    (lambda d: d["pieces"][0].update(category="vehicles"), "category"),
    (lambda d: d["pieces"][0].update(piece="dragon", wb_asset=None), "unknown structure"),
    (lambda d: d["pieces"][0].update(pos=[1, 2]), "pos"),
    (lambda d: d["pieces"][0].update(pos=[1, float("nan"), 2]), "finite"),
    (lambda d: d["pieces"][0].update(rot_y="north"), "rot_y"),
    (lambda d: d["pieces"][0].update(footprint=[4.0, 3.0]), "drifted"),
    (lambda d: d["pieces"][0].update(height=1.0), "drifted"),
    (lambda d: d["pieces"].append(P("crate", "p9", (2, 0, 2), wb_builtin="builtin:build_wall")), "placeholder builtin"),
    (lambda d: d["pieces"].append(P("crate", "p9", (2, 0, 2), solid="yes")), "solid"),
])
def test_parse_rejects_bad_files(mut, msg):
    d = live(tower())
    mut(d)
    with pytest.raises(BadInput, match=msg):
        LI.parse_live(d)


def test_load_live_missing_and_broken_json(tmp_path):
    with pytest.raises(BadInput, match="not found"):
        LI.load_live(str(tmp_path / "nope.json"))
    bad = tmp_path / "bad.json"
    bad.write_text("{nope")
    with pytest.raises(BadInput, match="not valid JSON"):
        LI.load_live(str(bad))


def test_parse_normalises_rotation_and_tag():
    d = LI.parse_live(live([S("wall", "p1", (4.1, 0, 2), -90.0)], bid="Verify 2026-12-09 #1"))
    assert d["pieces"][0]["rot_y"] == 270.0
    assert re.fullmatch(r"[a-z0-9_\-]+", d["build_tag"]) and d["build_tag"].startswith("verify-2026-12-09")


# ------------------------------------------------------------------ import / sync

def test_import_places_everything_with_ids_tags_and_exact_pose(lw, tmp_path):
    f = write(tmp_path, live(tower()))
    r = LI.import_live(lw, f)
    assert r["ok"] and r["placed"] == 7 and r["removed"] == 0 and r["to_place"] == 7
    got = ents(lw, "test-build-01")
    assert set(got) == {f"lb.test-build-01.p000{i}" for i in range(1, 8)}
    e = got["lb.test-build-01.p0004"]
    assert e["asset"] == "builtin:build_wall" and e["rot_y"] == 90.0 and e["pos"] == [4.1, 0, 2]
    for t in ("live_build", "live:test-build-01", "joint:test-build-01", "abs_y", "piece:wall", "by:player"):
        assert t in e["tags"]
    assert errors(lw) == []
    assert not [lz for lz in lw.leases.list() if lz["agent"] == "player" and lz.get("live")], "leases released"


def test_reimport_is_a_no_op(lw, tmp_path):
    f = write(tmp_path, live(tower()))
    LI.import_live(lw, f)
    heads = {rid: len(lw.records(rid)) for rid in lw.cfg.region_ids()}
    r = LI.import_live(lw, f)
    assert r["unchanged"] == 7 and r["to_place"] == 0 and r["to_remove"] == 0 and r["regions"] == {}
    assert heads == {rid: len(lw.records(rid)) for rid in lw.cfg.region_ids()}


def test_moved_piece_is_replaced_and_deleted_piece_synced_out(lw, tmp_path):
    LI.import_live(lw, write(tmp_path, live(tower())))
    pcs = tower()
    pcs[1] = S("ramp", "p0002", (6, 0, 6), 90.0)  # ramp turned
    del pcs[6]                                    # roof deleted in game
    pcs[3]["pos"] = [0.1, 0, 10.0]                # west wall moved to an empty cell
    r = LI.import_live(lw, write(tmp_path, live(pcs), "v2.json"))
    assert r["removed"] == 3 and r["placed"] == 2 and r["unchanged"] == 4
    got = ents(lw, "test-build-01")
    assert "lb.test-build-01.p0007" not in got
    assert got["lb.test-build-01.p0002"]["rot_y"] == 90.0 and got["lb.test-build-01.p0004"]["pos"] == [0.1, 0, 10.0]
    assert LI.import_live(lw, write(tmp_path, live(pcs), "v2.json"))["to_place"] == 0


def test_no_sync_keeps_world_pieces_missing_from_the_file(lw, tmp_path):
    LI.import_live(lw, write(tmp_path, live(tower())))
    r = LI.import_live(lw, write(tmp_path, live(tower()[:2]), "short.json"), sync=False)
    assert r["to_remove"] == 0 and len(ents(lw, "test-build-01")) == 7
    r = LI.import_live(lw, write(tmp_path, live(tower()[:2]), "short.json"))
    assert r["removed"] == 5 and len(ents(lw, "test-build-01")) == 2


def test_two_builds_coexist(lw, tmp_path):
    LI.import_live(lw, write(tmp_path, live(tower(), bid="alpha")))
    other = [S("floor", "p0001", (26, -0.2, 26))]
    LI.import_live(lw, write(tmp_path, live(other, bid="beta"), "b.json"))
    assert len(ents(lw, "alpha")) == 7 and len(ents(lw, "beta")) == 1
    r = LI.import_live(lw, write(tmp_path, live(other, bid="beta"), "b.json"))
    assert r["unchanged"] == 1 and len(ents(lw, "alpha")) == 7, "a build's sync never touches another build"


def test_dry_run_writes_nothing(lw, tmp_path):
    r = LI.import_live(lw, write(tmp_path, live(tower())), dry_run=True)
    assert r["dry_run"] and r["to_place"] == 7 and "plan" in r
    assert ents(lw, "test-build-01") == {} and all(not lw.records(rid) for rid in lw.cfg.region_ids())


def test_backups_written_before_changing_a_non_empty_log(lw, tmp_path):
    LI.import_live(lw, write(tmp_path, live(tower())))
    pcs = tower()[:-1]
    r = LI.import_live(lw, write(tmp_path, live(pcs), "v2.json"))
    assert r["backups"] and all(re.search(r"ops\.jsonl\.bak-\d{4}-\d\d-\d\d-live-\d{6}", b) for b in r["backups"])
    for b in r["backups"]:
        assert os.path.getsize(b) > 0
    r2 = LI.import_live(lw, write(tmp_path, live(tower()), "v3.json"), backup=False)
    assert r2["backups"] == []


# ------------------------------------------------------------------ region borders / grid fit

def test_joint_pieces_may_touch_across_a_region_border(lw, tmp_path):
    pcs = [S("floor", "p0001", (14, -0.2, 6)), S("floor", "p0002", (18, -0.2, 6))]   # share the x=16 border
    r = LI.import_live(lw, write(tmp_path, live(pcs)))
    assert r["placed"] == 2 and set(r["regions"]) == {"r0_0", "r1_0"}
    assert errors(lw) == []


def test_unjointed_entities_touching_across_the_border_are_still_flagged(lw, tmp_path):
    lw.claim("alice", "r0_0")
    lw.claim("alice", "r1_0")
    lw.submit("alice", [{"type": "place", "asset": "builtin:build_floor", "pos": [14, -0.2, 6]}], region="r0_0")
    with pytest.raises(OpRejected, match="min clearance across borders"):
        lw.submit("alice", [{"type": "place", "asset": "builtin:build_floor", "pos": [18, -0.2, 6]}], region="r1_0")


def test_piece_crossing_a_border_or_outside_is_refused_or_skipped(lw, tmp_path):
    pcs = tower() + [S("platform", "p0100", (16, 3.75, 10)), S("floor", "p0101", (-10, -0.2, 2))]
    f = write(tmp_path, live(pcs))
    with pytest.raises(BadInput, match="skip-outside"):
        LI.import_live(lw, f)
    assert ents(lw, "test-build-01") == {}
    r = LI.import_live(lw, f, skip_outside=True)
    assert r["placed"] == 7 and {s["id"] for s in r["skipped"]} == {"p0100", "p0101"}


def test_lease_conflict_writes_nothing(lw, tmp_path):
    lw.claim("alice", "r0_0")
    with pytest.raises(LeaseConflict):
        LI.import_live(lw, write(tmp_path, live(tower())))
    assert ents(lw, "test-build-01") == {}
    assert not [lz for lz in lw.leases.list() if lz["agent"] == "player" and lz.get("live")]


def test_agent_already_holding_the_region_keeps_its_lease(lw, tmp_path):
    lw.claim("player", "r0_0")
    LI.import_live(lw, write(tmp_path, live(tower())))
    assert any(lz["key"] == "region:r0_0" and lz["agent"] == "player" and lz.get("live") for lz in lw.leases.list())


# ------------------------------------------------------------------ props

def test_prop_modes(lw, tmp_path):
    pcs = [P("crate", "p0001", (10, 0, 10), footprint=[1.0, 1.0], height=1.0),
           P("bigtree", "p0002", (12, 0, 12), wb_builtin="builtin:tree")]
    f = write(tmp_path, live(pcs))
    LI.import_live(lw, f)                                  # auto: crate.glb exists under asset_root, bigtree doesn't
    got = ents(lw, "test-build-01")
    assert got["lb.test-build-01.p0001"]["asset"] == "props/crate.glb"
    assert got["lb.test-build-01.p0002"]["asset"] == "builtin:tree"
    LI.import_live(lw, f, prop_mode="builtin")              # builtin: placeholders, pose-changed asset -> replaced
    got = ents(lw, "test-build-01")
    assert got["lb.test-build-01.p0001"]["asset"] == "builtin:crate"
    with pytest.raises(BadInput, match="prop mode"):
        LI.import_live(lw, f, prop_mode="magic")


def test_non_solid_prop_stays_non_solid(lw, tmp_path):
    LI.import_live(lw, write(tmp_path, live([P("fern", "p0001", (10, 0, 10), wb_builtin="builtin:planter", solid=False)])))
    assert ents(lw, "test-build-01")["lb.test-build-01.p0001"]["solid"] is False


# ------------------------------------------------------------------ export

def test_export_structures_get_meshes_and_static_body_collision(lw, tmp_path):
    LI.import_live(lw, write(tmp_path, live(tower())))
    snap = lw.snapshot(name="s", force=True)
    out = str(tmp_path / "exp")
    X.export(snap, lw.cfg, out, formats=["chunks", "combined"], with_loader=True)
    chunk = open(os.path.join(out, "world_build", "chunks", "r0_0.tscn")).read()
    for i in range(1, 8):
        name = f"lb_test-build-01_p000{i}"
        assert f'[node name="{name}" type="Node3D"' in chunk
        assert f'[node name="Body" type="StaticBody3D" parent="Entities/{name}"]' in chunk
        assert f'parent="Entities/{name}/Body"]' in chunk
    assert chunk.count("metadata/wb_structure = true") == 7
    assert "PrismMesh" in chunk and "ConvexPolygonShape3D" in chunk, "ramp + roof wedges"
    combined = glob.glob(os.path.join(out, "world_build", "*.tscn"))
    assert combined and "StaticBody3D" in open(combined[0]).read()
    loader = open(os.path.join(out, "world_build", "world_loader.gd")).read() if os.path.exists(
        os.path.join(out, "world_build", "world_loader.gd")) else "".join(open(p).read() for p in glob.glob(os.path.join(out, "world_build", "*.gd")))
    assert "_structure" in loader


def test_many_identical_walls_are_never_multimeshed(lw, tmp_path):
    walls = [S("wall", f"w{i:02d}", (0.1 + 4 * (i % 3), 0, 2 + 4 * (i // 3)), 90.0) for i in range(9)]
    LI.import_live(lw, write(tmp_path, live(walls)))
    snap = lw.snapshot(name="s", force=True)
    out = str(tmp_path / "exp")
    X.export(snap, lw.cfg, out, multimesh_threshold=2)
    chunk = open(os.path.join(out, "world_build", "chunks", "r0_0.tscn")).read()
    assert chunk.count('type="StaticBody3D"') == 9 and "MultiMeshInstance3D" not in chunk


# ------------------------------------------------------------------ game <-> world_build agreement

@pytest.mark.skipif(not os.path.exists(PIECES_JSON), reason="game repo not on this machine")
def test_game_pieces_json_matches_world_build_structures():
    pj = json.load(open(PIECES_JSON))
    assert pj["grid"]["cell"] == M.STRUCTURE_GRID["cell"] and pj["grid"]["level"] == M.STRUCTURE_GRID["level"]
    game = {s["wb_asset"]: s for s in pj["structures"]}
    assert set(game) == set(M.STRUCTURE_PIECES)
    for k, spec in M.STRUCTURE_PIECES.items():
        assert game[k]["footprint"] == pytest.approx(spec["footprint"]) and game[k]["height"] == pytest.approx(spec["height"])
        assert len(game[k]["parts"]) == len(spec["parts"])


def test_structure_builtins_are_solid_and_flagged():
    for k, spec in M.STRUCTURE_PIECES.items():
        assert k in M.BUILTIN_ASSETS and M.is_structure(k) and spec["collide"] and spec["parts"]
    assert not M.is_structure("builtin:crate")


# ------------------------------------------------------------------ CLI

def wb(world, *args, agent="player", check=None):
    env = dict(os.environ, WB_WORLD=world, WB_AGENT=agent)
    p = subprocess.run([WB, *args], capture_output=True, text=True, env=env, timeout=60)
    if check is not None:
        assert p.returncode == check, (p.returncode, p.stdout, p.stderr)
    return p


def test_cli_import_live_round_trip(tmp_path, assets_dir):
    w = str(tmp_path / "cw")
    wb(w, "init", "--name", "cli", "--cols", "2", "--rows", "2", "--region-size", "16", "--asset-root", assets_dir, check=0)
    f = write(tmp_path, live(tower()))
    dry = json.loads(wb(w, "import-live", f, "--dry-run", "--json", check=0).stdout)
    assert dry["to_place"] == 7
    r = json.loads(wb(w, "import-live", f, "--json", check=0).stdout)
    assert r["placed"] == 7
    r2 = json.loads(wb(w, "import-live", f, "--json", check=0).stdout)
    assert r2["unchanged"] == 7 and r2["to_place"] == 0
    assert "import-live" in wb(w, "--help").stdout or wb(w, "import-live", "--help", check=0).returncode == 0
    wb(w, "validate", check=0)
    wb(w, "export", "--out", str(tmp_path / "e"), check=0)
    assert "StaticBody3D" in open(tmp_path / "e" / "world_build" / "chunks" / "r0_0.tscn").read()


def test_cli_errors_and_lease_conflict_exit_codes(tmp_path, assets_dir):
    w = str(tmp_path / "cw")
    wb(w, "init", "--name", "cli", "--cols", "2", "--rows", "2", "--region-size", "16", "--asset-root", assets_dir, check=0)
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"schema": "nope"}))
    assert wb(w, "import-live", str(bad)).returncode == 2
    wb(w, "claim", "r0_0", agent="alice", check=0)
    assert wb(w, "import-live", write(tmp_path, live(tower()))).returncode == 3
    assert wb(w, "import-live", write(tmp_path, live(tower())), "--agent", "alice", check=0).returncode == 0
