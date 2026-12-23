import json
import re

import pytest

from conftest import EXAMPLES, TOOL, minimal_def
from agentic_npc import (SCHEMA_PATH, WORLD_SCHEMA_PATH, DefinitionError, instantiate_archetype, list_archetypes,
                         load_definition, load_schema, validate_definition)
from agentic_npc.catalog import load_catalog
from agentic_npc.jsonschema_lite import validate as jv


def errors(issues):
    return [i for i in issues if i.severity == "error"]


def msgs(issues):
    return " | ".join(f"{i.path}: {i.message}" for i in issues)


# ---------------------------------------------------------------- jsonschema_lite
def test_lite_validator_keywords():
    s = {"type": "object", "required": ["a"], "additionalProperties": False,
         "properties": {"a": {"$ref": "#/$defs/n"}, "b": {"enum": ["x", "y"]}, "c": {"const": True},
                        "d": {"type": "array", "items": {"type": "string", "pattern": "^q"}, "uniqueItems": True, "maxItems": 2},
                        "e": {"type": "string", "minLength": 2, "maxLength": 3}},
         "$defs": {"n": {"type": "number", "minimum": 0, "maximum": 1}}}
    assert jv({"a": 0.5}, s) == []
    out = msgs(jv({"a": 2, "b": "z", "c": False, "d": ["qa", "qa", "x"], "e": "toolong", "zz": 1}, s))
    for frag in ["must be <= 1", "must be one of", "must be True", "duplicate item", "does not match pattern",
                 "allows at most 2", "at most 3 characters", "unknown field 'zz'"]:
        assert frag in out, frag
    assert "missing required field 'a'" in msgs(jv({}, s))
    assert "expected number" in msgs(jv({"a": True}, s))  # bools are not numbers


def test_schema_files_are_valid_json_and_needs_match_catalog():
    s = load_schema()
    json.loads(WORLD_SCHEMA_PATH.read_text())
    pat = list(s["properties"]["needs"]["patternProperties"])[0]
    cat_needs = load_catalog()["needs"]
    for n in cat_needs:
        assert re.match(pat, n)
    assert not re.match(pat, "mana")
    assert set(re.findall(r"[a-z]+", pat)) == set(cat_needs)


def test_cross_check_with_real_jsonschema_if_installed():
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads(SCHEMA_PATH.read_text())
    for f in EXAMPLES.glob("*.json"):
        jsonschema.validate(json.loads(f.read_text()), schema)


# ---------------------------------------------------------------- starter content
@pytest.mark.parametrize("name", ["mara", "theo", "ines"])
def test_starter_definitions_are_clean(name, world):
    issues = validate_definition(EXAMPLES / f"{name}.json", world)
    assert issues == [], msgs(issues)


def test_starter_names_come_from_the_docs():
    names = {json.loads(f.read_text())["identity"]["display_name"] for f in EXAMPLES.glob("*.json")}
    assert names == {"Mara", "Theo*", "Ines*"}
    theo = json.loads((EXAMPLES / "theo.json").read_text())
    assert theo["identity"]["placeholder"] is True and "mock_epic" == theo["dialogue"]["style"]["humor"]


@pytest.mark.parametrize("arch", [a["archetype_id"] for a in list_archetypes()])
def test_every_archetype_instantiates(arch):
    d = instantiate_archetype(arch, f"x_{arch}", "X*", params={"home": "home_a"})
    assert d["archetype"] == arch and d["identity"]["display_name"] == "X*"
    assert errors(validate_definition(d)) == []


def test_archetype_errors_are_clear():
    with pytest.raises(DefinitionError, match="unknown archetype 'wizard'"):
        instantiate_archetype("wizard", "a", "A")
    with pytest.raises(DefinitionError, match="unknown param"):
        instantiate_archetype("barista", "a", "A", params={"colour": "red"})
    d = instantiate_archetype("barista", "a", "A", overrides={"personality.traits.extraversion": 0.95})
    assert d["personality"]["traits"]["extraversion"] == 0.95
    with pytest.raises(DefinitionError, match="must be <= 1"):
        instantiate_archetype("barista", "a", "A", overrides={"personality.traits.extraversion": 1.5})


# ---------------------------------------------------------------- semantic checks
def test_minimal_definition_ok_and_defaults_filled():
    d = load_definition(minimal_def())
    assert d["guardrails"]["never_seek_player"] is True
    assert d["tuning"]["randomness"] == 0.05 and d["identity"]["placeholder"] is False


@pytest.mark.parametrize("patch,expect", [
    (lambda d: d.pop("identity"), "missing required field 'identity'"),
    (lambda d: d.update(colour="red"), "unknown field 'colour'"),
    (lambda d: d["personality"]["traits"].update(openness=1.2), "must be <= 1"),
    (lambda d: d["needs"].update(mana={"start": 1, "decay_per_hour": 0, "weight": 1}), "unknown field 'mana'"),
    (lambda d: d.update(id="Bad Id"), "does not match pattern"),
    (lambda d: d["actions"].update(allowed=["buy_food", "eat"]), "must include 'idle'"),
    (lambda d: d["actions"]["allowed"].append("teleport"), "unknown action 'teleport'"),
    (lambda d: d["actions"]["allowed"].append("work_shift"), "identity.job is required"),
    (lambda d: (d["identity"].pop("home"), d["actions"]["allowed"].append("sleep")), "identity.home is required"),
    (lambda d: d.update(schedule=[{"from": "09:00", "to": "12:00", "place": "cafe_counter", "action": "read"}]), "not in actions.allowed"),
    (lambda d: d.update(schedule=[{"from": "09:00", "to": "12:00", "place": "x", "action": "eat"}]), "has preconditions"),
    (lambda d: d.update(schedule=[{"from": "09:00", "to": "12:00", "place": "x", "action": "idle"},
                                  {"from": "11:00", "to": "13:00", "place": "y", "action": "idle"}]), "overlaps schedule[0]"),
    (lambda d: d.update(schedule=[{"from": "22:00", "to": "02:00", "place": "x", "action": "idle"},
                                  {"from": "01:00", "to": "03:00", "place": "y", "action": "idle"}]), "overlaps"),
    (lambda d: d.update(schedule=[{"from": "25:00", "to": "02:00", "place": "x", "action": "idle"}]), "does not match pattern"),
    (lambda d: d.update(relationships=[{"target": "tester", "affinity": 0, "familiarity": 0}]), "with itself"),
    (lambda d: d.update(relationships=[{"target": "a", "affinity": 0, "familiarity": 0}] * 2), "duplicate relationship"),
    (lambda d: d.update(knowledge=[{"key": "k", "fact": "f", "importance": 0.5}] * 2), "duplicate knowledge key"),
    (lambda d: d["dialogue"]["lines"].update(idle=["Hi {player}!"]), "unknown template field '{player}'"),
    (lambda d: (d["dialogue"]["style"].update(taboo=["loser"]), d["dialogue"]["lines"].update(idle=["You loser."])), "taboo word 'loser'"),
    (lambda d: d.update(guardrails={"never_seek_player": False}), "must be True"),
])
def test_bad_definitions_report_clear_errors(patch, expect):
    d = minimal_def()
    patch(d)
    issues = validate_definition(d)
    assert errors(issues), "expected an error"
    assert expect in msgs(issues)
    with pytest.raises(DefinitionError) as ei:
        load_definition(d)
    assert expect in str(ei.value)


def test_taboo_is_whole_word():
    d = minimal_def()
    d["dialogue"]["style"]["taboo"] = ["loser"]
    d["dialogue"]["lines"]["idle"] = ["Closers ride the last bus."]
    assert errors(validate_definition(d)) == []


def test_world_checks(world):
    d = minimal_def(schedule=[{"from": "09:00", "to": "10:00", "place": "atlantis", "action": "idle"}])
    assert "not in world 'harbor_end_slice'" in msgs(validate_definition(d, world))
    d = minimal_def(schedule=[{"from": "09:00", "to": "10:00", "place": "mara_home", "action": "idle"}])
    assert "private home" in msgs(validate_definition(d, world))
    d = minimal_def(identity={"display_name": "T", "role": "r", "home": "home_a", "job": "barista"},
                    actions={"allowed": ["idle", "work_shift"]},
                    schedule=[{"from": "09:00", "to": "10:00", "place": "bench", "action": "work_shift"}])
    assert "does not afford 'work:barista'" in msgs(validate_definition(d, world))
    d = minimal_def(needs={"fun": {"start": 0.5, "decay_per_hour": 0.1, "weight": 1}})
    w = [i for i in validate_definition(d, world) if i.severity == "warning"]
    assert any("restore 'fun'" in i.message for i in w)


def test_file_errors(tmp_path):
    p = tmp_path / "broken.json"
    p.write_text('{"id": "x",\n  oops }')
    with pytest.raises(DefinitionError, match="invalid JSON"):
        load_definition(p)
    with pytest.raises(DefinitionError, match="not found"):
        load_definition(tmp_path / "nope.json")


def test_world_validation(tmp_path):
    from agentic_npc import World
    bad = {"schema_version": "1.0", "id": "w", "places": [{"id": "a", "pos": [0, 0], "affords": []}, {"id": "a", "pos": [1, 1], "affords": []}],
           "events": [{"id": "e", "type": "rain", "from": "D1 10:00", "to": "D1 09:00", "places": ["zz"]}]}
    with pytest.raises(DefinitionError) as ei:
        World(bad)
    s = str(ei.value)
    assert "duplicate place id 'a'" in s and "must be after" in s and "unknown place 'zz'" in s
