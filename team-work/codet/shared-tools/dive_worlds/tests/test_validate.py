import copy

from dive_worlds.generator import generate
from dive_worlds.validate import errors, solve_floor, validate


def base():
    return generate(seed=21, rank="B", theme="cyber_ruin")


def codes(w):
    return {i["code"] for i in errors(validate(w))}


def test_clean_world():
    assert not errors(validate(base()))


def test_not_a_dict():
    assert codes([]) == {"type"}


def test_bad_schema_rank_theme_palette():
    w = base()
    w["schema"] = "x"
    w["rank"] = "Q"
    w["theme"] = "nope"
    w["palette"]["accent"] = "red"
    assert {"schema", "rank", "theme", "palette"} <= codes(w)


def test_duplicate_room_and_cell():
    w = base()
    f = w["floors"][0]
    f["rooms"][1]["id"] = f["rooms"][2]["id"]
    f["rooms"][3]["cell"] = list(f["rooms"][4]["cell"])
    assert {"dup_id", "dup_cell"} <= codes(w)


def test_non_adjacent_edge_and_unknown_kind():
    w = base()
    f = w["floors"][0]
    f["edges"].append({"a": f["rooms"][0]["id"], "b": f["boss_room"], "kind": "teleporter"})
    assert {"edge_adjacent", "edge_kind"} <= codes(w) or "edge_kind" in codes(w)


def test_missing_boss_and_extra_safe():
    w = base()
    f = w["floors"][0]
    for r in f["rooms"]:
        if r["archetype"] == "boss_gate":
            r["archetype"] = "trial"
    f["rooms"][1]["archetype"] = "safe_town"
    assert {"boss_gate", "safe_town"} <= codes(w)


def test_safe_town_with_enemies():
    w = base()
    w["floors"][0]["rooms"][0]["enemies"] = [{"name": "x", "role": "grunt", "level": 1, "count": 1}]
    assert "safe_combat" in codes(w)


def test_boss_requires_mismatch():
    w = base()
    for r in w["floors"][0]["rooms"]:
        if r["archetype"] == "boss_gate":
            r["requires"] = r["requires"][:-1]
    assert "boss_rule" in codes(w)


def test_unsolvable_when_sigil_missing():
    w = base()
    f = w["floors"][0]
    victim = next(r for r in f["rooms"] if r.get("grants") and r["archetype"] != "code_lock")
    boss = next(r for r in f["rooms"] if r["archetype"] == "boss_gate")
    boss["requires"] = boss["requires"] + ["f1.sigil99"]
    assert "unsolvable" in codes(w)
    reached, ok, have = solve_floor(f)
    assert not ok and victim["grants"][0] in have


def test_unsolvable_when_lock_opens_wrong_door():
    w = None
    for s in range(50):
        cand = generate(seed=s, rank="C", theme="tower_floor")
        f = cand["floors"][0]
        if any(e["kind"] == "dive_locked" for e in f["edges"]):
            w = cand
            break
    assert w is not None
    f = w["floors"][0]
    for r in f["rooms"]:
        if r["archetype"] == "code_lock" and r["lock"]["opens"].startswith("door:"):
            r["lock"]["opens"] = "door:f9.r99"
    c = codes(w)
    assert "unsolvable" in c and "unreachable" in c


def test_canon_violations():
    w = generate(seed=0, rank="C", theme="cyber_ruin")
    w["rules"]["log_out_always"] = False
    w["red_gate"] = {"floor": 1, "log_out_available": False}
    c = codes(w)
    assert "canon" in c and "red_gate" in c


def test_bad_message_trigger_and_style():
    w = base()
    w["messages"].append({"id": "m999", "trigger": "on_enter_room:f7.r42", "style": "window", "text": "x"})
    w["messages"].append({"id": "m998", "trigger": "whenever", "style": "shout", "text": "x"})
    c = codes(w)
    assert {"message_trigger", "message_style"} <= c


def test_tampered_code_puzzle():
    w = base()
    r = next(r for f in w["floors"] for r in f["rooms"] if r["archetype"] == "code_lock")
    r["lock"]["puzzle"]["examples"][0]["expect"] = "nope"
    assert "code_puzzle" in codes(w)


def test_banned_name_anywhere():
    w = base()
    w["floors"][0]["rooms"][2]["title"] = "Gate of the Shadow Monarch"
    assert "originality" in codes(w)
    w2 = copy.deepcopy(base())
    w2["floors"][1]["rooms"][0]["flavor"] = {"blurb": "Like Nazarick but cozy."}
    assert "originality" in codes(w2)


def test_floor_count_mismatch():
    w = base()
    w["floors_count"] = 9
    assert "floors" in codes(w)
