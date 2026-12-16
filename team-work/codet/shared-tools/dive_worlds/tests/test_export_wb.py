import json
import os
import re

import pytest

from dive_worlds import export_wb as E
from dive_worlds.generator import generate

TAG_RE = re.compile(r"^[a-z0-9][a-z0-9_\-:]{0,47}$")


def test_layout_is_deterministic_and_complete():
    w = generate(seed=7, rank="B", theme="cyber_ruin")
    a, b = E.layout(w), E.layout(w)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert a["schema"] == E.LAYOUT_SCHEMA
    rooms = [r["id"] for f in w["floors"] for r in f["rooms"]]
    assert sorted(a["room_regions"]) == sorted(rooms)
    assert len(set(a["room_regions"].values())) == len(rooms)
    assert a["init"]["cols"] == 3 * 4 + 2 and a["init"]["rows"] == 4


def test_tags_ids_and_bounds():
    w = generate(seed=3, rank="A", theme="neon_night_market")
    plan = E.layout(w)
    S = plan["init"]["region_size"]
    for rid, ops in plan["regions"].items():
        c, r = map(int, rid[1:].split("_"))
        x0, z0 = c * S, r * S
        for op in ops:
            for t in op.get("tags", []):
                assert TAG_RE.match(t), t
            if op["type"] == "place":
                x, _, z = op["pos"]
                assert x0 + 4 <= x <= x0 + S - 4 and z0 + 4 <= z <= z0 + S - 4
                assert op["asset"].startswith("builtin:")


def test_ports_meet_on_borders():
    w = generate(seed=5, rank="S", theme="floating_archipelago")
    plan = E.layout(w)
    ends = {}
    for rid, ops in plan["regions"].items():
        for op in ops:
            if op["type"] == "add_path":
                ends.setdefault(tuple(op["points"][1]), []).append((rid, op["kind"]))
    for pt, uses in ends.items():
        assert len(uses) == 2, (pt, uses)
        assert uses[0][1] == uses[1][1]


@pytest.mark.parametrize("theme,rank", [("cyber_ruin", "E"), ("campus_mirror", "C"), ("tower_floor", "A"),
                                        ("neon_night_market", "S"), ("floating_archipelago", "B"), ("data_forest", "D")])
def test_build_validates_clean(tmp_path, theme, rank):
    w = generate(seed=11, rank=rank, theme=theme)
    res = E.build(E.layout(w), str(tmp_path / "world"), preview_png=str(tmp_path / "p.png"))
    assert res["errors"] == [] and res["warnings"] == [], (res["errors"] + res["warnings"])[:3]
    assert os.path.getsize(tmp_path / "p.png") > 1000
    assert res["ops"] == sum(len(v) for v in E.layout(w)["regions"].values())


def test_build_godot_export(tmp_path):
    w = generate(seed=2026, rank="C", theme="campus_mirror")
    res = E.build(E.layout(w), str(tmp_path / "world"), export_dir=str(tmp_path / "exp"))
    chunks = os.listdir(tmp_path / "exp" / "world_build" / "chunks")
    assert any(c.endswith(".tscn") for c in chunks)
    plan = E.layout(w)
    assert len([c for c in chunks if c.endswith(".tscn")]) == plan["init"]["cols"] * plan["init"]["rows"]
    man = json.load(open(tmp_path / "exp" / "world_build" / "EXPORT_MANIFEST.json"))
    assert man


def test_world_json_metadata_in_wb(tmp_path):
    w = generate(seed=1, rank="E", theme="data_forest")
    E.build(E.layout(w), str(tmp_path / "world"))
    wj = json.load(open(tmp_path / "world" / "world.json"))
    assert wj["dive_world"]["id"] == w["id"] and wj["npc_registry"] == "off"
    assert "dive_boss" in wj["zone_types"] and "dive_locked" in wj["path_kinds"]
