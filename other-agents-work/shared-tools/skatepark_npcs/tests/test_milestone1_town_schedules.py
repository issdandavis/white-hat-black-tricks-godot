"""Milestone 1 town schedules: 4 canonical slots, lane/yield invariants, interiors, clip bank."""
import json
import os

import pytest

from skatepark_npcs.town_schedules import BLOCKS, DISTRICTS, TownSchedules, load_bank_ids

SLOTS = ["morning_pre_class", "midday_class_bell_rush", "afternoon_cafe_row_hangout", "dusk_string_lights"]
SETTLED = {"at_spot", "inside", "at_door"}
CAR = [{"id": "c1", "x": -10.0, "z": 5.6, "vx": 8.0}]
CAR_PASSED = [{"id": "c1", "x": 8.0, "z": 5.6, "vx": 8.0}]


@pytest.fixture(scope="module")
def ts():
    return TownSchedules(seed=7)


def test_canonical_slots_and_cast(ts):
    assert BLOCKS == SLOTS
    kinds = [c["kind"] for c in ts.cast]
    assert kinds.count("skater") == 8 and kinds.count("town") == 5
    assert {"marisol", "theo_k", "priya", "gus", "june", "dev", "lena", "nico"} <= set(ts.cast_order)
    assert ts.validate() == []
    assert set(n["district"] for n in ts.nodes.values()) == set(DISTRICTS)


def test_phase_aliases_and_clock_mapping(ts):
    assert ts.canonical_block("morning") == "morning_pre_class"
    assert ts.canonical_block("midday") == "midday_class_bell_rush"
    assert ts.canonical_block("golden_hour") == "afternoon_cafe_row_hangout"
    assert ts.canonical_block("dusk") == "dusk_string_lights"
    assert [ts.slot_for_minute(m) for m in (450, 720, 990, 1170)] == SLOTS
    assert ts.resolve("dusk", 10)["block"] == "dusk_string_lights"


def test_all_npcs_transition_every_slot_and_settle(ts):
    for b in SLOTS:
        moved = 0
        for nid in ts.cast_order:
            a = ts.resolve_npc(nid, b, 0.0)
            z = ts.resolve_npc(nid, b, 300.0)
            if a["route_id"].split(">")[0] != a["route_id"].split(">")[1]:
                moved += 1
            assert z["state"] in SETTLED, (b, nid, z["state"])
            assert z["district"] in DISTRICTS and z["zone"]
        assert moved >= 5, b


def test_busy_spot_shifts_per_slot(ts):
    def count(b, districts):
        return sum(1 for n in ts.resolve(b, 300.0)["npcs"] if n["district"] in districts)
    assert count("morning_pre_class", {"harbor_skatepark"}) >= 4
    assert count("midday_class_bell_rush", {"front_st_corridor", "cafe_row"}) >= 5
    assert count("afternoon_cafe_row_hangout", {"cafe_row"}) >= 7
    assert count("dusk_string_lights", {"harbor_skatepark"}) >= 6


def test_deterministic_for_stream_replay(ts):
    a = TownSchedules(seed=7)
    b = TownSchedules(seed=7)
    fa, fb = a.replay_day(5.0), b.replay_day(5.0)
    assert json.dumps(fa, sort_keys=True) == json.dumps(fb, sort_keys=True)
    assert TownSchedules.state_hash(fa) == TownSchedules.state_hash(fb)
    assert TownSchedules.state_hash(TownSchedules(seed=8).replay_day(5.0)) != TownSchedules.state_hash(fa)
    # departure offsets come from for_stream: bounded by tuning
    for n in ts.resolve(SLOTS[1], 0.0)["npcs"]:
        assert 0.0 <= n["depart_s"] <= ts.tuning["depart_jitter_s"]


def test_sidewalk_only_outside_crosswalks(ts):
    viol = 0
    crossings = 0
    for b in SLOTS:
        for k in range(0, 601):
            for n in ts.resolve(b, k * 0.5)["npcs"]:
                if ts.on_carriageway_outside_crosswalk(n["frame"], *n["pos"]):
                    viol += 1
                if n["on_crosswalk"]:
                    crossings += 1
                    assert abs(n["pos"][0] - (-0.5)) <= 1.6
    assert viol == 0
    assert crossings > 0


def test_crosswalk_yield_and_resume(ts):
    w = ts.resolve_npc("ada_commuter", "midday_class_bell_rush", 12.0, CAR)
    assert w["state"] == "crosswalk_wait" and w["yielding"] and w["yield_vehicle"] == "c1"
    assert w["pos"][1] <= 0.0 or w["pos"][1] >= 9.0   # held at a kerb, not in the lane
    free = ts.resolve_npc("ada_commuter", "midday_class_bell_rush", 12.0, [])
    assert free["state"] == "crossing"
    resumed = ts.resolve_npc("ada_commuter", "midday_class_bell_rush", 12.0, CAR_PASSED)
    assert resumed["state"] != "crosswalk_wait" and not resumed["yielding"]
    far = ts.resolve_npc("ada_commuter", "midday_class_bell_rush", 12.0,
                         [{"id": "c2", "x": -40.0, "z": 5.6, "vx": 8.0}])
    assert far["state"] == "crossing"


def test_yield_never_puts_waiting_npc_on_road(ts):
    for b in SLOTS:
        for k in range(0, 301):
            for n in ts.resolve(b, float(k), CAR)["npcs"]:
                if n["state"] == "crosswalk_wait":
                    assert not ts.on_carriageway_outside_crosswalk(n["frame"], *n["pos"])
                    assert not (0.0 < n["pos"][1] < 9.0)


def test_interior_entry_exit_occupancy(ts):
    # midday: cafe + pawn occupied by NPCs
    occ = ts.resolve("midday_class_bell_rush", 300.0)["interior_occupancy"]
    assert "cafe_row_coffee" in occ and "harbor_pawn" in occ
    # someone enters the cafe: see entering -> inside, and later leaves: inside -> exiting/outside
    seen_enter = seen_inside = seen_exit = False
    for nid in ts.cast_order:
        prev = None
        for b in SLOTS:
            for k in range(0, 301):
                n = ts.resolve_npc(nid, b, float(k))
                if n["state"] == "entering":
                    seen_enter = True
                if n["state"] == "inside":
                    seen_inside = True
                    assert n["interior"] in ("cafe_row_coffee", "harbor_pawn", "skatepark")
                    assert n["frame"] in ("interior_local", "park_local")
                if prev == "inside" and n["state"] != "inside":
                    seen_exit = True
                prev = n["state"]
    assert seen_enter and seen_inside and seen_exit


def test_every_clip_in_146_bank(ts):
    bank = load_bank_ids()
    assert len(set(bank)) == 146
    used = set(ts.cfg["clips"].values())
    for c in ts.cast:
        for b in SLOTS:
            used.add(c["schedule"][b]["clip"])
    for b in SLOTS:
        for k in range(0, 61):
            for n in ts.resolve(b, k * 5.0, CAR)["npcs"]:
                used.add(n["animation_clip_id"])
    assert used <= set(bank), used - set(bank)


def test_park_reactions_delegate_to_existing_engine(ts):
    from skatepark_npcs import SkateparkNPCEngine
    eng = SkateparkNPCEngine(seed=7, time_of_day="morning")
    rec = ts.delegate_park_reaction(eng, {"type": "trick_landed", "t": 5, "trick": "kickflip",
                                          "zone": "bowl_lip", "air_height": 0.6, "cleanliness": 0.9})
    assert "reactions" in rec
    dusk = ts.resolve("dusk_string_lights", 300.0)["npcs"]
    assert any(n["reaction_delegate"] == "skatepark" for n in dusk)


def test_exported_json_matches_data(ts):
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data",
                     "milestone1_town_schedules.json")
    assert json.load(open(p)) == ts.cfg
