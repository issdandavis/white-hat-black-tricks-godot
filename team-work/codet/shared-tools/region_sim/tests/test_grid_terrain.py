import math

from conftest import small_region
from region_sim import terrain as T
from region_sim.grid import Neigh, ValueNoise, bfs_distance, dijkstra, sub_rng, smoothstep
from region_sim.sim import Region


def test_sub_rng_is_deterministic_and_independent():
    a, b = sub_rng(1, "x"), sub_rng(1, "x")
    assert [a.random() for _ in range(5)] == [b.random() for _ in range(5)]
    assert sub_rng(1, "x").random() != sub_rng(1, "y").random()
    assert sub_rng(1, "x").random() != sub_rng(2, "x").random()


def test_value_noise_range_and_determinism():
    n1, n2 = ValueNoise(sub_rng(5, "n")), ValueNoise(sub_rng(5, "n"))
    vals = [n1.fbm(x * 0.37, x * 0.11) for x in range(200)]
    assert vals == [n2.fbm(x * 0.37, x * 0.11) for x in range(200)]
    assert all(0.0 <= v <= 1.0 for v in vals)
    assert all(0.0 <= n1.ridged(x * 0.3, 1.7) <= 1.0 for x in range(100))


def test_smoothstep_edges():
    assert smoothstep(0, 1, -1) == 0.0 and smoothstep(0, 1, 2) == 1.0 and smoothstep(1, 1, 1) == 1.0


def test_neighbours_and_bfs():
    nb = Neigh(5, 4)
    assert len(nb.n8[0]) == 3 and len(nb.n8[6]) == 8 and len(nb.n4[0]) == 2
    d = bfs_distance(5, 4, [0], neigh=nb)
    assert d[0] == 0 and d[4] == 4 and d[19] == 7


def test_dijkstra_limit_and_parents():
    adj = {0: [(1, 1.0)], 1: [(2, 5.0)], 2: []}
    dist, par = dijkstra(lambda i: adj[i], {0: 0.0})
    assert dist[2] == 6.0 and par[2] == 1 and par[0] == -1
    dist, _ = dijkstra(lambda i: adj[i], {0: 0.0}, limit=0.5)
    assert 2 not in dist or dist[2] == 6.0


def test_terrain_is_deterministic_by_seed():
    a = Region(seed=11, size=48, days=0)
    b = Region(seed=11, size=48, days=0)
    c = Region(seed=12, size=48, days=0)
    for R in (a, b, c):
        T.run_terrain_agents(R, R.policy, R.decisions)
    assert a.h == b.h and a.water == b.water and a.forest == b.forest
    assert a.h != c.h


def test_coast_harbor_and_mountains(region):
    R = region
    assert any(R.ocean) and not all(R.ocean)
    south = [R.ocean[(R.H - 1) * R.W + c] for c in range(R.W)]
    assert all(south), "the ocean is to the south"
    north = [R.h[c] for c in range(R.W)]
    assert sum(north) / len(north) > 50.0, "inland north is higher ground"
    assert max(R.h) > 150.0
    assert all(math.isfinite(h) for h in R.h)


def test_priority_flood_drains_everything(region):
    R = region
    filled = T.priority_flood(R)
    for i in range(R.W * R.H):
        if R.ocean[i] or R.neigh.on_edge(i):
            continue
        assert any(filled[j] < filled[i] for j, _d in R.neigh.n8[i]), f"cell {i} has no way down"


def test_flow_paths_reach_an_outlet(region):
    R = region
    for start in range(0, R.W * R.H, 37):
        i, steps = start, 0
        while R.down[i] >= 0 and steps < R.W * R.H:
            i = R.down[i]
            steps += 1
        assert R.ocean[i] or R.neigh.on_edge(i) or R.down[i] == -1
        assert steps < R.W * R.H


def test_rivers_flow_downhill_and_end_somewhere(region):
    R = region
    assert R.rivers
    for rv in R.rivers:
        cells = [c for c in rv["cells"] if not R.ocean[c] and not R.lake[c]]
        for a, b in zip(cells, cells[1:]):
            assert R.h[b] <= R.h[a] + 0.05
        assert rv["ends_in"] in ("ocean", "lake", "river", "edge")
        assert len(rv["points"]) == len(rv["widths"]) >= 2
    assert any(rv["ends_in"] == "ocean" for rv in R.rivers)


def test_accumulation_grows_downstream(region):
    R = region
    for i in range(R.W * R.H):
        j = R.down[i]
        if j >= 0 and not R.ocean[j]:
            assert R.acc[j] >= R.acc[i]


def test_lakes_and_forest_ranges(region):
    R = region
    for lk in R.lakes:
        assert lk["depth"] > 0 and lk["cells"]
        assert all(R.lake[i] for i in lk["cells"])
    assert all(0.0 <= f <= 1.0 for f in R.forest)
    assert all(R.forest[i] == 0.0 for i in range(R.W * R.H) if R.water[i])


def test_terrain_options_change_the_outcome():
    from region_sim.policy import LLMPolicy, MockChat
    a = small_region(seed=5, size=48, days=0)
    b = Region(seed=5, size=48, days=0, policy=LLMPolicy(MockChat("contrarian"))).run()
    assert a.terrain_choices["ridge"] == "cascade"
    assert b.terrain_choices["ridge"] == "gentle"
    assert max(b.h) < max(a.h)
