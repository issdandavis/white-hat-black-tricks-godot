import json
import math
import subprocess
import sys

import pytest

from skatepipe import pipeline, runner

CONTACT_KEYS = {"wheel_fl", "wheel_fr", "wheel_rl", "wheel_rr", "truck_front", "truck_rear", "deck", "foot_l", "foot_r"}
REQUIRED = {"t", "tick", "location", "velocity", "surface_normal", "contact_points", "state", "phase", "board", "rider", "events"}


def test_seed_is_stable_and_distinct():
    a = runner.seed_for("wv", "e1", "ollie", "med", 0)
    assert a == runner.seed_for("wv", "e1", "ollie", "med", 0)
    assert a != runner.seed_for("wv", "e1", "ollie", "med", 1)
    assert a != runner.seed_for("wv", "e1", "ollie", "fast", 0)
    assert a != runner.seed_for("wv2", "e1", "ollie", "med", 0)


def test_every_planned_run_finishes(mini_runs):
    assert len(mini_runs) > 50
    outcomes = {r["outcome"] for _, r, _ in mini_runs}
    assert outcomes <= {"PASS", "SLOW", "SNAG", "CLIP", "FLOAT", "BAIL", "STUCK", "MISS", "SHORT"}
    passes = sum(1 for sp, r, _ in mini_runs if runner.expected_outcome(r))
    assert passes / len(mini_runs) > 0.9


def test_bail_forced_bails_sideways(mini_runs):
    b = [r for sp, r, _ in mini_runs if sp.maneuver == "bail_forced"]
    assert b and all(r["outcome"] == "BAIL" and r["cause"] == "sideways" for r in b)


def test_grind_locks(mini_runs):
    g = [(r, t) for sp, r, t in mini_runs if sp.maneuver == "grind_50"]
    assert g
    for r, t in g:
        assert r["outcome"] == "PASS"
        assert any(tk["state"] == "grind" for tk in t)


def test_telemetry_invariants(mini_runs):
    for sp, res, ticks in mini_runs:
        assert ticks, sp.run_id
        for i, tk in enumerate(ticks):
            assert REQUIRED <= set(tk), (sp.run_id, REQUIRED - set(tk))
            assert tk["tick"] == i
            assert tk["t"] == pytest.approx(i / 60.0, abs=1e-6)
            n = tk["surface_normal"]
            assert math.isclose(math.sqrt(sum(c * c for c in n)), 1.0, abs_tol=1e-4)
            assert all(math.isfinite(v) for v in tk["velocity"]) and all(math.isfinite(v) for v in tk["location"])
            assert set(tk["contact_points"]) == CONTACT_KEYS
            for p in tk["contact_points"].values():
                assert len(p) == 3 and all(math.isfinite(c) for c in p)
            q = tk["board"]["quat"]
            assert math.isclose(math.sqrt(sum(c * c for c in q)), 1.0, abs_tol=1e-4)
            assert 0.0 <= tk["ik_weight"] <= 1.0


def test_telemetry_ik_weights_by_state(mini_runs):
    for sp, res, ticks in mini_runs:
        for tk in ticks:
            if tk["state"] == "bail":
                assert tk["ik_weight"] == 0.0
            elif tk["state"] in ("ride", "grind"):
                assert tk["ik_weight"] == 1.0


def _first_spec(mini, maneuver):
    sc, gr, worlds = mini
    g = gr["domains"]["harbor_end"]
    specs = runner.plan_suite(g, sc["domains"]["harbor_end"], "harbor_end", pipeline.world_version(sc), 2, ("med",), None, None)
    return next(s for s in specs if s.maneuver == maneuver), {n["id"]: n for n in g["nodes"]}


@pytest.mark.parametrize("maneuver", ["grind_50", "kickflip", "manual", "ollie", "stair_roll"])
def test_same_seed_same_telemetry(mini, maneuver):
    sc, gr, worlds = mini
    sp, nodes = _first_spec(mini, maneuver)
    r1, t1 = runner.run_one(worlds["harbor_end"], nodes, sp, sc["thresholds"])
    r2, t2 = runner.run_one(worlds["harbor_end"], nodes, sp, sc["thresholds"])
    assert r1["telemetry_hash"] == r2["telemetry_hash"]
    assert json.dumps(t1, sort_keys=True) == json.dumps(t2, sort_keys=True)


def test_different_k_different_jitter(mini):
    sc, gr, worlds = mini
    g = gr["domains"]["harbor_end"]
    specs = runner.plan_suite(g, sc["domains"]["harbor_end"], "harbor_end", pipeline.world_version(sc), 2, ("med",), None, None)
    a = next(s for s in specs if s.maneuver == "ollie" and s.k == 0)
    b = next(s for s in specs if s.run_id == a.run_id.replace("/k0", "/k1"))
    assert a.seed != b.seed
    nodes = {n["id"]: n for n in g["nodes"]}
    ja = runner.Sim(worlds["harbor_end"], nodes, a, sc["thresholds"]).jitter
    jb = runner.Sim(worlds["harbor_end"], nodes, b, sc["thresholds"]).jitter
    assert ja != jb
    for j in (ja, jb):   # design doc S2 jitter envelope
        assert abs(j["lateral"]) <= 0.3 and abs(j["speed"]) <= 0.10 and abs(j["heading_deg"]) <= 5 and abs(j["pop_ms"]) <= 60


def test_determinism_across_processes(mini, tmp_path):
    """A fresh interpreter reproduces the same telemetry hash (no hidden global state / hash randomisation)."""
    sc, gr, worlds = mini
    sp, nodes = _first_spec(mini, "kickflip")
    r1, _ = runner.run_one(worlds["harbor_end"], nodes, sp, sc["thresholds"])
    code = r'''
import sys, json
sys.path.insert(0, %r)
from skatepipe import pipeline, runner
sc, gr, w = pipeline.scan_and_graph(%r, None)
g = gr["domains"]["harbor_end"]
specs = runner.plan_suite(g, sc["domains"]["harbor_end"], "harbor_end", pipeline.world_version(sc), 2, ("med",), None, None)
sp = next(s for s in specs if s.run_id == %r)
r, _ = runner.run_one(w["harbor_end"], {n["id"]: n for n in g["nodes"]}, sp, sc["thresholds"])
print(r["telemetry_hash"])
''' % (pipeline.os.path.dirname(pipeline.os.path.dirname(pipeline.__file__)), __import__("conftest").MINI, sp.run_id)
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env={"PYTHONHASHSEED": "12345", "PATH": "/usr/bin:/bin"})
    assert out.returncode == 0, out.stderr
    assert out.stdout.strip() == r1["telemetry_hash"]


def test_suite_report_and_snags(mini_runs):
    results = [r for _, r, _ in mini_runs]
    rep = runner.suite_report(results)
    assert rep["runs"] == len(results)
    assert sum(rep["outcomes"].values()) == len(results)
    assert 0 <= rep["pass_rate"] <= 1
    sn = runner.snags(results, {})
    assert isinstance(sn, (list, dict))
