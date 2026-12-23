"""Smart objects (world "objects"): advertise affordances, hours, capacity, per-day caps, need effects, intents, determinism."""
import copy
import json

import pytest

from agentic_npc import DefinitionError, GuardrailViolation, NpcBrain, World, simulate, load_definitions
from agentic_npc.brain import check_intent
from conftest import minimal_def

PIER = {"id": "pier", "pos": [0, 0], "affords": ["outdoors"]}
HUT = {"id": "hut", "pos": [30, 0], "affords": ["shelter"], "hours": ["09:00", "19:00"]}
HOME = {"id": "home_x", "pos": [60, 0], "affords": ["bed", "kitchen"], "indoor": True, "private": True}


def world_data(objects, places=None):
    return {"schema_version": "1.0", "id": "so_test", "places": places or [PIER, HUT, HOME], "objects": objects}


def obj(oid="clock", place="pier", aff="clock_service", **kw):
    return {"id": oid, "place": place, "advertises": [{"affordance": aff}], **kw}


def keeper(**over):
    d = minimal_def(id="keeper", **over)
    d["identity"].update({"home": "home_x", "start_place": "home_x"})
    d["needs"] = {"duty": {"start": 0.4, "decay_per_hour": 0.05, "weight": 1.0}, "energy": {"start": 0.9, "decay_per_hour": 0.01, "weight": 0.5}}
    d["actions"] = {"allowed": ["idle", "sleep", "wind"], "custom": [
        {"id": "wind", "affordance": "clock_service", "cost": 1.0, "needs": {"duty": 0.6}, "min_ticks": 2, "max_ticks": 4}]}
    d["schedule"] = []
    d["tuning"] = {"randomness": 0.0}
    return d


# ------------------------------------------------------------------ world data
def test_world_without_objects_is_unchanged():
    w = World.load()
    assert w.objects == {} and w.can_use("cafe_counter", "food_counter", 700)


def test_objects_validate_places_ids_and_player():
    with pytest.raises(DefinitionError, match="unknown place"):
        World(world_data([obj(place="nowhere")]))
    with pytest.raises(DefinitionError, match="duplicate object id"):
        World(world_data([obj(), obj()]))
    with pytest.raises(DefinitionError, match="player"):
        World(world_data([obj(aff="player")]))
    with pytest.raises(DefinitionError, match="player"):
        World(world_data([obj(oid="jules_seat")]))
    with pytest.raises(DefinitionError):
        World(world_data([{"id": "x", "place": "pier", "advertises": []}]))      # schema: at least one advertisement


def test_static_affords_includes_objects_but_can_use_checks_hours():
    w = World(world_data([obj(hours=["10:00", "12:00"])]))
    assert w.affords("pier", "clock_service") and w.object_only("pier", "clock_service")
    assert not w.base_affords("pier", "clock_service")
    assert not w.can_use("pier", "clock_service", 9 * 60) and w.can_use("pier", "clock_service", 10 * 60 + 30)
    assert w.can_use("pier", "outdoors", 3 * 60)        # base affordance is unaffected by objects


def test_capacity_claim_release_and_uses_per_day():
    w = World(world_data([obj(capacity=2, uses_per_day=3)]))
    a = w.claim("pier", "clock_service", 600, "a")
    b = w.claim("pier", "clock_service", 600, "b")
    assert a and b and w.claim("pier", "clock_service", 600, "c") is None      # full
    w.release("clock", "a")
    assert w.claim("pier", "clock_service", 600, "c")                           # a seat freed ... (3rd use of the day)
    w.release("clock", "b")
    assert w.claim("pier", "clock_service", 600, "d") is None                   # daily cap (3) reached
    w.set_time(2)
    assert w.claim("pier", "clock_service", 600, "d")                           # new day, counter reset
    w.reset_runtime()
    assert w.uses_today("clock") == 0 and not w.occupants["clock"]


def test_priority_picks_best_object_then_id():
    w = World(world_data([obj("b_clock", priority=1.0), obj("a_clock"), obj("c_clock", priority=1.0)]))
    assert w.claim("pier", "clock_service", 600, "n")["id"] == "b_clock"


# ------------------------------------------------------------------ brain
def run(defn, w, ticks=96, seed=3, start="D1 06:00", mode="core", record_intents=True):
    return simulate(load_definitions([defn], w) if False else [__norm(defn, w)], w, ticks=ticks, seed=seed, mode=mode, start=start,
                    record_intents=record_intents)


def __norm(defn, w):
    from agentic_npc.definition import normalize, validate_definition
    errs = [i for i in validate_definition(defn, w) if i.severity == "error"]
    assert not errs, errs
    return normalize(defn)


def test_scheduled_object_action_uses_object_and_reports_it():
    d = keeper()
    d["schedule"] = [{"id": "w", "from": "08:00", "to": "12:00", "place": "pier", "action": "wind"}]
    w = World(world_data([obj(engine_object="tide_clock")]))
    log = run(d, w, ticks=72, start="D1 06:00")
    uses = [e for e in log["events"] if e["type"] == "use_object"]
    assert uses and all(e["object"] == "clock" and e["place"] == "pier" for e in uses)
    acts = [e for e in log["events"] if e["type"] == "act" and e["action"] == "wind"]
    assert acts and all(e["object"] == "clock" for e in acts)
    its = [i["intent"] for i in log["intents"] if i["intent"].get("action") == "wind"]
    assert its and all(i["object"] == "clock" and i["engine_object"] == "tide_clock" for i in its)
    ends = [e for e in log["events"] if e["type"] == "act_end" and e["action"] == "wind"]
    assert ends and all(e["object"] == "clock" for e in ends)


def test_object_only_action_is_infeasible_when_closed_and_never_scheduled_then():
    d = keeper()
    d["schedule"] = [{"id": "w", "from": "06:00", "to": "12:00", "place": "pier", "action": "wind"}]
    w = World(world_data([obj(hours=["10:00", "12:00"])]))
    log = run(d, w, ticks=36, start="D1 06:00")
    starts = [e["t"] for e in log["events"] if e["type"] == "use_object"]
    assert starts and all(t >= "D1 10:00" for t in starts)       # nothing before the object opens
    assert not [e for e in log["events"] if e["type"] == "blocked"]


def test_capacity_shared_between_npcs_and_deterministic():
    d1, d2 = keeper(), keeper()
    d2["id"] = "keeper2"
    for d in (d1, d2):
        d["schedule"] = [{"id": "w", "from": "06:00", "to": "12:00", "place": "pier", "action": "wind"}]
    w = World(world_data([obj(capacity=1)]))
    defs = [__norm(d1, w), __norm(d2, w)]
    log = simulate(defs, w, ticks=72, seed=5, mode="core")
    occ = {}
    live = {}
    for e in log["events"]:
        if e["type"] == "use_object":
            live[e["npc"]] = e["object"]
        if e["type"] == "act_end" and e["npc"] in live:
            live.pop(e["npc"])
        occ[e["tick"]] = max(occ.get(e["tick"], 0), len(live))
    assert max(occ.values()) <= 1
    again = simulate(defs, w, ticks=72, seed=5, mode="core")     # same World object reused: runtime state was reset
    assert json.dumps(log["events"], sort_keys=True) == json.dumps(again["events"], sort_keys=True)


def test_need_effects_applied_while_using_object():
    d = keeper()
    d["schedule"] = [{"id": "w", "from": "06:00", "to": "12:00", "place": "pier", "action": "wind"}]
    plain = World(world_data([obj()]))
    boosted = World(world_data([{"id": "clock", "place": "pier", "advertises": [{"affordance": "clock_service", "mult": {"duty": 2.0}, "needs": {"duty": 0.1}}]}]))
    d["identity"]["start_place"] = "pier"
    a = run(d, plain, ticks=3)["final"]["keeper"]["needs"]["duty"]
    b = run(d, boosted, ticks=3)["final"]["keeper"]["needs"]["duty"]
    assert b > a


def test_race_for_last_object_blocks_instead_of_using_nothing():
    w = World(world_data([obj(capacity=1)]))
    b = NpcBrain(__norm(keeper(), w), w, seed=1, mode="core")
    w.claim("pier", "clock_service", 600, "intruder")          # somebody else holds the only clock
    b.location = "pier"
    b.plan = [{"action": "wind", "place": "pier"}]
    b.goal, b.step_idx, b.step_ticks = "duty", 0, 0
    ev = []
    b._execute(0, 1, 600, {}, lambda typ, **kw: ev.append({"type": typ, **kw}))
    assert any(e["type"] == "blocked" for e in ev) and b.plan is None and b.obj is None and not b.doing


def test_object_released_when_interrupted_or_done():
    d = keeper()
    d["schedule"] = [{"id": "w", "from": "06:00", "to": "07:00", "place": "pier", "action": "wind"}]
    w = World(world_data([obj()]))
    simulate([__norm(d, w)], w, ticks=60, seed=2, mode="core")
    assert not w.occupants["clock"]            # nobody is left holding it after the run


def test_forged_intent_with_object_naming_player_still_rejected():
    w = World(world_data([obj()]))
    with pytest.raises(GuardrailViolation):
        check_intent({"type": "play", "gesture": "sit", "marker": "jules_clock", "object": "clock"}, w)


def test_full_mode_and_core_mode_both_run_with_objects():
    d = keeper()
    d["schedule"] = [{"id": "w", "from": "08:00", "to": "12:00", "place": "pier", "action": "wind"}]
    w = World(world_data([obj()]))
    for mode in ("core", "full"):
        log = run(d, w, ticks=60, mode=mode)
        assert any(e["type"] == "use_object" for e in log["events"])
