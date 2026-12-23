import glob
import json
import os
import subprocess
import sys

import pytest

from skatepark_npcs import (DEMO_SCRIPT, PAYLOAD_KEYS, SkateEventError, SkateparkNPCEngine, XorShift32,
                            export_config, run_session, session_json)
from skatepark_npcs.roster import CAST, CAST_IDS, CLIPS, PHASES, ZONE_IDS

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHARED = os.path.dirname(ROOT)
PACKS_DIR = os.path.join(SHARED, "motion_packs", "packs")
HANDOFF = "/workspace/college-hacker-game/studio/handoff/gamer-grok/skatepark_npcs"


def live_bank():
    bank = {}
    for f in sorted(glob.glob(os.path.join(PACKS_DIR, "*.json"))):
        if os.path.basename(f) == "manifest.json" or ".bak" in os.path.basename(f):
            continue
        d = json.load(open(f, encoding="utf-8"))
        for c in d["clips"]:
            bank[c["clip_id"]] = os.path.basename(f)[:-5]
    return bank


def all_reactions(session):
    for rec in session["timeline"]:
        for r in rec.get("reactions", []):
            yield rec, r


# ------------------------------------------------------------------ RNG
def test_rng_matches_agentic_npc_for_stream():
    from agentic_npc import rng as ar
    for seed in (0, 1, 7, 12345, 2**31 + 5):
        for parts in [(), ("1", "marisol", "bark:cheer"), ("12", "theo_k", "trick_variant")]:
            a = ar.XorShift32.for_stream(seed, *parts)
            b = XorShift32.for_stream(seed, *parts)
            assert [a.next_u32() for _ in range(20)] == [b.next_u32() for _ in range(20)]
    assert ar.fnv1a32("7:3:priya:film") == __import__("skatepark_npcs").fnv1a32("7:3:priya:film")


# ------------------------------------------------------------------ determinism
def test_deterministic_replay_same_seed():
    assert session_json(7) == session_json(7)
    assert session_json(99) == session_json(99)


def test_different_seed_changes_flavour_not_structure():
    a, b = run_session(7), run_session(8)
    ra = [r for _, r in all_reactions(a)]
    rb = [r for _, r in all_reactions(b)]
    assert len(ra) == len(rb)
    assert [r["npc_id"] for r in ra] == [r["npc_id"] for r in rb]
    assert [r["bark_text"] for r in ra] != [r["bark_text"] for r in rb]


def test_replay_after_save_load_mid_session():
    eng = SkateparkNPCEngine(7)
    for step in DEMO_SCRIPT[:11]:
        if "set_time_of_day" in step:
            eng.set_time_of_day(step["set_time_of_day"], step["t"])
        else:
            eng.handle_event(step)
    restored = SkateparkNPCEngine.from_json(eng.to_json())
    for step in DEMO_SCRIPT[11:]:
        if "set_time_of_day" in step:
            x = eng.set_time_of_day(step["set_time_of_day"], step["t"])
            y = restored.set_time_of_day(step["set_time_of_day"], step["t"])
        else:
            x = eng.handle_event(step)
            y = restored.handle_event(step)
        assert x == y
    assert eng.to_json() == restored.to_json()


# ------------------------------------------------------------------ day cycle
def test_roster_and_zones():
    assert 6 <= len(CAST) <= 8
    assert len(ZONE_IDS) == 6
    for c in CAST:
        assert {"hype", "empathy", "filmer", "favorite_spot", "style"} <= set(c)
        assert c["favorite_spot"] in ZONE_IDS
        assert set(c["schedule"]) == set(PHASES)
        for slot in c["schedule"].values():
            if slot is not None:
                assert slot[0] in ZONE_IDS


def test_morning_to_dusk_rotation_all_four_phases():
    tables = {}
    crowds = {}
    for ph in PHASES:
        e = SkateparkNPCEngine(7, ph)
        tables[ph] = {n: (h["zone"], h["activity"]) for n, h in e.hangout_table().items() if h["present"]}
        crowds[ph] = e.crowd()
    # each phase is a distinct hangout layout
    for i, a in enumerate(PHASES):
        for b in PHASES[i + 1:]:
            assert tables[a] != tables[b], (a, b)
    # density: quiet morning -> peak midday -> golden hour still busy -> dusk thinner than midday
    counts = [crowds[p]["present"] for p in PHASES]
    assert counts[0] == min(counts)
    assert counts[1] == max(counts) == len(CAST)
    assert counts[3] < counts[1]
    # energy peaks at golden hour
    energies = {p: crowds[p]["energy"] for p in PHASES}
    assert energies["golden_hour"] == max(energies.values())
    # dusk: crew drifts to the boombox curb / ledges, nobody filming
    dusk_acts = [a for _, a in tables["dusk"].values()]
    assert "filming" not in dusk_acts
    assert sum(1 for z, _ in tables["dusk"].values() if z == "boombox_curb") >= 3
    assert "resting_boombox" in dusk_acts
    # golden hour: filmer is at the bowl
    assert tables["golden_hour"]["priya"] == ("bowl_lip", "filming")


def test_set_time_of_day_emits_rotation_payloads():
    e = SkateparkNPCEngine(7, "morning")
    rec = e.set_time_of_day("midday", 60.0)
    assert rec["from_phase"] == "morning" and rec["phase"] == "midday"
    kinds = {r["reaction_type"] for r in rec["reactions"]}
    assert "arrive_park" in kinds
    for r in rec["reactions"]:
        assert set(PAYLOAD_KEYS) <= set(r)
    arrivals = {r["npc_id"] for r in rec["reactions"] if r["reaction_type"] == "arrive_park"}
    assert {"theo_k", "priya", "june", "nico"} <= arrivals
    rec2 = e.set_time_of_day("dusk", 120.0)
    left = {r["npc_id"] for r in rec2["reactions"] if r["reaction_type"] == "leave_park"}
    assert {"dev", "lena"} <= left
    with pytest.raises(ValueError):
        e.set_time_of_day("midnight")


# ------------------------------------------------------------------ reactions
def _payload_ok(r):
    assert set(PAYLOAD_KEYS) <= set(r), r
    assert r["npc_id"] in CAST_IDS
    assert r["target_zone"] in ZONE_IDS
    assert 0.0 <= r["intensity"] <= 1.0
    assert r["duration_s"] > 0


def test_every_payload_has_godot_ready_keys():
    s = run_session(7)
    n = 0
    for _, r in all_reactions(s):
        _payload_ok(r)
        n += 1
    assert n > 50


def test_trick_landed_nearby_react_and_far_do_not():
    e = SkateparkNPCEngine(7, "midday")
    rec = e.handle_event({"type": "trick_landed", "t": 5, "trick": "kickflip", "zone": "bowl_lip",
                          "air_height": 0.8, "cleanliness": 0.9})
    ids = {r["npc_id"] for r in rec["reactions"]}
    assert "marisol" in ids  # at the bowl
    # snack_shade (dev) is not adjacent to bowl_lip -> no line of sight
    assert "dev" not in ids
    for r in rec["reactions"]:
        assert r["facing_target"] == "player"


def test_filmer_snaps_big_lines_only():
    e = SkateparkNPCEngine(7, "golden_hour")
    small = e.handle_event({"type": "trick_landed", "t": 1, "trick": "manual", "zone": "bowl_lip",
                            "air_height": 0.1, "cleanliness": 0.6})
    priya_small = [r for r in small["reactions"] if r["npc_id"] == "priya"]
    assert priya_small and priya_small[0]["reaction_type"] != "film_clip"
    big = e.handle_event({"type": "trick_landed", "t": 10, "trick": "frontside air", "zone": "bowl_lip",
                          "air_height": 1.8, "cleanliness": 0.95})
    priya_big = [r for r in big["reactions"] if r["npc_id"] == "priya"]
    assert priya_big and priya_big[0]["reaction_type"] == "film_clip"
    assert priya_big[0]["animation_clip_id"] == CLIPS["film"]


def test_combo_hype_escalation():
    e = SkateparkNPCEngine(7, "golden_hour")
    intensities = []
    energies = [e.crowd_hype]
    for i, t in enumerate([10.0, 12.0, 14.0, 16.0]):
        rec = e.handle_event({"type": "trick_landed", "t": t, "trick": "air", "zone": "bowl_lip",
                              "air_height": 0.8, "cleanliness": 0.85})
        assert rec["combo"] == i + 1
        m = [r["intensity"] for r in rec["reactions"] if r["npc_id"] == "marisol"][0]
        intensities.append(m)
        energies.append(rec["crowd"]["energy"])
    assert intensities == sorted(intensities) and intensities[-1] > intensities[0]
    assert energies == sorted(energies)
    # combo resets after the combo window
    rec = e.handle_event({"type": "trick_landed", "t": 30.0, "trick": "air", "zone": "bowl_lip"})
    assert rec["combo"] == 1


def test_explicit_combo_count_is_respected():
    e = SkateparkNPCEngine(7, "midday")
    rec = e.handle_event({"type": "trick_landed", "t": 1, "trick": "flip", "zone": "ramp_deck", "combo": 4})
    assert rec["combo"] == 4


def test_combo_milestone_park_wide_and_gathering():
    e = SkateparkNPCEngine(7, "golden_hour")
    before = e.crowd_hype
    rec = e.handle_event({"type": "trick_combo_milestone", "t": 5, "combo": 3, "zone": "bowl_lip"})
    present = set(e.present_npcs())
    assert {r["npc_id"] for r in rec["reactions"]} == present  # park-wide, even without line of sight
    assert all(r.get("park_wide") for r in rec["reactions"])
    assert len(rec["gatherers"]) == 2
    for g in rec["gatherers"]:
        gr = [r for r in rec["reactions"] if r["npc_id"] == g and r["reaction_type"] == "gather"]
        assert gr and gr[0]["target_zone"] == "bowl_lip"
        assert e.npcs[g]["busy_zone"] == "bowl_lip"
    assert rec["crowd"]["energy"] > before
    e5 = SkateparkNPCEngine(7, "golden_hour")
    rec5 = e5.handle_event({"type": "trick_combo_milestone", "t": 5, "combo": 5, "zone": "bowl_lip"})
    i3 = sum(r["intensity"] for r in rec["reactions"]) / len(rec["reactions"])
    i5 = sum(r["intensity"] for r in rec5["reactions"]) / len(rec5["reactions"])
    assert i5 > i3
    assert any(r["animation_clip_id"] == CLIPS["hype_dance"] for r in rec5["reactions"])
    assert rec5["crowd"]["energy"] >= rec["crowd"]["energy"]


def test_bail_minor_vs_hard_and_board_retrieve():
    e = SkateparkNPCEngine(7, "midday")
    minor = e.handle_event({"type": "bail", "t": 5, "severity": "minor", "zone": "bowl_lip", "board_flew": False})
    winces = [r for r in minor["reactions"] if r["reaction_type"] == "wince"]
    assert winces and all(r["animation_clip_id"] == CLIPS["wince_minor"] for r in winces)
    assert minor["retriever"] is None
    assert not any(r["reaction_type"] == "retrieve_board" for r in minor["reactions"])
    assert minor["helper"] is not None
    assert any(r["reaction_type"] == "check_in" for r in minor["reactions"])

    e2 = SkateparkNPCEngine(7, "midday")
    hard = e2.handle_event({"type": "bail", "t": 5, "severity": "hard", "zone": "bowl_lip", "board_flew": True})
    winces_h = [r for r in hard["reactions"] if r["reaction_type"] == "wince"]
    assert winces_h and all(r["animation_clip_id"] == CLIPS["wince_hard"] for r in winces_h)
    assert sum(r["intensity"] for r in winces_h) / len(winces_h) > sum(r["intensity"] for r in winces) / len(winces)
    kneel = [r for r in hard["reactions"] if r["reaction_type"] == "kneel_check_in"]
    assert len(kneel) == 1 and kneel[0]["npc_id"] == hard["helper"]
    retr = [r for r in hard["reactions"] if r["reaction_type"] == "retrieve_board"]
    assert len(retr) == 1 and retr[0]["npc_id"] == hard["retriever"] != hard["helper"]
    assert retr[0]["facing_target"] == "board"
    assert any(r["reaction_type"] == "encourage" for r in hard["reactions"])
    assert hard["crowd"]["energy"] < minor["crowd"]["energy"]
    assert hard["return_cooldown_s"] > minor["return_cooldown_s"]


def test_helper_is_most_empathetic_visible():
    e = SkateparkNPCEngine(7, "midday")
    rec = e.handle_event({"type": "bail", "t": 5, "severity": "hard", "zone": "snack_shade"})
    # dev (empathy 0.95) is at snack_shade at midday
    assert rec["helper"] == "dev"


def test_bail_helper_returns_to_hangout_after_cooldown():
    e = SkateparkNPCEngine(7, "midday")
    rec = e.handle_event({"type": "bail", "t": 5, "severity": "hard", "zone": "bowl_lip", "board_flew": True})
    helper = rec["helper"]
    assert e.npcs[helper]["busy_kind"] == "helping"
    home = e.npcs[helper]["zone"]
    e.handle_event({"type": "carve_line", "t": 40, "zone": home})
    assert e.npcs[helper]["busy_kind"] is None and e.npcs[helper]["busy_zone"] is None


def test_bail_resets_combo():
    e = SkateparkNPCEngine(7, "midday")
    e.handle_event({"type": "trick_landed", "t": 1, "zone": "bowl_lip"})
    e.handle_event({"type": "trick_landed", "t": 2, "zone": "bowl_lip"})
    assert e.combo_count == 2
    e.handle_event({"type": "bail", "t": 3, "severity": "minor", "zone": "bowl_lip"})
    assert e.combo_count == 0


def test_carve_and_near_miss():
    e = SkateparkNPCEngine(7, "dusk")
    nm = e.handle_event({"type": "near_miss", "t": 1, "zone": "boombox_curb"})
    assert nm["reactions"] and all(r["reaction_type"] == "sidestep" for r in nm["reactions"])
    assert all(r["sees_from_zone"] == "boombox_curb" for r in nm["reactions"])
    cv = e.handle_event({"type": "carve_line", "t": 5, "zone": "bowl_lip"})
    assert cv["reactions"]
    assert {r["reaction_type"] for r in cv["reactions"]} <= {"impressed_nod", "head_turn"}


# ------------------------------------------------------------------ throttling
def test_cooldown_anti_spam_trick():
    e = SkateparkNPCEngine(7, "midday")
    a = e.handle_event({"type": "trick_landed", "t": 10.0, "zone": "bowl_lip", "trick": "ollie"})
    assert a["reactions"]
    b = e.handle_event({"type": "trick_landed", "t": 10.5, "zone": "bowl_lip", "trick": "ollie"})
    assert b["reactions"] == [] and set(b["throttled"]) == {r["npc_id"] for r in a["reactions"]}
    c = e.handle_event({"type": "trick_landed", "t": 12.0, "zone": "bowl_lip", "trick": "ollie"})
    assert c["reactions"]


def test_cooldown_milestone_spam():
    e = SkateparkNPCEngine(7, "golden_hour")
    e.handle_event({"type": "trick_combo_milestone", "t": 5, "combo": 5, "zone": "bowl_lip"})
    again = e.handle_event({"type": "trick_combo_milestone", "t": 6, "combo": 6, "zone": "bowl_lip"})
    assert again["reactions"] == [] and again["throttled"]
    later = e.handle_event({"type": "trick_combo_milestone", "t": 9.5, "combo": 7, "zone": "bowl_lip"})
    assert later["reactions"]


def test_cooldown_bail_spam_and_channels_independent():
    e = SkateparkNPCEngine(7, "midday")
    e.handle_event({"type": "bail", "t": 5, "severity": "minor", "zone": "bowl_lip"})
    again = e.handle_event({"type": "bail", "t": 6, "severity": "hard", "zone": "bowl_lip"})
    assert not [r for r in again["reactions"] if r["reaction_type"] == "wince"]
    # a trick right after a bail is on a different channel and still gets reactions
    trick = e.handle_event({"type": "trick_landed", "t": 6.5, "zone": "bowl_lip"})
    assert trick["reactions"]


# ------------------------------------------------------------------ validation
@pytest.mark.parametrize("bad", [
    {"type": "ollie", "zone": "bowl_lip"},
    {"type": "trick_landed", "zone": "parking_lot"},
    {"type": "bail", "zone": "bowl_lip", "severity": "fatal"},
    {"type": "bail", "zone": "bowl_lip", "t": "soon"},
])
def test_bad_events_rejected(bad):
    with pytest.raises(SkateEventError):
        SkateparkNPCEngine(1).handle_event(bad)


def test_time_cannot_go_backwards():
    e = SkateparkNPCEngine(1)
    e.handle_event({"type": "carve_line", "t": 10, "zone": "bowl_lip"})
    with pytest.raises(SkateEventError):
        e.handle_event({"type": "carve_line", "t": 5, "zone": "bowl_lip"})


# ------------------------------------------------------------------ JSON
def test_json_round_trip_state():
    e = SkateparkNPCEngine(11, "midday")
    e.handle_event({"type": "trick_landed", "t": 3, "zone": "bowl_lip"})
    e.handle_event({"type": "bail", "t": 4, "severity": "hard", "zone": "bowl_lip", "board_flew": True})
    txt = e.to_json()
    e2 = SkateparkNPCEngine.from_json(txt)
    assert e2.to_json() == txt
    assert json.loads(txt)["schema_version"].startswith("skatepark_npcs/")
    with pytest.raises(ValueError):
        SkateparkNPCEngine.from_json(json.dumps({"schema_version": "other"}))


def test_exported_config_matches_source_and_handoff_copy():
    cfg = export_config()
    on_disk = json.load(open(os.path.join(ROOT, "data", "skatepark_roster_and_reactions.json"), encoding="utf-8"))
    assert on_disk == cfg
    hand = os.path.join(HANDOFF, "skatepark_roster_and_reactions.json")
    if os.path.exists(hand):
        assert json.load(open(hand, encoding="utf-8")) == cfg


# ------------------------------------------------------------------ clips
def test_live_bank_is_9_packs_146_clips():
    bank = live_bank()
    packs = {p for p in bank.values()}
    assert len(packs) == 9
    assert len(bank) == 146


def test_every_referenced_clip_exists_in_live_bank():
    bank = live_bank()
    missing = {slot: cid for slot, cid in CLIPS.items() if cid not in bank}
    assert not missing, missing
    # every idle activity slot exists
    from skatepark_npcs.roster import ACTIVITIES
    for a in ACTIVITIES:
        assert "idle_" + a in CLIPS
    # every clip emitted in the demo day exists, including idle_clip_id on rotations
    s = run_session(7)
    used = set()
    for _, r in all_reactions(s):
        used.add(r["animation_clip_id"])
        if "idle_clip_id" in r:
            used.add(r["idle_clip_id"])
    for h in s["timeline"][0]["hangouts"].values():
        if h["idle_clip_id"]:
            used.add(h["idle_clip_id"])
    assert used <= set(bank), used - set(bank)


def test_gdscript_adapter_references_only_real_clips_and_payload_keys():
    gd = os.path.join(HANDOFF, "skatepark_npc_director.gd")
    if not os.path.exists(gd):
        pytest.skip("handoff adapter not present")
    src = open(gd, encoding="utf-8").read()
    bank = live_bank()
    import re
    # any literal that looks like a clip id in the adapter must be real
    for lit in re.findall(r'"((?:UAL[12]_|100STYLE_|dd_dd)[^"]*)"', src):
        assert lit in bank, lit
    for k in PAYLOAD_KEYS:
        assert f'"{k}"' in src, k
    for fn in ("func on_trick_landed", "func on_bail", "func on_combo_milestone", "func set_time_of_day",
               "func on_carve_line", "func on_near_miss", "signal npc_reaction"):
        assert fn in src, fn


# ------------------------------------------------------------------ CLI
def test_cli_writes_timeline(tmp_path):
    out = tmp_path / "t.json"
    res = subprocess.run([sys.executable, os.path.join(ROOT, "simulate_day.py"), "--seed", "7", "--quiet",
                          "--out", str(out)], capture_output=True, text=True, cwd=ROOT)
    assert res.returncode == 0, res.stderr
    data = json.load(open(out, encoding="utf-8"))
    assert data == run_session(7)
    phases = [r["phase"] for r in data["timeline"]]
    assert [p for i, p in enumerate(phases) if i == 0 or p != phases[i - 1]] == PHASES


def test_cli_text_output_runs():
    res = subprocess.run([sys.executable, os.path.join(ROOT, "simulate_day.py"), "--seed", "3"],
                         capture_output=True, text=True, cwd=ROOT)
    assert res.returncode == 0, res.stderr
    assert "TIME -> dusk" in res.stdout
