"""Heightmap Y-sampling: .r16 bilinear lookups, flat town pad, sloped hillside, export snapping."""
import json
import math
import os
import struct

import pytest

from world_build import BadInput
from world_build import catalog as CAT
from world_build import export_godot as X
from world_build import terrain as T
from conftest import place

KIT = "/workspace/college-hacker-game/studio/handoff/codet/world_graphics_kit"

# A 9 x 5 synthetic grid, 10 m spacing: x -40..40, z -20..20, elevation 0..200 m.
W, H, SP = 9, 5, 10.0
MIN_Y, MAX_Y = 0.0, 200.0


def make_meta(**kw):
    m = {"width": W, "height": H, "min_x": -40.0, "max_x": 40.0, "min_z": -20.0, "max_z": 20.0, "spacing_m": SP,
         "min_elevation_m": MIN_Y, "max_elevation_m": MAX_Y,
         "town_pad": {"centre_xz": [-20.0, 0.0], "half_extent_xz": [20.0, 20.0], "y": 0.0}}
    m.update(kw)
    return m


def raw_for(fn):
    """u16 LE grid from a height function (metres) of (x, z)."""
    vals = []
    for r in range(H):
        for c in range(W):
            y = fn(-40.0 + c * SP, -20.0 + r * SP)
            vals.append(round((y - MIN_Y) / (MAX_Y - MIN_Y) * 65535))
    return struct.pack("<%dH" % len(vals), *vals)


def ramp(x, z):
    """Flat (y=0) for x <= 0 (the pad covers x -40..0), then climbs east of x = 0: 2 m/m, plus 0.02 m/m per metre of z+20."""
    return max(0.0, x) * (2.0 + (z + 20.0) * 0.02)


@pytest.fixture
def hm_files(tmp_path):
    d = tmp_path / "terrain"
    d.mkdir()
    (d / "hm.r16").write_bytes(raw_for(ramp))
    (d / "heightmap_meta.json").write_text(json.dumps(make_meta()))
    return d


@pytest.fixture
def hm(hm_files):
    return T.Heightmap.load(str(hm_files / "hm.r16"))


def q(y):
    """What a 16-bit store does to y."""
    return round((y - MIN_Y) / (MAX_Y - MIN_Y) * 65535) / 65535 * (MAX_Y - MIN_Y) + MIN_Y


def test_autodetects_meta_beside_the_r16_and_explicit_meta(hm_files, tmp_path):
    a = T.Heightmap.load(str(hm_files / "hm.r16"))
    other = tmp_path / "elsewhere.json"
    other.write_text(json.dumps(make_meta()))
    (hm_files / "heightmap_meta.json").unlink()
    b = T.Heightmap.load(str(hm_files / "hm.r16"), str(other))
    assert a.describe()["grid"] == b.describe()["grid"] == [W, H]
    with pytest.raises(BadInput, match="heightmap-meta"):
        T.Heightmap.load(str(hm_files / "hm.r16"))                           # no meta anywhere


def test_samples_exactly_at_grid_points(hm):
    for (x, z) in [(10.0, -20.0), (40.0, 20.0), (20.0, 0.0), (30.0, 10.0)]:
        assert hm.height_at(x, z) == pytest.approx(q(ramp(x, z)), abs=1e-9)


def test_bilinear_interpolation_between_grid_points(hm):
    # centre of the cell x 10..20, z 0..10: average of the four corners
    corners = [q(ramp(10, 0)), q(ramp(20, 0)), q(ramp(10, 10)), q(ramp(20, 10))]
    assert hm.height_at(15.0, 5.0) == pytest.approx(sum(corners) / 4, abs=1e-9)
    # along an edge it is linear in x
    assert hm.height_at(12.5, 0.0) == pytest.approx(q(ramp(10, 0)) * 0.75 + q(ramp(20, 0)) * 0.25, abs=1e-9)
    # a general point equals manual bilinear
    x, z = 23.0, -7.0
    tx, tz = 0.3, 0.3
    a = q(ramp(20, -10)) * (1 - tx) + q(ramp(30, -10)) * tx
    b = q(ramp(20, 0)) * (1 - tx) + q(ramp(30, 0)) * tx
    assert hm.height_at(x, z) == pytest.approx(a * (1 - tz) + b * tz, abs=1e-9)


def test_sloped_hillside_points_follow_the_slope(hm):
    ys = [hm.height_at(x, 0.0) for x in (5.0, 10.0, 15.0, 20.0, 25.0)]
    assert ys == sorted(ys) and ys[-1] - ys[0] == pytest.approx(20.0 * 2.4, abs=0.05)   # 2.4 m per metre at z = 0
    assert hm.height_at(30.0, 0.0) == pytest.approx(30.0 * 2.4, abs=0.05)
    assert hm.height_at(30.0, 20.0) - hm.height_at(30.0, -20.0) == pytest.approx(30.0 * 0.02 * 40, abs=0.05)


def test_flat_town_pad_is_exactly_zero_not_quantisation_noise(tmp_path):
    # offset the whole map so y=0 is NOT representable exactly: min -25.667 like the real kit
    d = tmp_path / "t"
    d.mkdir()
    lo, hi = -25.66546201845614, 247.63342868982383
    v0 = round((0 - lo) / (hi - lo) * 65535)
    (d / "a.r16").write_bytes(struct.pack("<%dH" % (W * H), *([v0] * (W * H))))
    m = make_meta(min_elevation_m=lo, max_elevation_m=hi)
    (d / "heightmap_meta.json").write_text(json.dumps(m))
    h = T.Heightmap.load(str(d / "a.r16"))
    raw = h.raw_height_at(-20.0, 0.0)
    assert raw != 0.0 and abs(raw) < 0.003                       # the 16-bit store leaves a few mm of noise
    for p in [(-20.0, 0.0), (-39.9, -19.9), (-0.1, 19.9), (-33.3, 7.7)]:
        assert h.height_at(*p) == 0.0                            # exactly 0 on the pad
    assert h.in_pad(-20, 0) and not h.in_pad(5, 0)


def test_pad_tolerance_lets_real_terrain_deviation_through(tmp_path):
    """On the pad rectangle the ground is the true bilinear height where it leaves the pad plane (road ramp)."""
    d = tmp_path / "t"
    d.mkdir()
    # a 3 m deep gully at z=+20 edge inside the pad rectangle
    (d / "a.r16").write_bytes(raw_for(lambda x, z: 3.0 if (x <= 0 and z >= 15) else 0.0))
    (d / "heightmap_meta.json").write_text(json.dumps(make_meta()))
    h = T.Heightmap.load(str(d / "a.r16"))
    assert h.height_at(-20.0, 0.0) == 0.0
    assert h.height_at(-20.0, 20.0) == pytest.approx(3.0, abs=0.01)    # inside the pad rect but not flat
    assert 0.0 < h.height_at(-20.0, 17.0) < 3.0


def test_outside_bounds_clamps_to_the_edge_counts_and_strict_raises(hm):
    assert hm.oob_count == 0
    edge = hm.height_at(40.0, 0.0)
    assert hm.height_at(500.0, 0.0) == pytest.approx(edge)
    assert hm.height_at(40.0, -9999.0) == pytest.approx(hm.height_at(40.0, -20.0))
    assert hm.oob_count == 2
    with pytest.raises(BadInput, match="outside the heightmap"):
        hm.height_at(41.0, 0.0, strict=True)
    with pytest.raises(BadInput):
        hm.height_at(float("nan"), 0.0)


def test_far_edges_do_not_index_out_of_range(hm):
    for p in [(40.0, 20.0), (-40.0, -20.0), (40.0, -20.0), (-40.0, 20.0)]:
        assert math.isfinite(hm.height_at(*p))


@pytest.mark.parametrize("mut,msg", [
    (lambda m: m.update(width=1), "width/height"),
    (lambda m: m.update(width=9.5), "width/height"),
    (lambda m: m.pop("min_x"), "min_x"),
    (lambda m: m.update(max_x=-50.0), "bounds"),
    (lambda m: m.update(min_elevation_m=300.0), "below"),
    (lambda m: m.update(spacing_m=3.0), "spacing"),
    (lambda m: m.update(min_y_typo=1, min_elevation_m="x"), "finite number"),
    (lambda m: m.update(town_pad={"centre_xz": [0, 0]}), "town_pad"),
    (lambda m: m.update(town_pad={"centre_xz": [0, 0], "half_extent_xz": [-1, 5]}), "town_pad"),
])
def test_bad_meta_is_rejected(hm_files, mut, msg):
    m = make_meta()
    mut(m)
    (hm_files / "heightmap_meta.json").write_text(json.dumps(m))
    with pytest.raises(BadInput, match=msg):
        T.Heightmap.load(str(hm_files / "hm.r16"))


def test_bad_files_are_rejected(hm_files, tmp_path):
    (hm_files / "short.r16").write_bytes(b"\x00" * 10)
    with pytest.raises(BadInput, match="must be"):
        T.Heightmap.load(str(hm_files / "short.r16"))
    with pytest.raises(BadInput, match="not found"):
        T.Heightmap.load(str(tmp_path / "missing.r16"))
    (hm_files / "heightmap_meta.json").write_text("{nope")
    with pytest.raises(BadInput, match="not valid JSON"):
        T.Heightmap.load(str(hm_files / "hm.r16"))


def test_nested_meta_layout_is_accepted(tmp_path):
    d = tmp_path / "n"
    d.mkdir()
    (d / "a.r16").write_bytes(raw_for(ramp))
    nested = {"x": [-40.0, 40.0], "z": [-20.0, 20.0], "y": [MIN_Y, MAX_Y], "size": [W, H]}
    (d / "heightmap_meta.json").write_text(json.dumps(nested))
    h = T.Heightmap.load(str(d / "a.r16"))
    assert h.height_at(20.0, 0.0) == pytest.approx(q(ramp(20, 0)))


def test_little_endian_byte_order(tmp_path):
    d = tmp_path / "e"
    d.mkdir()
    vals = [0x0100] * (W * H)                      # LE bytes 00 01 -> 256; a big-endian reader would see 1
    (d / "a.r16").write_bytes(struct.pack("<%dH" % (W * H), *vals))
    (d / "heightmap_meta.json").write_text(json.dumps(make_meta(town_pad=None)))
    h = T.Heightmap.load(str(d / "a.r16"))
    assert h.height_at(0.0, 0.0) == pytest.approx(256 / 65535 * 200.0)


# ---- the real kit's heightmap (skipped when the kit is not on this box) ----------------------------------

@pytest.mark.skipif(not os.path.isfile(os.path.join(KIT, "terrain", "valley_heightmap.r16")), reason="kit not on this box")
def test_real_kit_heightmap():
    h = T.Heightmap.load(os.path.join(KIT, "terrain", "valley_heightmap.r16"))
    assert h.describe()["grid"] == [1025, 1025] and h.describe()["spacing_m"] == 2.0
    for p in [(60.0, 40.0), (0.0, 0.0), (120.0, 80.0), (-100.0, 100.0)]:
        assert h.height_at(*p) == 0.0                                    # the flat town pad
    assert h.height_at(-414.0, 802.0) == pytest.approx(79.5, abs=0.3)    # overlook clearing, 79.5 m up
    assert h.height_at(-176.68, 123.82) < -2.0                           # creek gully at the bridge
    assert h.raw_height_at(-958.0, -1026.0) == h.height_at(-958.0, -1026.0)  # NW corner sample, outside the pad


# ---- export integration -------------------------------------------------------------------------------

@pytest.fixture
def slope_world(tmp_path, hm_files, slope_assets):
    from world_build import init_world
    # 2 x 1 regions of 40 m starting at x=-40: r0_0 is the flat pad (-40..0), r1_0 the hillside (0..40)
    w = init_world(str(tmp_path / "sw"), name="sw", cols=2, rows=1, region_size=40.0, origin=(-40.0, -20.0),
                   seam_width=2.0, npc_per_region=4, npc_total=6, asset_root=str(tmp_path / "a"),
                   assets={"props/crate.glb": {"footprint": [1.0, 1.0], "height": 1.0}})
    return w


@pytest.fixture
def slope_assets(tmp_path):
    a = tmp_path / "a" / "props"
    a.mkdir(parents=True)
    (a / "crate.glb").write_bytes(b"glTF")
    (tmp_path / "a" / "LICENSES.md").write_text("| File / folder | What it is | Source | License |\n|---|---|---|---|\n"
                                                "| `props/` | t | t | Ours (project) |\n")


def _snap(w):
    w.claim("a", "r0_0")
    w.claim("a", "r1_0")
    w.submit("a", [place(-30, -10, id="pad.crate"), place(-20, 0, id="pad.lamp", asset="builtin:lamp"),
                   {"type": "spawn_npc", "id": "npc.pad", "archetype": "student", "pos": [-25, 0, 5], "count": 1},
                   {"type": "add_path", "id": "p.pad", "kind": "footpath", "width": 1.5, "points": [[-35, 10], [-10, 10]]}],
             region="r0_0")
    w.submit("a", [place(15, 0, id="hill.crate"), place(25, 5, id="hill.high", pos=[25, 1.5, 5]),
                   place(30, 10, id="hill.bridge", tags=["abs_y"], pos=[30, 33.0, 10]),
                   {"type": "spawn_npc", "id": "npc.hill", "archetype": "student", "pos": [20, 0, -10], "count": 1},
                   {"type": "add_path", "id": "p.hill", "kind": "footpath", "width": 1.5, "points": [[5, 0], [15, 0], [35, 0]]}],
             region="r1_0")
    return w.snapshot(name="s", force=True)


def test_export_snaps_entities_npcs_and_paths(slope_world, slope_assets, hm, tmp_path):
    snap = _snap(slope_world)
    m = X.export(snap, slope_world.cfg, str(tmp_path / "o"), heightmap=hm, formats=["chunks", "loader"])
    data = json.loads((tmp_path / "o" / "world_build" / "sw.world.json").read_text())
    ent = {e["id"]: e for e in data["entities"]}
    npc = {n["id"]: n for n in data["npcs"]}
    # flat pad stays at exactly y = 0
    assert ent["pad.crate"]["pos"][1] == 0.0 and ent["pad.lamp"]["pos"][1] == 0.0 and npc["npc.pad"]["pos"][1] == 0.0
    # hillside: ground + explicit y offset
    assert ent["hill.crate"]["pos"][1] == pytest.approx(hm.height_at(15, 0), abs=1e-9) and ent["hill.crate"]["pos"][1] > 30
    assert ent["hill.high"]["pos"][1] == pytest.approx(hm.height_at(25, 5) + 1.5, abs=1e-9)
    assert ent["hill.high"]["y_offset"] == 1.5 and ent["hill.high"]["ground_y"] == pytest.approx(hm.height_at(25, 5))
    assert npc["npc.hill"]["pos"][1] == pytest.approx(hm.height_at(20, -10), abs=1e-9)
    # abs_y: world-space y kept as placed
    assert ent["hill.bridge"]["pos"][1] == 33.0 and ent["hill.bridge"]["ground_y"] == pytest.approx(hm.height_at(30, 10))
    # paths carry a ground y per point
    ph = {p["id"]: p for p in data["paths"]}
    assert ph["p.pad"]["points_y"] == [0.0, 0.0]
    assert ph["p.hill"]["points_y"] == pytest.approx([hm.height_at(x, 0) for x in (5, 15, 35)])
    # manifest facts
    hmm = m["heightmap"]
    assert hmm["snapped"] == {"entities": 5, "npcs": 2, "path_points": 5} and hmm["strict"] is False
    assert hmm["y_range"][0] == 0.0 and hmm["y_range"][1] > 30
    side = json.loads((tmp_path / "o" / "world_build" / "chunks" / "r1_0.manifest.json").read_text())
    assert side["terrain"]["snapped"] == {"entities": 3, "npcs": 1, "path_points": 3}
    assert side["terrain"]["entity_y_range"][1] == pytest.approx(hm.height_at(25, 5) + 1.5)
    assert side["terrain"]["entity_y_range"][0] == 33.0      # the abs_y bridge is the lowest


def test_chunk_tscn_has_snapped_transforms_and_pitched_path_segments(slope_world, slope_assets, hm, tmp_path):
    snap = _snap(slope_world)
    X.export(snap, slope_world.cfg, str(tmp_path / "o"), heightmap=hm)
    pad = (tmp_path / "o" / "world_build" / "chunks" / "r0_0.tscn").read_text()
    hill = (tmp_path / "o" / "world_build" / "chunks" / "r1_0.tscn").read_text()
    y = hm.height_at(15, 0)
    n = hill.split('[node name="hill_crate"')[1].split("[node")[0]
    assert f"Transform3D(1, 0, 0, 0, 1, 0, 0, 0, 1, 15, {X._f(y)}, 0)" in n and f"metadata/wb_ground_y = {X._f(y)}" in n
    # pad curve points use y = 0.05; hill curve points ride the terrain
    assert "0, 0, 0, 0, 0, 0, -35, 0.05, 10" in pad
    assert f"0, 0, 0, 0, 0, 0, 15, {X._f(0.05 + y)}, 0" in hill
    # a sloped segment is a pitched box: its basis x axis has a y component and the box is longer than the run
    seg = hill.split('[node name="seg0" type="MeshInstance3D" parent="Paths/p_hill"]')[1].split("[node")[0]
    vals = [float(v) for v in seg.split("transform = Transform3D(")[1].split(")")[0].split(",")]
    assert vals[3] > 0.5                                                   # xy: x axis climbs
    run, rise = 10.0, hm.height_at(15, 0) - hm.height_at(5, 0)
    sub = hill.split('size = Vector3(')
    lengths = [float(s.split(",")[0]) for s in sub[1:] if s.split(",")[1].strip() == "0.04"]
    assert any(abs(L - math.hypot(run, rise)) < 1e-3 for L in lengths)
    basis = vals[:9]
    xax, yax, zax = (basis[0], basis[3], basis[6]), (basis[1], basis[4], basis[7]), (basis[2], basis[5], basis[8])
    for v in (xax, yax, zax):
        assert math.isclose(sum(c * c for c in v), 1.0, rel_tol=1e-4)
    assert abs(sum(a * b for a, b in zip(xax, yax))) < 1e-4 and abs(sum(a * b for a, b in zip(xax, zax))) < 1e-4


def test_npc_markers_in_chunk_are_on_the_ground(slope_world, slope_assets, hm, tmp_path):
    snap = _snap(slope_world)
    X.export(snap, slope_world.cfg, str(tmp_path / "o"), heightmap=hm)
    hill = (tmp_path / "o" / "world_build" / "chunks" / "r1_0.tscn").read_text()
    n = hill.split('[node name="npc_hill"')[1].split("[node")[0]
    assert f", 20, {X._f(hm.height_at(20, -10))}, -10)" in n


def test_strict_mode_and_out_of_bounds_count(slope_world, slope_assets, hm, tmp_path):
    slope_world.claim("a", "r1_0")
    slope_world.submit("a", [place(35, 0, id="edge")])
    snap = slope_world.snapshot(name="s9", force=True)
    # the world extends to x=40, the heightmap too: fine. Shrink the heightmap view to force an OOB sample.
    meta = make_meta(max_x=30.0, width=8)
    small = T.Heightmap(hm.path, meta, data=struct.pack("<%dH" % (8 * H), *([1000] * (8 * H))))
    m = X.export(snap, slope_world.cfg, str(tmp_path / "o"), heightmap=small)
    assert m["heightmap"]["out_of_bounds_samples"] >= 1
    with pytest.raises(BadInput, match="outside the heightmap"):
        X.export(snap, slope_world.cfg, str(tmp_path / "o2"), heightmap=small, heightmap_strict=True)


def test_catalog_and_heightmap_together_put_props_on_the_hill(slope_world, hm, tmp_path):
    kit = tmp_path / "kit"
    (kit / "props").mkdir(parents=True)
    (kit / "props" / "fir.glb").write_bytes(b"glTF")
    (kit / "prop_catalog.json").write_text(json.dumps({"kit": "K", "props": [
        {"id": "fir", "glb_path": "props/fir.glb", "license": "CC0", "visibility_range": 200, "visibility_range_margin": 20,
         "multimesh": True, "replaces": "builtin:tree"}]}))
    cat = CAT.Catalog.load(str(kit / "prop_catalog.json"))
    slope_world.claim("a", "r1_0")
    slope_world.submit("a", [place(5 + 3 * i, 5, asset="builtin:tree", id=f"t{i}", tags=["tree"]) for i in range(8)])
    snap = slope_world.snapshot(name="s7", force=True)
    m = X.export(snap, slope_world.cfg, str(tmp_path / "o"), catalog=cat, heightmap=hm,
                 multimesh_threshold=4, formats=["chunks", "loader"])
    side = json.loads((tmp_path / "o" / "world_build" / "chunks" / "r1_0.manifest.json").read_text())
    assert side["multimeshes"][0]["asset"] == "kit:fir" and side["multimeshes"][0]["count"] == 8
    tscn = (tmp_path / "o" / "world_build" / "chunks" / "r1_0.tscn").read_text()
    buf = tscn.split("buffer = PackedFloat32Array(")[1].split(")")[0].split(",")
    ys = [float(buf[i * 12 + 7]) for i in range(8)]                        # oy in each row-major buffer entry
    want = [hm.height_at(5 + 3 * i, 5) for i in range(8)]
    assert ys == pytest.approx(want, abs=1e-4) and max(ys) - min(ys) > 5
    assert m["catalog"]["replaced"] == {"builtin:tree": 8}


def test_multimesh_buffer_layout_is_matrix_rows():
    """Row-major: (b00 b01 b02 ox, b10 b11 b12 oy, b20 b21 b22 oz) for rotation about +Y (checked in Godot 4.7.2)."""
    f = X._multimesh_buffer_floats(90.0, 2.0, 1.0, 2.0, 3.0)
    assert f == pytest.approx([0, 0, 2, 1, 0, 2, 0, 2, -2, 0, 0, 3], abs=1e-9)
    t = X._xform_floats(90.0, 2.0, 1.0, 2.0, 3.0)         # tscn: rows then origin
    assert [t[0], t[1], t[2], t[9]] == pytest.approx(f[0:4]) and [t[6], t[7], t[8], t[11]] == pytest.approx(f[8:12])
