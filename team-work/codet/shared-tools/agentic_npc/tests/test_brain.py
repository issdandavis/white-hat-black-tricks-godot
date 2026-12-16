import math

import pytest

from conftest import minimal_def
from agentic_npc import GuardrailViolation, NpcBrain, World, load_definition
from agentic_npc.memory import LongTermMemory, ShortTermMemory
from agentic_npc.planner import plan_need
from agentic_npc.rng import XorShift32, fnv1a32
from agentic_npc import catalog, timeutil


def test_rng_reference_values():
    assert fnv1a32("") == 0x811C9DC5
    assert fnv1a32("a") == 0xE40C292C
    r = XorShift32(1)
    assert [r.next_u32() for _ in range(3)] == [270369, 67634689, 2647435461]
    assert XorShift32(0).state == 0x9E3779B9
    a, b = XorShift32.for_stream(7, "mara"), XorShift32.for_stream(7, "mara")
    assert [a.next_float() for _ in range(5)] == [b.next_float() for _ in range(5)]
    assert 0.0 <= XorShift32(123).next_float() < 1.0


def test_time_helpers():
    assert timeutil.parse_hhmm("23:45") == 1425
    assert timeutil.parse_dtime("D2 01:30") == (2, 90)
    assert timeutil.in_window(30, 1380, 120) and not timeutil.in_window(200, 1380, 120)
    assert timeutil.weekday("sun", 2) == "mon"
    for bad in ("24:00", "7:00", ""):
        with pytest.raises(ValueError):
            timeutil.parse_hhmm(bad)


def test_memory_decay_forget_and_evict():
    ltm = LongTermMemory(capacity=2, decay=0.5)
    ltm.seed("canon", "fact", 1.0)
    new, ev = ltm.reinforce("a", "A", 0.4, "social", 1)
    assert new and ev == []
    _, ev = ltm.reinforce("b", "B", 0.9, None, 2)
    assert ev == ["a"]                      # weakest non-canon evicted, canon kept
    gone = []
    for _ in range(100):
        gone += ltm.decay_tick()
    assert gone == ["b"] and "canon" in ltm.facts
    stm = ShortTermMemory(2)
    for i in range(5):
        stm.add({"i": i})
    assert [x["i"] for x in stm.recent()] == [3, 4]


def test_memory_bonus_capped():
    ltm = LongTermMemory(10, 0.0)
    for i in range(6):
        ltm.reinforce(f"k{i}", "t", 1.0 - 1e-9, "comfort", 0)
    assert ltm.need_bonus("comfort") == pytest.approx(0.3)
    assert ltm.need_bonus("fun") == 0.0


def _brain(world, **over):
    d = load_definition(minimal_def(**over), world)
    return NpcBrain(d, world, seed=3, mode="core")


def test_planner_buys_then_eats_nearby(world):
    b = _brain(world, identity={"display_name": "T", "role": "r", "home": "home_a", "start_place": "bench", "speed": 2.0})
    p = plan_need("hunger", b.d, b.actions, world, "bench", frozenset(), 13 * 60, catalog.core())
    assert [s["action"] for s in p["steps"]] == ["buy_food", "eat"]
    assert p["steps"][0]["place"] in ("noodle_bar", "cafe_counter") and p["steps"][1]["place"] == p["steps"][0]["place"]
    # at 06:30 the noodle bar (11:00-23:00) is closed
    p = plan_need("hunger", b.d, b.actions, world, "bench", frozenset(), 6 * 60 + 30, catalog.core())
    assert p["steps"][0]["place"] == "cafe_counter"
    # already holding food -> just eat, where you stand
    p = plan_need("hunger", b.d, b.actions, world, "bench", frozenset({"has:food"}), 600, catalog.core())
    assert p["steps"] == [{"action": "eat", "place": "bench"}]
    assert plan_need("fun", b.d, b.actions, world, "bench", frozenset(), 600, catalog.core()) is None


def test_planner_respects_private_homes_and_schedule_only(world):
    b = _brain(world, identity={"display_name": "T", "role": "r", "home": "home_a", "speed": 2.0},
               needs={"energy": {"start": 0.1, "decay_per_hour": 0.0, "weight": 1}, "duty": {"start": 0.1, "decay_per_hour": 0.0, "weight": 1}},
               actions={"allowed": ["idle", "sleep", "cook", "eat", "attend_meeting", "tidy"]})
    p = plan_need("energy", b.d, b.actions, world, "bench", frozenset(), 600, catalog.core())
    assert p["steps"] == [{"action": "sleep", "place": "home_a"}]
    p = plan_need("duty", b.d, b.actions, world, "bench", frozenset(), 600, catalog.core())
    assert [s["action"] for s in p["steps"]] == ["tidy"]              # attend_meeting is schedule_only
    assert p["steps"][0]["place"] in ("washers", "home_a")           # nearest public/own chores; never mara_home (private)


def test_utility_math_and_breakdown(world):
    b = _brain(world)
    b.needs["hunger"] = 0.2
    c = b.evaluate(1, 600)
    h = next(x for x in c if x["goal"] == "hunger")["components"]
    assert h["urgency"] == pytest.approx(0.64)
    assert h["base"] == pytest.approx(1.0 * 0.64 * 1.0 * 1.0)
    assert abs(h["jitter"]) <= 0.05
    assert [x["goal"] for x in c] == ["hunger", "idle"]
    assert NpcBrain.pick(c)["goal"] == "hunger"


def test_trait_and_drive_modifiers(world):
    b = _brain(world, needs={"social": {"start": 0.0, "decay_per_hour": 0.0, "weight": 1.0}},
               actions={"allowed": ["idle", "chat"]},
               drives=[{"id": "x", "need": "social", "multiplier": 2.0}])
    b.traits = dict(b.traits, extraversion=0.9)
    comp = next(x for x in b.evaluate(1, 600) if x["goal"] == "social")["components"]
    assert comp["trait_mod"] == pytest.approx(1.4) and comp["drive_mult"] == 2.0
    assert comp["base"] == pytest.approx(2.8)


def test_schedule_priority_and_wraparound(world):
    b = _brain(world, actions={"allowed": ["idle", "buy_food", "eat", "people_watch"]},
               schedule=[{"id": "night", "from": "22:00", "to": "02:00", "place": "bench", "action": "people_watch", "priority": 2.0, "days": ["tue"]}])
    # world starts on a Tuesday: D1 = tue, D2 = wed; 01:00 on D2 still belongs to Tuesday's block
    assert b.schedule_entry(1, 23 * 60)["id"] == "night"
    assert b.schedule_entry(2, 60)["id"] == "night"
    assert b.schedule_entry(2, 23 * 60) is None
    comp = next(x for x in b.evaluate(1, 23 * 60) if x["goal"] == "schedule")["components"]
    assert comp["priority"] == 2.0 and comp["base"] == pytest.approx(0.8 * (0.55 + 0.35 * 0.5) * 2.0)


def test_critical_need_interrupts(world):
    b = _brain(world, identity={"display_name": "T", "role": "r", "home": "home_a", "start_place": "bench", "speed": 2.0},
               actions={"allowed": ["idle", "buy_food", "eat", "people_watch"]},
               needs={"hunger": {"start": 0.9, "decay_per_hour": 0.0, "weight": 1.0}},
               schedule=[{"id": "watch", "from": "06:00", "to": "20:00", "place": "bench", "action": "people_watch"}])
    ev = b.tick(0, 1, 600, {}, [])
    assert ev[0]["type"] == "decide" and ev[0]["goal"] == "schedule"
    b.needs["hunger"] = 0.05
    ev = b.tick(1, 1, 610, {}, [])
    dec = [e for e in ev if e["type"] == "decide"]
    assert dec and dec[0]["reason"] == "critical:hunger" and dec[0]["goal"] == "hunger"


def test_guardrail_never_targets_player(world, monkeypatch):
    b = _brain(world)
    monkeypatch.setattr(b, "_plan_for", lambda cd, e, m: {"steps": [{"action": "idle", "place": "player"}], "cost": 0.0})
    with pytest.raises(GuardrailViolation, match="never seek the player"):
        b.tick(0, 1, 600, {}, [])


def test_bad_mode_and_tick(world):
    d = load_definition(minimal_def(), world)
    with pytest.raises(ValueError):
        NpcBrain(d, world, mode="chaos")
    with pytest.raises(ValueError):
        NpcBrain(d, world, tick_minutes=0)
