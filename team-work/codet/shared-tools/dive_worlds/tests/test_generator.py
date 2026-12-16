import json

import pytest

from dive_worlds import data as D
from dive_worlds.generator import (CODE_PUZZLES, GenError, check_code_puzzle, generate, keyword_profile, make_code_puzzle,
                                   rng, seed_from_keywords)
from dive_worlds.validate import errors, validate


def dumps(w):
    return json.dumps(w, sort_keys=False)


def test_same_args_same_bytes():
    assert dumps(generate(seed=42, rank="A", theme="tower_floor")) == dumps(generate(seed=42, rank="A", theme="tower_floor"))


def test_different_seed_differs():
    assert dumps(generate(seed=1, rank="B", theme="cyber_ruin")) != dumps(generate(seed=2, rank="B", theme="cyber_ruin"))


@pytest.mark.parametrize("theme", sorted(D.THEMES))
@pytest.mark.parametrize("rank", D.RANKS)
def test_every_theme_and_rank_is_valid(theme, rank):
    for seed in (0, 1, 2):
        w = generate(seed=seed, rank=rank, theme=theme)
        errs = errors(validate(w))
        assert not errs, errs[:3]


def test_required_themes_exist():
    for t in D.REQUIRED_THEMES:
        assert t in D.THEMES


@pytest.mark.parametrize("rank", D.RANKS)
def test_rank_rules_applied(rank):
    w = generate(seed=5, rank=rank, theme="neon_night_market")
    rr = D.RANK_RULES[rank]
    assert w["floors_count"] == rr["floors"] == len(w["floors"])
    lo, hi = rr["level"]
    for f in w["floors"]:
        assert f["grid"] == rr["grid"]
        assert len(f["rooms"]) <= rr["rooms"][1]
        for r in f["rooms"]:
            for e in r.get("enemies", []):
                assert lo <= e["level"] <= hi + 2
                assert e["on_defeat"] == "de-res"
            if r.get("boss"):
                assert len(r["boss"]["phases"]) >= rr["boss_phases"]
                assert r["boss"]["phases"][0]["hp_pct"][0] == 100 and r["boss"]["phases"][-1]["hp_pct"][1] == 0


def test_floor_override_and_room_archetypes():
    w = generate(seed=9, rank="C", theme="campus_mirror", floors=4)
    assert len(w["floors"]) == 4
    for f in w["floors"]:
        kinds = [r["archetype"] for r in f["rooms"]]
        assert kinds.count("safe_town") == 1 and kinds.count("boss_gate") == 1
        assert "trial" in kinds and "code_lock" in kinds
        assert f["rooms"][0]["archetype"] == "safe_town"
        boss = next(r for r in f["rooms"] if r["archetype"] == "boss_gate")
        assert set(boss["requires"]) == set(f["sigils"]) and f["sigils"]
        assert boss["stair_to"] == (f"f{f['index']+1}.r00" if f["index"] < 4 else "exit:lobby")
        assert f["critical_path"][0] == f["safe_town"] and f["critical_path"][-1] == f["boss_room"]


def test_canon_rules():
    for rank in D.RANKS:
        for seed in range(8):
            w = generate(seed=seed, rank=rank, theme="cyber_ruin")
            assert w["rules"]["log_out_always"] is True
            if w["red_gate"]:
                assert rank in ("B", "A", "S")
                assert w["red_gate"]["log_out_available"] is True
            for m in w["messages"]:
                assert "die" not in m["text"].lower().split()


def test_red_gate_appears_sometimes_at_high_rank():
    hits = sum(1 for s in range(40) if generate(seed=s, rank="S", theme="tower_floor")["red_gate"])
    assert 3 <= hits <= 30


def test_every_room_has_lighting_music_objective():
    w = generate(seed=3, rank="B", theme="floating_archipelago")
    for f in w["floors"]:
        for r in f["rooms"]:
            assert r["objective"]["text"]
            assert r["music"]["cue"].startswith("dive/floating_archipelago/")
            assert r["lighting"]["preset"].startswith("high_noon_sky")
            assert r["title"]
    assert w["music"]["world"]["cue"].startswith("dive/")
    assert w["cutscenes"]["world_clear"] and all(p["shot"] in D.PANEL_SHOTS for p in w["cutscenes"]["world_clear"])
    boss = [r for f in w["floors"] for r in f["rooms"] if r.get("boss")]
    for b in boss:
        for p in b["boss"]["intro_panels"]:
            assert p["shot"] in D.PANEL_SHOTS and all(x in D.PANEL_FX for x in p["fx"])


def test_archipelago_uses_bridges():
    w = generate(seed=3, rank="C", theme="floating_archipelago")
    kinds = {e["kind"] for f in w["floors"] for e in f["edges"]}
    assert "dive_bridge" in kinds


def test_scenario_window_shape():
    w = generate(seed=3, rank="C", theme="tower_floor")
    sc = [m for m in w["messages"] if m["style"] == "scenario"]
    assert len(sc) == w["floors_count"]
    t = sc[0]["text"]
    for part in ("Main Scenario 1", "Category: Main", "Difficulty: C", "Clear conditions:", "Time limit:", "Reward:", "Failure:"):
        assert part in t


# ------------------------------------------------------------- keyword mode
def test_keyword_profile_known_words():
    p = keyword_profile(["rusted", "boiling", "giant"])
    assert p["theme"] == "cyber_ruin" and p["level_delta"] == 6 and p["rank"] == "A"
    assert p["enemy_bias"] == "tank" and p["rules"][0].startswith("giant_boss")
    assert all(s["known"] for s in p["slots"])


def test_keyword_unknown_words_hash_stably():
    a = keyword_profile(["purple", "quiet", "dragon"])
    b = keyword_profile(["PURPLE", "quiet", "dragon"])
    assert a == b
    assert not a["slots"][0]["known"] and a["slots"][0]["mapped_to"] in D.KEYWORDS[1]


def test_keyword_world_deterministic_and_seeded_from_words():
    w1 = generate(keywords=["mirrored", "restless", "clock"])
    w2 = generate(keywords=["mirrored", "restless", "clock"])
    assert dumps(w1) == dumps(w2)
    assert w1["seed"] == seed_from_keywords(["mirrored", "restless", "clock"])
    assert w1["theme"] == "campus_mirror" and w1["keywords"]["gate_code"] == "mirrored . restless . clock"
    assert not errors(validate(w1))
    assert dumps(generate(keywords=["mirrored", "restless", "song"])) != dumps(w1)


def test_keyword_rules_change_world():
    g = generate(keywords=["rusted", "quiet", "giant"])
    bosses = [r["boss"] for f in g["floors"] for r in f["rooms"] if r.get("boss")]
    assert all(b["scale"] == 2.0 for b in bosses)
    k = generate(seed=4, keywords=["drifting", "gentle", "key"])
    assert k["seed"] == 4
    for f in k["floors"]:
        assert sum(1 for r in f["rooms"] if r["archetype"] == "code_lock") >= 1
    assert not errors(validate(k))


def test_rank_ladder_from_keywords():
    assert keyword_profile(["rusted", "quiet", "lantern"])["rank"] == "E"
    assert keyword_profile(["rusted", "gentle", "lantern"])["rank"] == "E"
    assert keyword_profile(["rusted", "golden", "lantern"])["rank"] == "D"
    assert keyword_profile(["examined", "boiling", "giant"])["rank"] == "S"


@pytest.mark.parametrize("bad", [["a", "b"], ["ok", "fine", "x y"], ["ok", "fine", ""], ["ok", "fine", "x" * 30], "abc"])
def test_keyword_bad_input(bad):
    with pytest.raises(GenError):
        keyword_profile(bad)


@pytest.mark.parametrize("kw", [dict(rank="Z"), dict(theme="space"), dict(seed=-1), dict(seed="7"), dict(seed=True),
                                dict(floors=0), dict(floors=11), dict(floors=2.5)])
def test_generate_bad_input(kw):
    with pytest.raises(GenError):
        generate(**kw)


# ------------------------------------------------------------- code locks
def test_code_puzzles_all_kinds_check_out():
    for tier in (1, 2, 3):
        for s in range(30):
            p = make_code_puzzle(rng(s, "t", tier), tier)
            assert CODE_PUZZLES[p["kind"]][0] <= tier
            assert check_code_puzzle(p)
            json.dumps(p)


def test_code_puzzle_tamper_detected():
    p = make_code_puzzle(rng(1, "x"), 3)
    p["examples"][0]["expect"] = "wrong"
    assert not check_code_puzzle(p)
    assert not check_code_puzzle({"kind": "nope", "examples": []})


def test_code_lock_ties_to_campusos():
    w = generate(seed=12, rank="B", theme="campus_mirror")
    locks = [r for f in w["floors"] for r in f["rooms"] if r["archetype"] == "code_lock"]
    assert locks
    for r in locks:
        c = r["lock"]["campusos"]
        assert c["related_lab"] in D.CAMPUSOS_LABS
        assert all(cmd.split()[0] in D.CAMPUSOS_SHELL for cmd in c["commands"])
        assert r["lock"]["opens"].split(":")[0] in ("door", "cache")


def test_code_lock_door_is_never_the_boss_gate():
    for th in sorted(D.THEMES):
        for s in range(6):
            w = generate(seed=s, rank="A", theme=th)
            for f in w["floors"]:
                for r in f["rooms"]:
                    if r["archetype"] == "code_lock" and r["lock"]["opens"].startswith("door:"):
                        assert r["lock"]["opens"][5:] != f["boss_room"]
                        e = [e for e in f["edges"] if {e["a"], e["b"]} == {r["id"], r["lock"]["opens"][5:]}]
                        assert e and e[0]["kind"] == "dive_locked"
