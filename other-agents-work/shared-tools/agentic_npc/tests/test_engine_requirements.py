"""Gamer Grok's engine requirements: HARD RULE (never follow Jules), the game-facing intent API,
world_build's archetype-ref contract, and the real godot_slice clock/zone/marker names."""
import copy
import json
import re
from pathlib import Path

import pytest

from conftest import EXAMPLES, TOOL

SLICE = Path("/workspace/college-hacker-game/godot_slice/scripts")


def _errors(d, world=None):
    from agentic_npc import validate_definition
    return [i for i in validate_definition(d, world) if i.severity == "error"]


# ---------------------------------------------------------------- HARD RULE: never follow Jules
FOLLOW_CASES = {
    "schedule place player": lambda d: d["schedule"][0].__setitem__("place", "player"),
    "schedule place jules": lambda d: d["schedule"][0].__setitem__("place", "jules"),
    "home is the player": lambda d: d["identity"].__setitem__("home", "player"),
    "start_place player": lambda d: d["identity"].__setitem__("start_place", "the_player"),
    "custom follow action": lambda d: d["actions"].__setitem__("custom", [
        {"id": "follow_jules", "label": "tags along", "cost": 1.0, "needs": {"social": 0.2}}]),
    "custom chase tag": lambda d: d["actions"].__setitem__("custom", [
        {"id": "hang_out", "label": "hangs", "cost": 1.0, "needs": {"social": 0.2}, "tags": ["chase"]}]),
    "affordance is the player": lambda d: d["actions"].__setitem__("custom", [
        {"id": "hang_out", "label": "hangs", "cost": 1.0, "needs": {"social": 0.2}, "affordance": "player"}]),
    "post fact near player": lambda d: d["actions"].__setitem__("custom", [
        {"id": "hang_out", "label": "hangs", "cost": 1.0, "needs": {"social": 0.2}, "post": ["near:player"]}]),
    "drive follow_player": lambda d: d.__setitem__("drives", [{"id": "follow_player", "need": "social", "weight": 1.0}]),
    "guardrail turned off": lambda d: d["guardrails"].__setitem__("never_seek_player", False),
}


@pytest.mark.parametrize("case", sorted(FOLLOW_CASES))
def test_follow_player_definitions_fail_validation(mara_raw, world, case):
    d = copy.deepcopy(mara_raw)
    d.setdefault("guardrails", {})
    FOLLOW_CASES[case](d)
    errs = _errors(d, world)
    assert errs, f"{case}: expected a validation error"
    assert any("player" in e.message.lower() or "never" in e.message.lower() for e in errs), errs


def test_follow_player_fails_cli_validate(tmp_path, mara_raw):
    import subprocess
    import sys
    d = copy.deepcopy(mara_raw)
    d["schedule"][0]["place"] = "player"
    p = tmp_path / "bad.json"
    p.write_text(json.dumps(d))
    r = subprocess.run([sys.executable, str(TOOL / "npc"), "validate", str(p)], capture_output=True, text=True, timeout=60)
    assert r.returncode != 0
    assert "never follow" in (r.stdout + r.stderr).lower()


def test_real_words_do_not_trip_the_follow_rule(mara_raw, world):
    d = copy.deepcopy(mara_raw)
    d["actions"]["custom"] = [{"id": "retail_shift", "label": "restocks", "cost": 1.0, "needs": {"duty": 0.2}}]
    d["actions"]["allowed"] = sorted(set(d["actions"]["allowed"]) | {"retail_shift"})
    assert not [e for e in _errors(d, world) if "never follow" in e.message]


def test_examples_pass_the_hard_rule(world):
    from agentic_npc import follow_player_issues, load_definitions
    for d in load_definitions([EXAMPLES], world):
        assert follow_player_issues(d) == []


def test_world_place_named_player_fails(tmp_path):
    from agentic_npc import World
    from agentic_npc.errors import DefinitionError
    data = json.loads((TOOL / "agentic_npc/data/worlds/harbor_end_slice.json").read_text())
    data["places"][0]["id"] = "player"
    p = tmp_path / "w.json"
    p.write_text(json.dumps(data))
    with pytest.raises((DefinitionError, ValueError)):
        World.load(p)


def test_planner_output_targeting_player_is_rejected(world):
    from agentic_npc import validate_plan
    assert validate_plan([{"action": "eat", "place": "cafe_table"}], world) == []
    assert validate_plan([{"action": "chat", "place": "player"}], world)
    assert validate_plan([{"action": "chat", "place": "jules"}], world)
    assert validate_plan([{"action": "follow_player", "place": "bench"}], world)
    assert validate_plan([{"action": "chat", "place": "bench", "target": "player"}], world)
    assert validate_plan([{"action": "chat", "place": "nowhere"}], world)


def test_brain_refuses_a_forged_player_plan(defs, world):
    from agentic_npc import NpcBrain
    from agentic_npc.errors import GuardrailViolation
    b = NpcBrain(defs[0], world, seed=1, mode="core")
    with pytest.raises(GuardrailViolation):
        b._guard([{"action": "chat", "place": "player"}])


# ---------------------------------------------------------------- intents (brain.tick API)
def test_intents_are_the_four_kinds_and_never_the_player(defs, world):
    from agentic_npc import simulate
    log = simulate(defs, world, ticks=288, seed=7, mode="core", record_intents=True)
    kinds = {i["intent"]["type"] for i in log["intents"]}
    assert kinds <= {"go_to", "talk_to", "play", "idle"}
    assert {"go_to", "play", "idle"} <= kinds
    for i in log["intents"]:
        it = i["intent"]
        assert world.has(it.get("place", "cafe_table"))
        assert "player" not in json.dumps(it).lower() and "jules" not in json.dumps(it).lower()


def test_talk_to_picks_nearby_npc_never_player(defs, world):
    from agentic_npc import NpcBrain
    from agentic_npc.brain import check_intent
    from agentic_npc.errors import GuardrailViolation
    mara = next(d for d in defs if d["id"] == "mara")
    b = NpcBrain(mara, world, seed=1, mode="core")
    b.plan, b.doing = None, "chat"
    assert b.intent(["player", "jules", "theo"]) == {"type": "talk_to", "id": "theo", "marker": world.engine_spot(b.location), "action": "chat"}
    assert b.intent(["player", "Jules"])["type"] != "talk_to"
    for bad in ({"type": "go_to", "marker": "player", "place": "player"}, {"type": "talk_to", "id": "jules", "marker": "bench"},
                {"type": "follow", "marker": "bench"}):
        with pytest.raises(GuardrailViolation):
            check_intent(bad, world)


def test_intents_deterministic(defs, world):
    from agentic_npc import simulate
    a = simulate(defs, world, ticks=144, seed=3, mode="core", record_intents=True)["intents"]
    b = simulate(defs, world, ticks=144, seed=3, mode="core", record_intents=True)["intents"]
    assert a == b


# ---------------------------------------------------------------- world_build contract
def test_list_archetypes_contract_is_stable():
    import agentic_npc
    arch = agentic_npc.list_archetypes()
    ids = [a["archetype_id"] for a in arch]
    assert ids == sorted(ids)
    assert {"barista", "bus_driver", "jogger", "librarian", "neighbor", "shopkeeper", "student"} <= set(ids)
    for a in arch:
        assert re.fullmatch(r"[a-z][a-z0-9_]*", a["archetype_id"])
        assert "." not in a["archetype_id"]


def test_archetype_refs_with_variants():
    from agentic_npc import instantiate_archetype, parse_archetype_ref, validate_definition
    from agentic_npc.errors import DefinitionError
    assert parse_archetype_ref("student.skater") == ("student", "skater")
    assert parse_archetype_ref("barista") == ("barista", None)
    for bad in ("Student", "student.", ".skater", "student.skater.x", ""):
        with pytest.raises(DefinitionError):
            parse_archetype_ref(bad)
    d = instantiate_archetype("student.skater", "kid1", "Kid", {"home": "apt_3a"})
    assert d["archetype"] == "student" and d["variant"] == "skater"
    assert not [i for i in validate_definition(d) if i.severity == "error"]


def test_world_build_demo_refs_resolve():
    import agentic_npc
    snap = Path("/workspace/shared-tools/world_build/demo/demo_output/world/snapshots/demo_final.json")
    if not snap.exists():
        pytest.skip("world_build demo output not present")
    ids = {a["archetype_id"] for a in agentic_npc.list_archetypes()}
    refs = set(re.findall(r'"archetype":\s*"([^"]+)"', snap.read_text()))
    assert refs
    for r in refs:
        assert agentic_npc.parse_archetype_ref(r)[0] in ids, r


# ---------------------------------------------------------------- godot_slice names (read-only)
def test_day_night_clock_api_matches():
    src = SLICE / "day_night.gd"
    if not src.exists():
        pytest.skip("godot_slice not present")
    t = src.read_text()
    assert re.search(r"^class_name DayNight", t, re.M)
    assert re.search(r"^var minute\s*:=", t, re.M) and re.search(r"^var day\s*:=", t, re.M)
    assert "minute -= 1440.0" in t and "day += 1" in t   # minute-of-day 0..1440, day counts up from 1
    brain = (Path("/workspace/college-hacker-game/tools/agentic_npc_godot/addons/agentic_npc/npc_brain.gd")).read_text()
    assert 'c.get("day")' in brain and 'c.get("minute")' in brain


def _districts():
    t = (SLICE / "town_data.gd").read_text()
    line = next(l for l in t.splitlines() if l.startswith("const DISTRICTS"))
    rows = re.findall(r'\["[^"]*",\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+),\s*(-?[\d.]+),\s*"[^"]*",\s*"([a-z]+)"', line)
    return [(float(a), float(b), float(c), float(d), z) for a, b, c, d, z in rows]


def test_world_zones_match_town_data(world):
    if not (SLICE / "town_data.gd").exists():
        pytest.skip("godot_slice not present")
    ds = _districts()
    assert {z for *_, z in ds} >= {"caferow", "downtown", "heights"}
    for pid, p in world.places.items():
        if p.get("area") is None or "pos" not in p:
            continue
        x, z = p["pos"][0], p["pos"][-1]
        inside = [zz for x0, z0, x1, z1, zz in ds if x0 <= x <= x1 and z0 <= z <= z1]
        if inside:
            assert p["area"] in inside, f"{pid} at {p['pos']} is in {inside}, world says {p['area']}"
        else:
            assert p["area"] in {zz for *_, zz in ds}


def test_world_markers_exist_in_godot_slice(world):
    if not SLICE.exists():
        pytest.skip("godot_slice not present")
    src = "".join(f.read_text() for f in SLICE.glob("*.gd"))
    missing = [world.engine_spot(p) for p in world.places if f'"{world.engine_spot(p)}"' not in src]
    assert not missing, f"engine_spot markers not found in godot_slice scripts: {missing}"
