import pytest

from arcadeh import cabinets
from arcadeh.cabinets import parry_pulse_ref as pp
from arcadeh.sim import ArcadeSim, validate_manifest


def fresh(seed=7, **tun):
    s = pp.ParryPulseSim()
    s.reset(seed, tun)
    s.events()
    return s


def run_until(s, tick, inputs=None):
    while s.tick < tick and not s.is_done():
        s.step(inputs or {})


def test_contract_methods_exist():
    s = fresh()
    assert isinstance(s, ArcadeSim)
    for m in ("reset", "step", "observe", "events", "is_done", "score", "state_hash", "outcome", "snapshot"):
        assert callable(getattr(s, m))


def test_manifest_valid_and_defaults_are_todays_numbers():
    m = pp.MANIFEST
    assert validate_manifest(m) == []
    t = m["tunables"]
    assert (t["tell_s_min"], t["tell_s_max"]) == (0.467, 0.60)
    assert t["parry_window_s"] == 0.22 and t["input_buffer_s"] == 0.15 and t["hold_heavy_s"] == 0.40
    assert m["tick_hz"] == 60


def test_validate_manifest_catches_problems():
    errs = validate_manifest({"id": "Bad-Id", "tick_hz": 30, "inputs": {}})
    joined = " ".join(errs)
    assert "missing key: title" in joined and "tick_hz" in joined and "lower_snake_case" in joined and "at least one" in joined
    assert validate_manifest([]) == ["manifest is not a JSON object"]


def test_same_seed_same_hash_different_seed_different_schedule():
    a, b, c = fresh(1), fresh(1), fresh(2)
    assert a.state_hash() == b.state_hash()
    assert [p["impact"] for p in a.pulses] != [p["impact"] for p in c.pulses]
    for _ in range(300):
        a.step({"parry": a.tick % 7 == 0})
        b.step({"parry": b.tick % 7 == 0})
    assert a.state_hash() == b.state_hash()


def test_unknown_tunable_and_bad_range_rejected():
    s = pp.ParryPulseSim()
    with pytest.raises(ValueError, match="unknown tunable"):
        s.reset(1, {"nope": 1})
    with pytest.raises(ValueError, match="tell_s_max"):
        s.reset(1, {"tell_s_min": 0.9, "tell_s_max": 0.5})


def _first(s, kind):
    return next(p for p in s.pulses if p["kind"] == kind)


def _seed_with_first(kind):
    for seed in range(200):
        s = fresh(seed)
        if s.pulses[0]["kind"] == kind:
            return s
    raise AssertionError(kind)


def test_tell_start_event_and_observation():
    s = _seed_with_first("strike")
    p = s.pulses[0]
    run_until(s, p["onset"])
    assert s.observe()["pulse"] is not None
    s.step({})
    evs = s.events()
    assert any(e["type"] == "tell_start" and e["pulse"] == 0 for e in evs)
    ob = s.observe()["pulse"]
    assert ob["kind"] == "strike" and ob["t_to_impact_s"] > 0 and ob["window_s"] == pytest.approx(13 / 60)


def test_perfect_parry_at_impact():
    s = _seed_with_first("strike")
    p = s.pulses[0]
    run_until(s, p["impact"])
    s.step({"parry": True})
    types = [e["type"] for e in s.events()]
    assert "perfect" in types and "parry" in types
    assert s.score() == 150 and p["result"] == "perfect"


def test_early_press_whiffs_and_locks():
    s = _seed_with_first("strike")
    p = s.pulses[0]
    run_until(s, p["onset"] + 1)
    s.step({"parry": True})
    assert any(e["type"] == "whiff" for e in s.events())
    assert s.lock > 0
    s.step({})
    s.step({"parry": True})
    assert any(e["type"] == "locked" for e in s.events())


def test_input_buffer_resolves_at_window_open():
    s = _seed_with_first("strike")
    p = s.pulses[0]
    opn = p["impact"] - s.W
    run_until(s, opn - 3)
    s.step({"parry": True})
    assert any(e["type"] == "buffered" for e in s.events())
    run_until(s, opn + 1, {"parry": False})
    assert p["result"] == "parry"


def test_no_buffer_means_whiff():
    s = _seed_with_first("strike")
    s2 = fresh(s.seed, input_buffer_s=0.0)
    p = s2.pulses[0]
    run_until(s2, p["impact"] - s2.W - 3)
    s2.step({"parry": True})
    assert any(e["type"] == "whiff" for e in s2.events())


def test_missed_pulse_is_a_hit():
    s = _seed_with_first("strike")
    p = s.pulses[0]
    run_until(s, p["impact"] + s.G + 1)
    assert p["result"] == "hit" and s.hp == s.lives - 1


def test_heavy_needs_a_hold():
    s = _seed_with_first("heavy")
    p = s.pulses[0]
    run_until(s, p["impact"] - s.H)
    while p["result"] is None:
        s.step({"parry": True})
    assert p["result"] == "heavy"
    t = _seed_with_first("heavy")
    q = t.pulses[0]
    run_until(t, q["impact"])
    t.step({"parry": True})              # a tap is not a hold
    run_until(t, q["impact"] + t.G + 2)
    assert q["result"] == "hit"


def test_ring_needs_dodge_and_cooldown_blocks():
    s = _seed_with_first("ring")
    p = s.pulses[0]
    run_until(s, p["impact"] - 2)
    s.step({"dodge": True})
    assert p["result"] == "dodge"
    t = _seed_with_first("ring")
    q = t.pulses[0]
    run_until(t, q["impact"] - t.DW - 5)
    t.step({"dodge": True})               # wasted dodge burns the cooldown
    t.step({})
    run_until(t, q["impact"] - 2)
    t.step({"dodge": True})
    assert any(e["type"] == "dodge_blocked" for e in t.events())


def test_episode_ends_and_outcome_has_fail_reasons():
    s = fresh(3)
    while not s.is_done():
        s.step({})
    out = s.outcome()
    assert out["win"] is False and out["hp"] == 0 and sum(v for k, v in out["fail_reasons"].items() if k.startswith("hit:")) == 3
    assert 0 < out["survival"] < 1
    s.step({})                           # stepping a finished sim is a no-op
    assert s.outcome() == out


def test_registry():
    assert "parry_pulse_ref" in cabinets.CABINETS
    with pytest.raises(KeyError):
        cabinets.get("nope")
    assert cabinets.new_sim("parry_pulse_ref").cabinet_id == "parry_pulse_ref"


def test_render_size_and_view_defaults():
    s = fresh()
    img = pp.render(s.snapshot())
    assert img.size == (480, 270)
    assert pp.hud_truth(s.snapshot()) == {"score": "000000", "timer": "00.0", "hp": "3/3"}
