import math

from skatepipe import graph as graph_mod


def test_mini_graph_connected(mini):
    g = mini[1]["domains"]["harbor_end"]
    r = g["reachability"]
    assert r["reachable_nodes"] == r["total_nodes"]
    assert r["unreachable_feature_edges"] == []
    kinds = g["edge_kinds"]
    for k in ("roll", "grind", "stairs", "gap", "drop", "curb_hop", "manual"):
        assert kinds.get(k, 0) > 0, k


def test_edges_reference_nodes_and_have_costs(mini):
    g = mini[1]["domains"]["harbor_end"]
    ids = {n["id"] for n in g["nodes"]}
    for e in g["edges"]:
        assert e["from"] in ids and e["to"] in ids
        assert math.isfinite(e["cost"]) and e["cost"] >= 0
        if e["kind"] == "roll":
            assert {"grade_max_up", "grade_max_down", "length", "polyline"} <= set(e)


def test_gap_min_speed_physics():
    assert graph_mod.ollie_apex(0.0) == pytest_approx(5.4 ** 2 / (2 * 9.81))
    v = graph_mod.gap_min_speed(4.0, 1.0)
    assert v is not None and v > 0
    # with that speed the air time carries the board 4 m
    assert v * graph_mod.air_time(v, 1.0) >= 4.0 - 1e-6


def pytest_approx(x):
    import pytest
    return pytest.approx(x, rel=1e-6)


def test_preview_png(tmp_path, mini):
    p = tmp_path / "g.png"
    graph_mod.preview_png(mini[1], "harbor_end", str(p))
    assert p.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"


def test_real_graph_reachability(real_harbor):
    from conftest import REAL_SLICE
    from skatepipe import pipeline
    worlds = pipeline.load_worlds(real_harbor, REAL_SLICE, None)
    gr = graph_mod.build(real_harbor, REAL_SLICE, None, worlds)
    r = gr["domains"]["harbor_end"]["reachability"]
    assert r["reachable_nodes"] / r["total_nodes"] > 0.95
    assert len(r["unreachable_feature_edges"]) <= 0.05 * len(r["coverage_universe"])
