import pytest
from campusos.reputation import ReputationLedger, FACTIONS
from campusos.habits import make_mara, MARA_SCHEDULE, MIN_DAY, FORBIDDEN_ACTIONS, WITHDRAWAL_MINUTES

def T(day, hh, mm=0):
    return day * MIN_DAY + hh * 60 + mm
COUNTER = "student_union_counter"


def test_seven_factions():
    assert len(FACTIONS) == 7 and len(set(FACTIONS)) == 7


def test_up_and_down_tracked_per_faction():
    l = ReputationLedger()
    l.record("prestige_cliques", "up", "public", 2)
    l.record("first_years", "down", "private", 1)
    assert l.respect["prestige_cliques"] == 4 and l.notoriety["prestige_cliques"] == 0
    assert l.notoriety["first_years"] == 1 and l.respect["first_years"] == 0


def test_public_cruelty_and_private_kindness_do_not_cancel():
    l = ReputationLedger()
    for _ in range(10):
        l.record("service_staff", "up", "private", 1)       # sweet at the counter
    assert l.informant_payoff()
    l.record("service_staff", "down", "public", 2)           # cruel on the quad
    s = l.standing("service_staff")
    assert s["respect"] == 10 and s["notoriety"] == 4        # neither erased the other
    assert s["label"] == "mixed"
    assert not l.informant_payoff()                           # no Act II informant payoff
    for _ in range(50):
        l.record("service_staff", "up", "private", 1)        # more kindness never washes it out
    assert l.notoriety["service_staff"] == 4 and not l.informant_payoff()


def test_cruelty_then_kindness_order_independent():
    a, b = ReputationLedger(), ReputationLedger()
    for l, order in ((a, ("up", "down")), (b, ("down", "up"))):
        for d in order:
            l.record("faculty_tas", d, "public", 2)
    assert a.standing("faculty_tas") == b.standing("faculty_tas")
    assert not hasattr(a, "net") and "net" not in a.standing("faculty_tas")


def test_validation_and_round_trip():
    l = ReputationLedger()
    for args in (("nope", "up"), ("service_staff", "sideways"), ("service_staff", "up", "loud"),
                 ("service_staff", "up", "public", 0), ("service_staff", "up", "public", 99),
                 ("service_staff", "up", "public", True)):
        with pytest.raises(ValueError):
            l.record(*args)
    l.record("act2_unit", "down", "public", 3)
    assert ReputationLedger.from_dict(l.to_dict()).to_dict() == l.to_dict()


# ------------------------- Mara -------------------------
def test_mara_schedule_tue_to_sat_including_close():
    m = make_mara()
    assert m.position_at(T(1, 13)) == COUNTER              # Tue open of shift
    assert m.position_at(T(5, 20, 59)) == COUNTER          # Sat, right before close
    assert m.position_at(T(5, 21, 0)) != COUNTER
    assert m.position_at(T(0, 15)) == "offsite"            # Monday off
    assert m.position_at(T(6, 15)) == "offsite"            # Sunday off
    assert m.position_at(T(2, 21, 30)) == "last_bus"       # her own bus after close
    assert m.position_at(T(2, 3)) == "offsite"


def test_position_never_depends_on_jules_no_stalking():
    import inspect
    m = make_mara()
    assert "jules" not in str(inspect.signature(m.position_at)).lower()
    baseline = [m.position_at(t) for t in range(0, 14 * MIN_DAY, 7)]
    # hammer her with every kind of interaction from everywhere; her day must not change
    for t in range(0, 14 * MIN_DAY, 53):
        for loc in ("dorm", "quad", COUNTER, "offsite", "last_bus"):
            m.interact(t, loc, "linger", "cruel", pushy=True)
            m.interact(t, loc, "follow", "kind")
    assert [m.position_at(t) for t in range(0, 14 * MIN_DAY, 7)] == baseline
    assert m.schedule is MARA_SCHEDULE


def test_no_follow_actions_offered_or_accepted():
    m = make_mara()
    t = T(1, 14)
    acts = m.available_actions(t, COUNTER)
    assert acts and not set(acts) & set(FORBIDDEN_ACTIONS)
    assert m.available_actions(t, "dorm") == []             # off-shift/elsewhere: nothing at all
    assert m.available_actions(T(0, 14), COUNTER) == []     # Monday she isn't there
    for a in FORBIDDEN_ACTIONS:
        assert m.interact(t, COUNTER, a)["status"] == "unsupported_action"
    r = m.interact(T(1, 8), COUNTER, "order")               # before shift
    assert r["status"] == "not_here" and m.visits == 0
    assert m.interact(t, "dorm", "order")["status"] == "not_here"
    assert m.interact(T(0, 14), COUNTER, "order")["status"] == "not_here"  # her day off


def test_visit_cap_one_per_shift_and_tiers():
    m = make_mara()
    assert m.tier() == "scripted"
    r = m.interact(T(1, 14), COUNTER, "order")
    assert r["counted"] and m.visits == 1
    assert not m.interact(T(1, 15), COUNTER, "conversation")["counted"]   # same shift
    assert m.visits == 1
    kinds = ["conversation", "help_task", "linger", "order", "conversation", "order", "linger"]
    for i, k in enumerate(kinds):
        day = 2 + i if (2 + i) % 7 in (1, 2, 3, 4, 5) else None
    day = 2
    tiers = []
    for k in ["conversation", "help_task"]:
        assert m.interact(T(day, 14), COUNTER, k)["counted"]; tiers.append(m.tier()); day += 1
    assert m.visits == 3 and m.tier() == "familiar"
    d = 4
    done = 3
    for d in (5, 8, 9, 10, 11, 12):                           # Sat, Tue..Sat of next week
        if m.visits >= 8: break
        assert m.interact(T(d, 14), COUNTER, "order", "kind")["counted"]
    assert m.visits == 8 and m.tier() == "adaptive"


def test_familiar_needs_two_interaction_types():
    m = make_mara()
    for d in (1, 2, 3):
        m.interact(T(d, 14), COUNTER, "order")
    assert m.visits == 3 and m.tier() == "scripted"
    m.interact(T(4, 14), COUNTER, "linger")
    assert m.tier() == "familiar"


def test_last_bus_ride_is_on_her_schedule():
    m = make_mara()
    r = m.interact(T(1, 21, 30), "last_bus", "linger")
    assert r["status"] == "ok" and r["counted"]
    assert m.interact(T(1, 21, 30), COUNTER, "linger")["status"] == "not_here"   # he missed her; she doesn't come looking


def test_cruelty_causes_withdrawal_and_cooldown():
    m = make_mara()
    t = T(1, 14)
    r = m.interact(t, COUNTER, "conversation", "cruel")
    assert r["status"] == "withdrawn" and m.boundary == "withdrawn"
    assert {"faction": "service_staff", "direction": "down", "visibility": "private", "magnitude": 1.0} in r["reputation_effects"]
    assert m.position_at(t + 5) == COUNTER                      # still working her shift
    for off in (30, MIN_DAY, WITHDRAWAL_MINUTES - 1):
        r = m.interact(t + off, m.position_at(t + off) if m.position_at(t + off) != "offsite" else "x", "order", "kind")
        assert r["status"] in ("refused", "not_here") and not r.get("counted")
    assert m.visits == 0
    # after cooldown: caution, then open again
    t2 = T(5, 14)   # > 2 days later, a shift day
    assert t2 >= t + WITHDRAWAL_MINUTES
    r = m.interact(t2, COUNTER, "order", "kind")
    assert m.boundary == "caution" and r["counted"]
    m.refresh(t2 + MIN_DAY)
    assert m.boundary == "open"


def test_pushy_after_boundary_escalates():
    m = make_mara()
    t = T(2, 14)
    assert m.interact(t, COUNTER, "conversation", pushy=True)["status"] == "boundary_set"
    assert m.boundary == "caution"
    assert m.interact(t + 5, COUNTER, "conversation", pushy=True)["status"] == "withdrawn"
    assert m.boundary == "withdrawn" and m.visits == 0


def test_boundary_break_blocks_adaptive():
    m = make_mara()
    for d in (1, 2, 3, 4, 5, 8, 9, 10):
        m.interact(T(d, 14), COUNTER, "order" if d % 2 else "linger")
    assert m.tier() == "adaptive"
    m.interact(T(11, 14), COUNTER, "order", pushy=True)
    assert m.tier() != "adaptive"


def test_npc_state_round_trip_and_schedule_not_editable():
    m = make_mara()
    m.interact(T(1, 14), COUNTER, "order")
    m.interact(T(2, 14), COUNTER, "linger", "cruel")
    d = m.to_dict()
    m2 = make_mara(); m2.load(d)
    assert m2.to_dict() == d
    d["schedule_id"] = "hacked"
    with pytest.raises(ValueError):
        make_mara().load(d)
    d2 = m.to_dict(); d2["boundary"] = "evil"
    with pytest.raises(ValueError):
        make_mara().load(d2)
