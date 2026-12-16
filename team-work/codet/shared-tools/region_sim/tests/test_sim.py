import json

import pytest

from conftest import small_region
from region_sim import profiles as P
from region_sim.errors import BadInput
from region_sim.export import digest, region_doc
from region_sim.policy import LLMPolicy, MockChat
from region_sim.residents import NEEDS
from region_sim.sim import Region


@pytest.mark.parametrize("kw", [dict(seed="x"), dict(size=10), dict(cell=2.0), dict(days=-1), dict(satellites=5),
                                dict(satellites=1), dict(seed=True)])
def test_bad_parameters(kw):
    with pytest.raises(BadInput):
        Region(**kw)


def test_same_seed_same_region():
    a = Region(seed=21, size=56, days=3).run()
    b = Region(seed=21, size=56, days=3).run()
    da, db = region_doc(a), region_doc(b)
    assert da["digest"] == db["digest"]
    assert json.dumps(a.day_log, sort_keys=True) == json.dumps(b.day_log, sort_keys=True)
    c = Region(seed=22, size=56, days=3).run()
    assert region_doc(c)["digest"] != da["digest"]


def test_mock_llm_is_deterministic_and_differs_from_rule():
    a = Region(seed=4, size=56, days=3, policy=LLMPolicy(MockChat("hash"), max_calls=500)).run()
    b = Region(seed=4, size=56, days=3, policy=LLMPolicy(MockChat("hash"), max_calls=500)).run()
    r = small_region(seed=4, size=56, days=3)
    assert region_doc(a)["digest"] == region_doc(b)["digest"]
    assert a.policy.stats["llm"] > 0
    assert "llm" in {d["source"] for d in a.decisions}
    assert [d["choice"] for d in a.decisions] != [d["choice"] for d in r.decisions]


def test_day_log_shape(region):
    R = region
    assert [d["day"] for d in R.day_log] == list(range(R.days + 1))
    for d in R.day_log:
        assert set(d["towns"]) == {s["id"] for s in R.settlements}
        assert set(d["stockpile"]) >= {"wood", "stone", "food", "goods", "fuel"}
        assert all(v >= 0 for v in d["stockpile"].values())
    assert R.day_log[-1]["population"] == len(R.residents) > 0


def test_residents_are_sims(region):
    R = region
    for r in R.residents:
        assert set(r.needs) == set(NEEDS)
        assert all(-100.0 <= v <= 100.0 for v in r.needs.values())
        assert R.zone[r.home] == "residential"
        if r.job >= 0:
            assert R.zone[r.job] in P.JOBS and P.JOBS[R.zone[r.job]] > 0
    employed = sum(1 for r in R.residents if r.job >= 0)
    assert employed / len(R.residents) > 0.5


def test_jobs_never_overfilled(region):
    R = region
    load = {}
    for r in R.residents:
        if r.job >= 0:
            load[r.job] = load.get(r.job, 0) + 1
    for cell, n in load.items():
        assert n <= P.JOBS[R.zone[cell]] * R.level[cell]


def test_growth_happens():
    R = small_region(seed=7, size=96, days=6)
    pops = [d["population"] for d in R.day_log]
    assert pops[-1] > pops[0]
    zoned = [sum(t["zoned_cells"] for t in d["towns"].values()) for d in R.day_log]
    assert zoned[-1] > zoned[0]
    assert any(a["agent"].startswith("mayor:") for d in R.day_log for a in d["actions"])


def test_stronghold_resources_flow():
    R = small_region(seed=7, size=96, days=6)
    he = R.day_log[-1]["towns"]["hemlock_hollow"]
    assert he["produced"].get("wood", 0) > 0, "the logging town feeds the cities' lumber"
    assert R.day_log[-1]["towns"]["spirewater"]["consumed"].get("food", 0) > 0


def test_digest_ignores_decision_metadata(region):
    doc = region_doc(region)
    assert digest(dict(doc, decisions={"total": 0})) == doc["digest"]


@pytest.mark.parametrize("seed", [1, 2, 3, 5, 8, 13, 21, 34])
def test_every_town_is_lived_in_across_seeds(seed):
    """Robustness sweep on a cramped map: every settlement gets founders and all checks pass."""
    from region_sim.export import checks
    R = small_region(seed=seed, size=56, days=2)
    bad = [c for c in checks(R) if not c["ok"]]
    assert not bad, bad
