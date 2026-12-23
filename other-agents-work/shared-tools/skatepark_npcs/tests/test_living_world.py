"""Tests for Fable Bowerstone living-world upgrades: bark bag, reputation/memory, ambient micro-life."""
from __future__ import annotations

from collections import Counter

from skatepark_npcs import PAYLOAD_KEYS, SkateparkNPCEngine, run_session
from skatepark_npcs.roster import BARKS, PHASES


def test_anti_repetition_bark_bag_eliminates_back_to_back_and_cuts_repeat_rate():
    session = run_session(seed=7)
    barks = []
    prev = ""
    for rec in session["timeline"]:
        for r in rec.get("reactions", []):
            bt = r.get("bark_text", "")
            if bt:
                assert bt != prev, f"back-to-back repeated bark: {bt!r}"
                prev = bt
                barks.append(bt)
    unique = len(set(barks))
    repeat_rate = (len(barks) - unique) / max(len(barks), 1)
    assert repeat_rate < 0.35, f"repeat_rate too high: {repeat_rate:.1%}"
    # No spoken line should dominate like the old 8x 'Nice!'
    counts = Counter(barks)
    assert counts.most_common(1)[0][1] <= 4


def test_session_reputation_progression_and_comeback_memory():
    eng = SkateparkNPCEngine(seed=11, time_of_day="midday")
    assert eng.session_reputation()["tier"] == "new_face"

    # Two bails -> rough_session + rough_session encourager bark
    eng.handle_event({"type": "bail", "zone": "bowl_lip", "t": 10.0, "severity": "minor", "board_flew": False})
    r2 = eng.handle_event({"type": "bail", "zone": "bowl_lip", "t": 16.0, "severity": "hard", "board_flew": True})
    assert r2["reputation"]["tier"] == "rough_session"
    assert r2["reputation"]["bail_streak"] == 2
    enc_barks = [r["bark_text"] for r in r2["reactions"] if r["reaction_type"] == "encourage"]
    assert enc_barks and any(b in BARKS["rep_rough_session"] for b in enc_barks)

    # Land a clean trick right after -> comeback_kid + comeback bark
    r3 = eng.handle_event({"type": "trick_landed", "zone": "bowl_lip", "t": 25.0,
                           "trick": "kickflip", "air_height": 1.3, "cleanliness": 0.95})
    assert r3["reputation"]["tier"] == "comeback_kid"
    cheer_barks = [r["bark_text"] for r in r3["reactions"] if r["reaction_type"] == "cheer"]
    assert cheer_barks and any(b in BARKS["rep_comeback"] for b in cheer_barks)

    # Keep landing -> local_legend + signature_zone
    for i, t in enumerate((30.0, 35.0, 40.0), start=2):
        res = eng.handle_event({"type": "trick_landed", "zone": "bowl_lip", "t": t,
                                "trick": "fs_air", "air_height": 1.4, "cleanliness": 0.95})
    assert res["reputation"]["tier"] == "local_legend"
    assert res["reputation"]["signature_zone"] == "bowl_lip"


def test_reputation_and_bark_history_survive_json_roundtrip():
    eng = SkateparkNPCEngine(seed=5, time_of_day="golden_hour")
    eng.handle_event({"type": "trick_landed", "zone": "bowl_lip", "t": 10.0,
                      "trick": "indy", "air_height": 1.5, "cleanliness": 0.9})
    eng.tick_ambient(25.0)
    saved = eng.to_json()
    restored = SkateparkNPCEngine.from_json(saved)
    assert restored.session_reputation() == eng.session_reputation()
    assert restored._bark_history == eng._bark_history
    assert restored._last_bark_text == eng._last_bark_text


def test_tick_ambient_peer_banter_and_phase_callouts():
    eng = SkateparkNPCEngine(seed=7, time_of_day="midday")
    a1 = eng.tick_ambient(15.0)
    assert a1["kind"] == "ambient"
    assert len(a1["reactions"]) == 2
    assert a1["reactions"][0]["reaction_type"] == "ambient_banter"
    assert a1["reactions"][1]["reaction_type"] == "ambient_nod"
    for r in a1["reactions"]:
        for k in PAYLOAD_KEYS:
            assert k in r

    # Cooldown prevents spam 5 seconds later
    a_cd = eng.tick_ambient(20.0)
    assert a_cd["reactions"] == []

    # After cooldown, emits a phase atmosphere callout
    a2 = eng.tick_ambient(35.0)
    assert len(a2["reactions"]) == 1
    assert a2["reactions"][0]["reaction_type"] == "ambient_phase_callout"
    assert a2["reactions"][0]["bark_text"] in BARKS["ambient_midday"]

    # Deterministic across identical seeds
    eng2 = SkateparkNPCEngine(seed=7, time_of_day="midday")
    assert eng2.tick_ambient(15.0) == a1
    assert eng2.tick_ambient(35.0) == a2


def test_ambient_phase_callouts_cover_all_four_phases():
    for i, ph in enumerate(PHASES):
        eng = SkateparkNPCEngine(seed=3, time_of_day=ph)
        eng.tick_ambient(10.0)   # banter
        r = eng.tick_ambient(30.0)  # phase callout
        assert len(r["reactions"]) == 1
        assert r["reactions"][0]["bark_text"] in BARKS["ambient_" + ph]
