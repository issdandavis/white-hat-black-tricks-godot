import random

import pytest

from arcadeh import bots
from arcadeh.cabinets import parry_pulse_ref as pp
from arcadeh.ladder import SimSpec, run_bot, run_ladder, summarize


def test_ladder_matches_spec_tiers():
    assert bots.LADDER == ["ORACLE", "PRO", "HUMAN-ISH", "NAIVE", "RANDOM", "SPAMMER"]
    assert bots.PROFILES["HUMAN-ISH"]["rt_mean"] == 0.230 and bots.PROFILES["HUMAN-ISH"]["rt_sd"] == 0.040
    assert bots.PROFILES["HUMAN-ISH"]["lapse"] == 0.03
    assert bots.PROFILES["PRO"]["rt_mean"] == 0.160 and bots.PROFILES["PRO"]["rt_sd"] == 0.025
    assert bots.PROFILES["NAIVE"]["rt_fixed"] == 0.400
    assert bots.PROFILES["ORACLE"]["rt_mean"] == 0.0 and bots.PROFILES["ORACLE"]["timing_sd"] == 0.0


def test_spammer_mashes_at_10hz():
    b = bots.SpammerBot(["parry", "dodge"])
    seq = [b.act({}) for _ in range(60)]
    presses = sum(1 for i in range(60) if seq[i]["parry"] and (i == 0 or not seq[i - 1]["parry"]))
    assert presses == 10
    dpress = sum(1 for i in range(60) if seq[i]["dodge"] and (i == 0 or not seq[i - 1]["dodge"]))
    assert dpress == 10


def test_spammer_decide_equals_act_per_tick():
    a, b = bots.SpammerBot(["parry", "dodge"]), bots.SpammerBot(["parry", "dodge"])
    per_tick = [a.act({}) for _ in range(60)]
    strided = []
    while len(strided) < 60:
        out, n = b.decide({})
        strided += [out] * n
    assert strided[:60] == per_tick
    c = bots.SpammerBot(["parry", "dodge", "attack"])
    assert c.decide({})[1] == 1


def test_random_bot_is_seeded():
    a = bots.RandomBot(["parry", "dodge"], random.Random(5))
    b = bots.RandomBot(["parry", "dodge"], random.Random(5))
    assert [a.act({}) for _ in range(500)] == [b.act({}) for _ in range(500)]


def test_unknown_bot():
    with pytest.raises(ValueError):
        bots.make_bot("GOD", pp, pp.MANIFEST, random.Random(1))


def test_timing_tier_needs_policy():
    with pytest.raises(ValueError, match="policy"):
        bots.make_bot("PRO", None, {"id": "x", "inputs": {"a": 1}}, random.Random(1))


@pytest.mark.parametrize("bot", bots.LADDER)
def test_every_tier_is_deterministic(spec, bot):
    a = run_bot(spec, bot, 11, 15)
    b = run_bot(spec, bot, 11, 15)
    assert a == b
    assert all(r["error"] is None for r in a)


@pytest.mark.parametrize("bot,lo,hi", [("ORACLE", 0.99, 1.0), ("PRO", 0.85, 1.0), ("HUMAN-ISH", 0.5, 0.85),
                                       ("NAIVE", 0.0, 0.25), ("RANDOM", 0.0, 0.05), ("SPAMMER", 0.0, 0.08)])
def test_each_tier_lands_in_its_band_on_defaults(spec, bot, lo, hi):
    s = summarize(run_bot(spec, bot, 7, 120, jobs=4))
    assert lo <= s["win_rate"] <= hi, (bot, s["win_rate"])


def test_skill_separation_order(spec):
    r = run_ladder(spec, 3, 100, jobs=4)
    w = {k: v["win_rate"] for k, v in r["bots"].items()}
    assert w["ORACLE"] >= w["PRO"] >= w["HUMAN-ISH"] > w["NAIVE"] >= 0
    assert w["HUMAN-ISH"] - max(w["RANDOM"], w["SPAMMER"]) >= 0.3
    assert r["bots"]["ORACLE"]["mean_score"] > r["bots"]["PRO"]["mean_score"] > r["bots"]["HUMAN-ISH"]["mean_score"]


def test_oracle_gets_perfects(spec):
    rs = run_bot(spec, "ORACLE", 1, 5)
    assert all(r["win"] and r["fail_reasons"] == {} for r in rs)


def test_naive_fails_rings_and_heavies(spec):
    s = summarize(run_bot(spec, "NAIVE", 1, 30))
    assert s["fail_reasons"].get("hit:ring", 0) > 0 and s["fail_reasons"].get("hit:heavy", 0) > 0
