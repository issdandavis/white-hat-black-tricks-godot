import pytest

from conftest import small_region
from region_sim import city as C
from region_sim.export_wb import clip_polyline, merge_rects
from region_sim.roads import HIGHWAY, STREET, ARTERIAL


def test_cores_and_satellites(region):
    ids = [s["id"] for s in region.settlements]
    assert ids[:2] == ["harbor_end", "spirewater"]
    assert set(ids[2:]) == {"gantry_ridge", "coldwater_bend", "hemlock_hollow", "saltgrass_landing"}
    kinds = [s["kind"] for s in region.settlements]
    assert len(set(kinds)) == len(kinds)


@pytest.mark.parametrize("n", [2, 3])
def test_satellite_count(n):
    R = small_region(seed=3, size=64, days=1, satellites=n)
    assert sum(1 for s in R.settlements if s["tier"] == "satellite") == n


def test_every_town_on_one_road_network(region):
    R = region
    start = R.settlements[0]["cell"]
    seen, stack = {start}, [start]
    while stack:
        i = stack.pop()
        for j in R.roads.adj.get(i, {}):
            if j not in seen:
                seen.add(j)
                stack.append(j)
    assert all(s["cell"] in seen for s in R.settlements)


def test_road_hierarchy_and_links(region):
    R = region
    kinds = set(R.roads.edges.values())
    assert HIGHWAY in kinds and STREET in kinds and ARTERIAL in kinds
    assert any(l["kind"] == "interstate" for l in R.links), "the crossroads gets the road to the outside world"
    assert sum(1 for l in R.links if l["kind"] == "highway") >= len(R.settlements) - 1
    for l in R.links:
        assert l["from"] != l["to"]


def test_zoning_rules(region):
    R = region
    zoned = [i for i in range(R.W * R.H) if R.zone[i] is not None]
    assert zoned
    for i in zoned:
        assert not R.water[i]
        assert C.frontage(R, i), "zones need a street/arterial within one cell (no highway frontage)"
        assert R.owner[i] >= 0 and 0 <= R.level[i] <= 3
    kinds = {R.zone[i] for i in zoned}
    assert {"residential", "campus", "downtown"} <= kinds


def test_satellites_have_their_economy():
    R = small_region(seed=7, size=96, days=6)
    by = {s["id"]: {R.zone[i] for i in R.cells_of[s["idx"]]} for s in R.settlements}
    assert "roadside" in by["gantry_ridge"]
    assert "logging" in by["hemlock_hollow"]
    assert "farm" in by["coldwater_bend"] or "rodeo" in by["coldwater_bend"]
    assert "campus" in by["harbor_end"]


def test_suitability_needs_frontage(region):
    R = region
    s = R.settlements[0]
    far = [i for i in range(R.W * R.H) if not R.water[i] and C.frontage(R, i) == 0]
    assert far and C.suitability(R, s, "residential", far[0]) is None


def test_merge_rects_covers_exactly():
    cells = {(0, 0), (1, 0), (0, 1), (1, 1), (3, 3), (2, 0)}
    rects = merge_rects(cells)
    got = set()
    for c0, r0, c1, r1 in rects:
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                assert (c, r) not in got
                got.add((c, r))
    assert got == cells and len(rects) <= 3


def test_clip_polyline_splits_on_borders():
    pts = [(-40.0, 16.0), (40.0, 16.0)]
    pieces = clip_polyline(pts, -64.0, -64.0, 64.0)
    assert [(c, r) for c, r, _ in pieces] == [(0, 1), (1, 1)]
    assert pieces[0][2][-1] == (0.0, 16.0) and pieces[1][2][0] == (0.0, 16.0)


def test_clip_polyline_avoids_corners():
    pts = [(-16.0, -16.0), (16.0, 16.0)]           # passes exactly through the corner (0, 0)
    pieces = clip_polyline(pts, -64.0, -64.0, 64.0)
    for _c, _r, seg in pieces:
        for x, z in (seg[0], seg[-1]):
            assert not (x == 0.0 and z == 0.0)
    regions = [(c, r) for c, r, _ in pieces]
    assert regions[0] == (0, 0) and regions[-1] == (1, 1) and len(regions) == 3


def test_clip_polyline_long_paths_capped():
    pts = [(float(x), 5.0) for x in range(-60, 1200, 1)]
    for _c, _r, seg in clip_polyline(pts, -64.0, -64.0, 2048.0):
        assert len(seg) <= 501


def test_routes_are_smoothed_and_connected(region):
    R = region
    W = R.W
    for (a, b) in list(R.roads.edges)[:]:
        assert abs(a % W - b % W) <= 1 and abs(a // W - b // W) <= 1
    zig = [R.W * 5 + 5, R.W * 5 + 6, R.W * 6 + 6, R.W * 6 + 7]  # staircase that a diagonal can cut
    from region_sim.roads import STREET
    sm = R.roads.smooth(list(zig), STREET, slack=10.0)
    assert sm[0] == zig[0] and sm[-1] == zig[-1] and len(sm) < len(zig)
    for p, q in zip(sm, sm[1:]):
        assert abs(p % W - q % W) <= 1 and abs(p // W - q // W) <= 1
    assert R.roads.smooth([1, 2, 1, 2, 3], STREET)[-1] == 3
