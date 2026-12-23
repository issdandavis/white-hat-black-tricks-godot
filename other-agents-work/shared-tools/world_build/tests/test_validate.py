import json
import os

import pytest

from world_build import BadInput
from world_build import validate as V
from world_build import npc_refs
from conftest import place


def rules_of(issues, rule):
    return [i for i in issues if i["rule"] == rule]


def test_clean_world_validates(world):
    world.claim("a", "r0_0")
    world.submit("a", [place(5, 5), {"type": "paint_zone", "zone": "grass", "rect": [0, 0, 20, 20]}])
    issues = V.validate_snapshot(world, world.snapshot(write=False))
    assert V.summarize(issues)["ok"], issues


def test_path_ports_across_borders(world):
    world.claim("a", "r0_0")
    world.claim("b", "r1_0")
    world.submit("a", {"type": "add_path", "id": "west_road", "kind": "road", "width": 4,
                       "points": [[2, 10], [20, 10]]})
    iss = V.validate_snapshot(world, world.snapshot(write=False))
    assert rules_of(iss, "path_port")[0]["severity"] == "warning"  # neighbour not built yet
    world.release("a", seams_only=True)
    world.submit("b", place(35, 5))  # neighbour now has content but no matching road
    assert rules_of(V.validate_snapshot(world, world.snapshot(write=False)), "path_port")[0]["severity"] == "error"
    world.submit("b", {"type": "add_path", "id": "east_road", "kind": "footpath", "width": 4,
                       "points": [[20.3, 10], [38, 10]]})
    world.submit("b", {"type": "add_path", "id": "spur", "kind": "road", "width": 4,
                       "points": [[30, 10], [30, 20]]})
    iss = V.validate_snapshot(world, world.snapshot(write=False))
    assert not [i for i in rules_of(iss, "path_port") if i["region"] == "r0_0"]
    assert rules_of(iss, "path_kind")  # road meets footpath
    # south end of the spur sits on the r1_0/r1_1 border with nothing below
    assert any(i["id"] == "spur" for i in rules_of(iss, "path_port"))


def test_path_leaving_world_is_warning(world):
    world.claim("a", "r0_0")
    world.submit("a", {"type": "add_path", "points": [[0, 10], [10, 10]]})
    iss = V.validate_snapshot(world, world.snapshot(write=False))
    assert rules_of(iss, "path_leaves_world")[0]["severity"] == "warning"


def test_total_npc_budget_and_soft_checks(world):
    for i, r in enumerate(["r0_0", "r1_0"]):
        world.claim(f"a{i}", r)
        x = 5 + 20 * i
        world.submit(f"a{i}", {"type": "spawn_npc", "archetype": "student", "pos": [x, 5], "count": 4})
    world.submit("a0", place(5, 5))
    world.submit("a0", {"type": "add_path", "points": [[3, 5], [8, 5]], "width": 2})
    iss = V.validate_snapshot(world, world.snapshot(write=False))
    assert any("total budget 6" in i["message"] for i in rules_of(iss, "npc_budget"))
    assert rules_of(iss, "npc_inside_prop") and rules_of(iss, "blocks_path")


def test_missing_asset_and_duplicate_ids_in_snapshot(world, assets_dir):
    world.claim("a", "r0_0")
    world.claim("b", "r1_0")
    world.submit("a", place(5, 5, id="dup"))
    world.submit("b", place(30, 5, id="dup"))
    os.remove(os.path.join(assets_dir, "props", "crate.glb"))
    from world_build import checks
    checks._asset_exists_cache.clear()
    iss = V.validate_snapshot(world, world.snapshot(write=False))
    assert rules_of(iss, "duplicate_id") and len(rules_of(iss, "asset_exists")) == 2
    assert not V.summarize(iss)["ok"]


def test_json_style_rules(world):
    rules = {"rules": [
        {"id": "trees_on_grass", "type": "tag_allowed_zones", "tag": "tree", "zones": ["grass", "park"]},
        {"id": "no_bench_in_water", "type": "zone_forbids_tags", "zone": "water", "tags": ["bench"], "severity": "error"},
        {"id": "cafe_props", "type": "asset_prefix_in_zone", "zone": "caferow", "prefixes": ["props/cafe/"]},
        {"id": "lamp_cap", "type": "max_per_region", "tag": "lamp", "max": 1},
        {"id": "lamp_spacing", "type": "min_spacing", "tag": "lamp", "meters": 8},
        {"id": "tagged", "type": "require_any_tag", "tags": ["tree", "lamp", "bench", "prop"]},
        {"id": "npc_walkable", "type": "npc_allowed_zones", "zones": ["sidewalk", "plaza"]},
    ]}
    with open(os.path.join(world.dir, "rules", "art.json"), "w") as f:
        json.dump(rules, f)
    world.claim("a", "r0_0")
    world.submit("a", [{"type": "paint_zone", "zone": "water", "rect": [0, 0, 10, 20]},
                       {"type": "paint_zone", "zone": "caferow", "rect": [10, 0, 16, 20]},
                       place(2, 2, asset="builtin:tree", tags=["tree"]),
                       place(5, 5, asset="builtin:bench", tags=["bench"]),
                       place(12, 3, asset="builtin:lamp", tags=["lamp"]),
                       place(12, 7, asset="builtin:lamp", tags=["lamp"]),
                       place(5, 12),
                       {"type": "spawn_npc", "archetype": "x", "pos": [8, 15]}])
    iss = V.validate_snapshot(world, world.snapshot(write=False))
    names = {i["rule"] for i in iss}
    for r in ("trees_on_grass", "no_bench_in_water", "cafe_props", "lamp_cap", "lamp_spacing", "tagged", "npc_walkable"):
        assert f"style:{r}" in names, (r, names)
    assert [i for i in iss if i["rule"] == "style:no_bench_in_water"][0]["severity"] == "error"


def test_bad_style_rule_file(world):
    with open(os.path.join(world.dir, "rules", "bad.json"), "w") as f:
        json.dump([{"type": "make_it_pretty"}], f)
    with pytest.raises(BadInput, match="unknown type"):
        V.validate_snapshot(world, world.snapshot(write=False))


def test_python_rule_hooks(world, tmp_path):
    mod = tmp_path / "my_rules.py"
    mod.write_text(
        "def register(reg):\n"
        "    def no_crates_on_east_half(view, rule):\n"
        "        for rid, e in view.entities():\n"
        "            if e['pos'][0] > 10:\n"
        "                yield {'region': rid, 'id': e['id'], 'message': 'east half is for trees'}\n"
        "    reg.add('east_half', no_crates_on_east_half, severity='error')\n"
        "def broken(view, rule):\n"
        "    raise RuntimeError('oops')\n"
        "RULES = [broken]\n")
    world.claim("a", "r0_0")
    world.submit("a", place(15, 5))
    iss = V.validate_snapshot(world, world.snapshot(write=False), rule_modules=[str(mod)])
    assert [i for i in iss if i["rule"] == "style:east_half"][0]["severity"] == "error"
    assert "crashed" in [i for i in iss if i["rule"] == "style:broken"][0]["message"]
    # *.py in rules/ is ignored unless world.json opts in
    (tmp_path / "w" / "rules" / "auto.py").write_text(mod.read_text())
    assert not [i for i in V.validate_snapshot(world, world.snapshot(write=False)) if i["rule"] == "style:east_half"]


def test_archetype_registry_hook(world):
    world.claim("a", "r0_0")
    world.submit("a", [{"type": "spawn_npc", "archetype": "student.skater", "pos": [5, 5]},
                       {"type": "spawn_npc", "archetype": "dragon", "pos": [6, 6]}])
    iss = npc_refs.check_archetypes(world.snapshot(write=False), known=lambda a: a.startswith("student"))
    assert [i["id"] for i in iss] == ["n-r0_0-2"]


def _fake_pkg(tmp_path, ids):
    pkg = tmp_path / "fake_npc" / "agentic_npc"
    pkg.mkdir(parents=True)
    (pkg / "__init__.py").write_text(f"def list_archetypes():\n    return [{{'archetype_id': i}} for i in {ids!r}]\n")
    return str(tmp_path / "fake_npc")


def test_agentic_npc_registry_modes(world, tmp_path, monkeypatch):
    import sys
    pkgdir = _fake_pkg(tmp_path, ["student", "barista"])
    monkeypatch.setattr(npc_refs, "AGENTIC_NPC_DIR", pkgdir)
    npc_refs._cache.clear()
    sys.modules.pop("agentic_npc", None)
    assert npc_refs.agentic_npc_archetypes() == {"student", "barista"}
    world.claim("a", "r0_0")
    world.submit("a", [{"type": "spawn_npc", "archetype": "student.skater", "pos": [5, 5]},
                       {"type": "spawn_npc", "archetype": "dragon.red", "pos": [6, 6]},
                       {"type": "spawn_npc", "archetype": "mara", "pos": [7, 7]}])
    snap = world.snapshot(write=False)
    auto = npc_refs.check_archetypes(snap)
    assert sorted(i["id"] for i in auto) == ["n-r0_0-2", "n-r0_0-3"] and auto[0]["severity"] == "warning"
    strict = npc_refs.check_archetypes(snap, mode="agentic_npc", extra_ids=["mara"])
    assert [(i["id"], i["severity"]) for i in strict] == [("n-r0_0-2", "error")]
    assert npc_refs.check_archetypes(snap, mode="off") == []
    monkeypatch.setattr(npc_refs, "AGENTIC_NPC_DIR", str(tmp_path / "missing"))
    assert npc_refs.check_archetypes(snap) == []
    assert npc_refs.check_archetypes(snap, mode="agentic_npc")[0]["rule"] == "npc_registry"
    sys.modules.pop("agentic_npc", None)
    npc_refs._cache.clear()
