import math

import numpy as np
import pytest

from conftest import feats
from skatepipe import scanner, thresholds
from skatepipe.heightfield import Heightfield

TH = thresholds.load(None)


def test_thresholds_file_loads_flat_keys():
    for k in ("curb_min", "curb_max", "ledge_min", "ledge_max", "rail_height_min", "rail_height_max", "roll_max_grade", "floor_snap"):
        assert k in TH, k
    assert TH["curb_min"] < TH["curb_max"] <= TH["ledge_min"] < TH["ledge_max"]


@pytest.mark.parametrize("h,cls", [(0.0, "seam"), (0.03, "seam"), (0.12, "curb"), (0.2, "curb"), (0.45, "ledge"), (0.6, "ledge"), (1.0, "drop"), (6.0, "cliff")])
def test_classify_step(h, cls):
    got = scanner.classify_step(h, TH)
    if cls == "cliff":
        assert got in ("drop", "cliff")
    else:
        assert got == cls, (h, got)


def test_classify_grade_bands():
    assert scanner.classify_grade(0.0, TH) == "flat"
    assert scanner.classify_grade(0.15, TH) in ("bank", "slope", "gentle")
    assert scanner.classify_grade(0.5, TH) not in ("flat", "gentle")


def test_terminal_speed_formula():
    # v = sqrt((g sin(theta) - 0.22) / 0.008)
    g = 0.2
    th = math.atan(g)
    assert scanner.terminal_speed(g) == pytest.approx(math.sqrt((9.81 * math.sin(th) - 0.22) / 0.008), rel=1e-6)
    assert scanner.terminal_speed(0.0) == 0.0


def test_mini_flat(mini):
    f = feats(mini[0])
    deck = f["platform:Deck"]
    assert deck["type"] == "flat" and deck["y"] == 1.0 and deck["rollable"] and deck["grade"] == 0.0


def test_mini_curb_ledge_drop_edges(mini):
    f = feats(mini[0])
    assert f["platform:Curbline:edge0:0"]["type"] == "curb"
    assert f["platform:Curbline:edge0:0"]["height"] == pytest.approx(0.15)
    assert f["platform:Ledgeblock:edge0:0"]["type"] == "ledge"
    assert f["platform:Deck:edge0:0"]["type"] == "drop"


def test_mini_stairs_smooth_slab(mini):
    st = feats(mini[0])["stairset:Test Stairs"]
    assert st["type"] == "stair_set"
    assert st["steps"] == 10
    assert st["riser"] == pytest.approx(0.17)
    assert st["collision_profile"] == "smooth_slab"
    assert st["visual_vs_collision_max_gap"] == pytest.approx(0.17)


def test_mini_rail_and_ledge_grind(mini):
    f = feats(mini[0])
    r = f["rail:0"]
    assert r["type"] == "rail" and r["grindable"] and r["height"] == pytest.approx(0.6)
    assert f["ledge:0:edge0"]["type"] == "ledge" and f["ledge:0:edge0"]["height"] == pytest.approx(0.45)
    assert f["manualpad:ledge:0"]["type"] == "manual_pad"


def test_mini_visual_curbs_do_not_collide(mini):
    f = feats(mini[0])
    c = f["curb:Test St:+1"]
    assert c["collide"] is False and c["subtype"] == "road_curb_visual"


def test_synthetic_r16_plane_slope():
    # 10 % plane along +x at 2 m spacing
    n = 33
    xs = np.arange(n) * 2.0
    h = np.tile(xs * 0.10, (n, 1)).astype(np.float64)
    hf = Heightfield.synthetic(h, spacing=2.0)
    g, _ = hf.grade_grid()
    inner = g[2:-2, 2:-2]
    assert np.allclose(inner, 0.10, atol=1e-6)
    nx, ny, nz = hf.normal_at(20.0, 20.0)
    assert math.isclose(nx * nx + ny * ny + nz * nz, 1.0, rel_tol=1e-9)
    assert -nx / ny == pytest.approx(0.10, abs=1e-6)
    assert hf.height_at(21.0, 7.0) == pytest.approx(2.1, abs=1e-9)   # bilinear between samples


def test_r16_decode_matches_meta():
    import os
    from conftest import REAL_KIT, HAVE_REAL_KIT
    if not HAVE_REAL_KIT:
        pytest.skip("kit missing")
    hf = Heightfield.load(os.path.join(REAL_KIT, "terrain", "valley_heightmap.r16"), os.path.join(REAL_KIT, "terrain", "heightmap_meta.json"))
    assert hf.h.shape == (1025, 1025)
    assert float(hf.h.min()) == pytest.approx(-25.67, abs=0.05)
    assert float(hf.h.max()) == pytest.approx(247.63, abs=0.05)


def test_real_harbor_scan(real_harbor):
    c = real_harbor["counts"]["harbor_end"]
    assert c["stair_set"] == 3 and c["rail"] >= 12 and c["ledge"] >= 10 and c["curb"] > 0
    f = feats(real_harbor)
    hs = f["stairset:Hill Stairs"]
    assert hs["steps"] == 36 and hs["collision_profile"] == "smooth_slab"
    assert 0.15 < hs["visual_vs_collision_max_gap"] < 0.18
    assert any(x.get("subtype") == "road_curb_visual" and x["collide"] is False for x in f.values())


def test_real_valley_scan(real_valley):
    v = real_valley["domains"]["valley"]
    assert v["heightfield"]["cells"] == 1025 * 1025
    types = real_valley["counts"]["valley"]
    assert types.get("slope", 0) > 0 and types.get("rail", 0) == 2 and types.get("manual_pad", 0) == 1
    assert v["trail_check"]["points"] == 671
