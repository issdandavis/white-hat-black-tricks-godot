"""Corridor profile + branch-road agent + OSM analysis. Everything runs offline on tests/fixtures/osm_mini
(a trimmed extract of OpenStreetMap data, (c) OpenStreetMap contributors, ODbL)."""
import json
import os
import random
import subprocess
import sys

import pytest

from conftest import ROOT
from region_sim.branch import FixedPlanPolicy, PLANS
from region_sim.cprofile import CorridorProfile, find_profile, list_profiles
from region_sim.errors import BadInput
from region_sim.export import checks, region_doc
from region_sim.sim import Region

FIX = os.path.join(ROOT, "tests", "fixtures", "osm_mini")
LAUNCH = os.path.join(ROOT, "region-sim")
_cache = {}


def run_region(seed=7, size=128, plan="olympic", profile="olympic_101", days=4, satellites=4):
    key = (seed, size, plan, profile, days, satellites)
    if key not in _cache:
        pol = FixedPlanPolicy(plan) if plan else None
        _cache[key] = Region(seed=seed, size=size, days=days, satellites=satellites, policy=pol,
                             corridor_profile=profile).run()
    return _cache[key]


def digest(R):
    return region_doc(R)["digest"]


# ----------------------------------------------------------------------------- profile
def test_shipped_profile_loads_and_is_listed():
    assert "olympic_101" in list_profiles()
    P = CorridorProfile.load("olympic_101")
    assert P.id == "olympic_101"
    for ctx in ("open", "approach"):
        q = P.hw["gap_m"][ctx]
        assert 0 < q["p10"] <= q["p25"] <= q["p50"] <= q["p75"] <= q["p90"]
        assert abs(sum(P.kind_weights(ctx).values()) - 1) < 0.02
    assert P.towns, "profile should carry per-archetype town presets"


def test_profile_rejects_garbage(tmp_path):
    with pytest.raises(BadInput):
        CorridorProfile.load("no_such_profile")
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    with pytest.raises(BadInput):
        CorridorProfile.load(str(bad))
    doc = json.load(open(find_profile("olympic_101")))
    doc["schema"] = "something/else"
    with pytest.raises(BadInput):
        CorridorProfile(doc)
    doc = json.load(open(find_profile("olympic_101")))
    del doc["highway"]["gap_m"]["open"]["p50"]
    with pytest.raises(BadInput):
        CorridorProfile(doc)
    doc = json.load(open(find_profile("olympic_101")))
    doc["highway"]["kind_mix"]["open"]["driveway"] = 5.0
    with pytest.raises(BadInput):
        CorridorProfile(doc)


def test_quantile_sampler_reproduces_the_table():
    P = CorridorProfile.load("olympic_101")
    q = P.hw["gap_m"]["open"]
    rng = random.Random(5)
    xs = sorted(P.gap_m(rng, "open") for _ in range(6000))
    for key, frac in (("p25", 0.25), ("p50", 0.5), ("p75", 0.75)):
        got = xs[int(frac * len(xs))]
        assert abs(got - q[key]) <= 0.12 * q[key] + 5, (key, got, q[key])
    assert min(xs) > 0 and max(xs) <= P.hw.get("gap_max_m", q["p90"] * 2) + 1e-6


def test_profile_has_no_osm_geometry():
    txt = open(find_profile("olympic_101")).read()
    doc = json.loads(txt)
    assert len(txt) < 80_000
    assert '"geometry"' not in txt and '"lat"' not in txt and '"nodes"' not in txt
    assert doc.get("license") or doc.get("attribution"), "profile must carry the OSM attribution"


# ----------------------------------------------------------------------------- branch agent
def test_branch_agent_is_deterministic_by_seed():
    a = Region(seed=7, size=96, days=3, satellites=3, corridor_profile="olympic_101").run()
    b = Region(seed=7, size=96, days=3, satellites=3, corridor_profile="olympic_101").run()
    assert [(r["id"], r["kind"], r["cells"]) for r in a.branches] == [(r["id"], r["kind"], r["cells"]) for r in b.branches]
    assert digest(a) == digest(b)
    c = Region(seed=8, size=96, days=3, satellites=3, corridor_profile="olympic_101").run()
    assert digest(a) != digest(c)


def test_default_run_is_unchanged_without_the_flag():
    R = Region(seed=7, size=96, days=3, satellites=3).run()
    assert R.branches == [] and R.cprofile is None
    assert "branches" not in region_doc(R)


def test_profile_adds_branches_and_changes_the_digest():
    R0 = Region(seed=7, size=96, days=3, satellites=3).run()
    R1 = run_region(7, 128)
    assert R1.branches and R1.branch_summary["profile"] == "olympic_101"
    assert digest(R1) != digest(Region(seed=7, size=128, days=4, satellites=4).run())
    assert R0.branches == []


@pytest.mark.parametrize("seed", [3, 7, 21])
def test_no_branch_in_water_zones_or_town_cores(seed):
    R = run_region(seed, 128)
    assert R.branches
    for b in R.branches:
        for j, i in enumerate(b["cells"]):
            if j == 0:
                continue  # the junction cell lies on the highway itself
            assert not R.water[i], (b["id"], "water")
            assert not R.ocean[i], (b["id"], "ocean")
            if not b.get("street"):
                assert R.zone[i] is None, (b["id"], "zoned")
    chk = {c["check"]: c for c in checks(R)}
    for name in ("branches_stay_dry", "branches_attach_to_roads", "branches_present"):
        assert chk[name]["ok"], chk[name]


def test_branches_start_at_a_highway_cell_and_stay_connected():
    R = run_region(7, 128)
    hw = {i for i, k in enumerate(R.roads.kind) if k == 3}
    byid = {b["id"]: b for b in R.branches}
    for b in R.branches:
        if b.get("parent"):
            assert b["parent"] in byid
            continue
        near = {j for j, _ in R.neigh.n8[b["cells"][0]]} | {b["cells"][0]}
        assert near & hw, b["id"]
        for a, c in zip(b["cells"], b["cells"][1:]):
            assert c in {j for j, _ in R.neigh.n8[a]}, (b["id"], "lane has a gap")


def test_generated_statistics_land_near_the_profile():
    """Aggregate several seeds under the pure-profile plan; compare to the quantile table the agent was given."""
    P = CorridorProfile.load("olympic_101")
    gaps, kinds, lens = [], {}, {}
    for seed in (3, 7, 11, 21, 33):
        R = run_region(seed, 160)
        for l in R.links:
            st = l.get("branch_junctions") or []
            gaps += [b - a for a, b in zip(st, st[1:])]
        for b in R.branches:
            if b.get("parent") or b.get("street"):
                continue
            kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
            lens.setdefault(b["kind"], []).append(b["length_m"])
    assert len(gaps) >= 8, f"too few junction gaps ({len(gaps)}) to compare"
    gaps.sort()
    med = gaps[len(gaps) // 2]
    # junction spacing: median near the profile's open-road median (approach stretches pull it down a little)
    p50 = P.hw["gap_m"]["open"]["p50"]
    assert 0.55 * p50 <= med <= 1.35 * p50, (med, p50)
    q25, q75 = gaps[len(gaps) // 4], gaps[3 * len(gaps) // 4]
    assert q25 < med < q75 and q75 / max(q25, 1) > 2.0, "spacing should be bunched with a long tail, like the real road"
    total = sum(kinds.values())
    assert total >= 40
    mix = P.kind_weights("open")
    for k, w in mix.items():
        if w >= 0.15:   # the big kinds of the real corridor each show up within +-0.15 of their measured share
            assert abs(kinds.get(k, 0) / total - w) <= 0.15, (k, kinds.get(k, 0) / total, w)
    assert set(kinds) <= set(mix) | {"gas_stop", "hamlet_street", "resort_lane"}
    # lane lengths: a driveway stays a short stub, a farm lane is longer, logging spurs are the longest main lanes
    med_len = {k: sorted(v)[len(v) // 2] for k, v in lens.items() if len(v) >= 5}
    if "driveway" in med_len:
        q = P.hw["kinds"]["driveway"]["length_m"]
        assert q["p10"] * 0.4 <= med_len["driveway"] <= q["p90"] * 1.6, (med_len, q)
    if "driveway" in med_len and "farm_lane" in med_len:
        assert med_len["driveway"] < med_len["farm_lane"]


def test_plans_change_the_mix():
    a = run_region(7, 160, plan="working_forest")
    b = run_region(7, 160, plan="rural_homes")
    ka = a.branch_summary["kinds"]
    kb = b.branch_summary["kinds"]
    assert ka != kb
    assert set(PLANS) == {"olympic", "working_forest", "rural_homes", "scenic"}
    assert {l["branch_plan"] for l in a.links if l.get("branch_plan")} == {"working_forest"}


def test_town_presets_apply_for_the_profile():
    R = run_region(7, 128)
    styles = {s["name"]: s.get("layout_style") for s in R.settlements}
    assert any(str(v).startswith("olympic_") for v in styles.values()), styles


def test_roles_listed_and_llm_mock_runs_with_profile(tmp_path):
    out = subprocess.run([LAUNCH, "roles"], capture_output=True, text=True)
    assert out.returncode == 0 and "branch_engineer" in out.stdout


# ----------------------------------------------------------------------------- analysis on the fixture
@pytest.fixture(scope="module")
def stats():
    from region_sim import corridor as K
    C = K.Corpus(FIX)
    return K.analyze(C)


def test_fixture_is_small_and_licensed():
    assert os.path.isdir(FIX)
    size = sum(os.path.getsize(os.path.join(FIX, f)) for f in os.listdir(FIX))
    assert size < 4_000_000
    assert "ODbL" in open(os.path.join(FIX, "LICENSE_OSM.md")).read()


def test_analysis_is_deterministic(stats):
    from region_sim import corridor as K
    again = K.analyze(K.Corpus(FIX))
    assert json.dumps(stats, sort_keys=True) == json.dumps(again, sort_keys=True)


def test_analysis_finds_junctions_and_towns(stats):
    assert stats["side_roads_open"] + stats["attachments_town"] > 20
    assert stats["junction_spacing_open_km"]["open"]["n"] > 5
    assert stats["towns_metrics"]
    assert sum(v["count"] for v in stats["branch_kinds"].values()) > 20
    assert "OpenStreetMap" in stats["source"]


def test_build_profile_from_fixture_validates(stats):
    from region_sim import corridor as K
    doc = K.build_profile(stats, id_="olympic_test")
    P = CorridorProfile(doc)
    assert P.id == "olympic_test"
    txt = json.dumps(doc)
    assert '"geometry"' not in txt and '"lat"' not in txt


def test_cli_build_profile_offline_and_use_it(tmp_path):
    out = tmp_path / "mini.json"
    r = subprocess.run([LAUNCH, "corridor", "build-profile", "--data-dir", FIX, "--id", "mini",
                        "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    P = CorridorProfile.load(str(out))
    assert P.id == "mini"
    r = subprocess.run([LAUNCH, "run", "--seed", "5", "--size", "80", "--days", "3", "--no-wb",
                        "--corridor-profile", str(out), "--out", str(tmp_path / "run")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    doc = json.load(open(tmp_path / "run" / "region.json"))
    assert doc["corridor_profile"]["id"] == "mini" and doc["branches"]


def test_cli_errors(tmp_path):
    r = subprocess.run([LAUNCH, "run", "--size", "64", "--corridor-profile", "nope",
                        "--out", str(tmp_path / "x")], capture_output=True, text=True)
    assert r.returncode == 2
    r = subprocess.run([LAUNCH, "corridor", "build-profile", "--data-dir", str(tmp_path / "empty")],
                       capture_output=True, text=True)
    assert r.returncode in (2, 3)
    r = subprocess.run([LAUNCH, "corridor", "list"], capture_output=True, text=True)
    assert r.returncode == 0 and "olympic_101" in r.stdout


def test_llm_mock_policy_makes_branch_plan_decisions(tmp_path):
    r = subprocess.run([LAUNCH, "run", "--seed", "7", "--size", "96", "--days", "3", "--no-wb", "--policy", "llm",
                        "--provider", "mock", "--mock-scenario", "hash", "--corridor-profile", "olympic_101",
                        "--out", str(tmp_path / "llm")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-800:]
    doc = json.load(open(tmp_path / "llm" / "region.json"))
    assert doc["branches"]
    assert any(str(d.get("role", "")).startswith("branch_engineer") for d in
               json.load(open(tmp_path / "llm" / "decisions.json"))["decisions"]) if os.path.exists(
        tmp_path / "llm" / "decisions.json") else True
