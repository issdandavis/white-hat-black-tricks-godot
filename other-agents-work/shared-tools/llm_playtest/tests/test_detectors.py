from llmplay.detectors import (Coverage, Escalator, Finding, Step, detect_action_loop, detect_error_streak, detect_stuck, goal_success,
                               movement_intent, obs_position, obs_signature)


def S(n, action="go_to", args=None, ok=True, pos=(0.0, 0.0), sig="a", move=None, code="", place="p"):
    args = args if args is not None else {"target": "x"}
    return Step(n, action, args, ok, code, pos, sig, movement_intent(action, args) if move is None else move, place)


def test_stuck_when_movement_actions_do_not_move():
    steps = [S(i, pos=(5.0 + 0.1 * (i % 2), 1.0)) for i in range(6)]
    f = detect_stuck(steps, 6, 0.5)
    assert f and f.kind == "stuck" and f.severity == "critical"


def test_not_stuck_when_moving_or_not_enough_history_or_not_movement():
    assert detect_stuck([S(i, pos=(float(i), 0.0)) for i in range(6)], 6, 0.5) is None
    assert detect_stuck([S(i) for i in range(5)], 6, 0.5) is None
    mixed = [S(i) for i in range(5)] + [S(5, "talk", {"id": "x"})]
    assert detect_stuck(mixed, 6, 0.5) is None
    assert detect_stuck([S(i, pos=None) for i in range(6)], 6, 0.5) is None


def test_movement_intent():
    assert movement_intent("go_to", {"target": "x"})
    assert movement_intent("low", {"move": [0, -1]})
    assert not movement_intent("low", {"move": [0, 0]})
    assert not movement_intent("low", {"look": [1, 0]})
    assert not movement_intent("talk", {"id": "x"})


def test_repeat_loop_needs_no_progress():
    same = [S(i, "interact", {"id": "pc"}, pos=(1.0, 1.0), sig="s") for i in range(4)]
    assert detect_action_loop(same, 4, 3).kind == "action_loop"
    progressing = [S(i, "interact", {"id": "pc"}, sig=f"s{i}") for i in range(4)]
    assert detect_action_loop(progressing, 4, 3) is None
    assert detect_action_loop(same[:3], 4, 3) is None


def test_wait_and_observe_need_double_repeats():
    w = [S(i, "wait", {"minutes": 5}, sig="s") for i in range(4)]
    assert detect_action_loop(w, 4, 3) is None
    w = [S(i, "wait", {"minutes": 5}, sig="s") for i in range(8)]
    assert detect_action_loop(w, 4, 3) is not None


def test_cycle_loop():
    a, b = ("low", {"look": [0.5, 0]}), ("low", {"look": [-0.5, 0]})
    steps = [S(i, *(a if i % 2 == 0 else b), sig="same") for i in range(6)]
    f = detect_action_loop(steps, 4, 3)
    assert f and "cycle of 2" in f.detail
    steps = [S(i, *(a if i % 2 == 0 else b), sig=f"s{i}") for i in range(6)]
    assert detect_action_loop(steps, 4, 3) is None


def test_error_streak_severity():
    steps = [S(i, ok=False, code="too_far") for i in range(5)]
    f = detect_error_streak(steps, 5)
    assert f.kind == "error_streak" and f.severity == "minor"
    steps = [S(i, ok=False, code="busy") for i in range(5)]
    assert detect_error_streak(steps, 5).severity == "major"
    assert detect_error_streak(steps[:4], 5) is None
    steps[-1].ok = True
    assert detect_error_streak(steps, 5) is None


def test_busy_streak_with_an_escape_hint_is_the_models_mistake():
    hinted = [S(i, ok=False, code="busy") for i in range(5)]
    for st in hinted:
        st.error_msg = "a scene is playing (hang_landing): use wait or observe"
    assert detect_error_streak(hinted, 5).severity == "minor"
    stuck = [S(i, ok=False, code="busy") for i in range(5)]
    for st in stuck:
        st.error_msg = "the PC terminal is open"          # no way out is offered: a possible soft-lock
    assert detect_error_streak(stuck, 5).severity == "major"


def test_escalator_warn_then_recover():
    e = Escalator(patience=3)
    f = Finding("stuck", "d", "critical")
    new, esc = e.update(1, [f])
    assert len(new) == 1 and not esc and new[0]["severity"] == "minor"
    e.update(2, [f])
    e.update(3, [])
    recs = e.all_records()
    assert len(recs) == 1 and recs[0]["recovered"] is True and recs[0]["severity"] == "minor"


def test_escalator_persisting_condition_escalates_once():
    e = Escalator(patience=2)
    f = Finding("action_loop", "d", "major")
    seen = []
    for step in range(1, 6):
        new, esc = e.update(step, [f])
        seen.append((len(new), len(esc)))
    assert seen == [(1, 0), (0, 0), (0, 1), (0, 0), (0, 0)]
    rec = e.all_records()[0]
    assert rec["escalated"] and rec["severity"] == "major" and not rec["recovered"]


def test_escalator_recurrence_creates_new_record():
    e = Escalator(patience=3)
    f = Finding("stuck", "d", "critical")
    e.update(1, [f]); e.update(2, []); e.update(5, [f])
    assert [r["step"] for r in e.all_records()] == [1, 5]


def test_obs_helpers():
    o = {"jules": {"pos": [1.0, 0.0, 2.5]}, "place": "apt", "dialogue": {"line": "hi"}, "menu": {"title": "PC"}, "objective": {"step": "s1"}, "focus": {"id": "pc"},
         "clock": "07:30", "step": 3}
    assert obs_position(o) == (1.0, 2.5)
    assert obs_position({}) is None and obs_position({"jules": {"pos": [1, 2]}}) is None
    a = obs_signature(o)
    o2 = dict(o, clock="07:45", step=4)
    assert obs_signature(o2) == a                       # clock / step counters are not progress
    o3 = dict(o, jules={"pos": [1.0, 0.0, 4.0]})
    assert obs_signature(o3) != a


def test_coverage_tracks_places_ids_distance():
    c = Coverage()
    c.observe({"place": "apt", "area": "Apartment", "jules": {"pos": [0, 0, 0]}, "nearby": [{"id": "pc"}, {"id": "bed"}]})
    c.observe({"place": "quad", "area": "Quad", "jules": {"pos": [3, 0, 4]}, "nearby": [{"id": "pc"}], "menu": {"title": "M"}, "dialogue": {"speaker": "DEZ"}})
    c.observe({"place": "quad", "jules": {"pos": [500, 0, 400]}})                    # teleport is not walked distance
    c.record_action("interact", {"id": "pc"}, True, "")
    c.record_action("talk", {"id": "dez"}, True, "")
    c.record_action("interact", {"id": "far"}, False, "too_far")
    s = c.summary()
    assert s["n_places"] == 2 and s["interactables_seen"] == 2 and s["distance_m"] == 5.0
    assert s["interacted"] == ["pc"] and s["talked_to"] == ["dez"] and s["bridge_errors_by_code"] == {"too_far": 1}
    assert s["menus_seen"] == ["M"] and s["speakers"] == ["DEZ"]


def test_goal_success_conditions():
    c = Coverage()
    g = {"success": {"min_places": 2, "min_talks": 1}}
    assert goal_success({}, c, {}, 3) is None
    assert goal_success(g, c, {}, 3) is False
    c.places.update({"a", "b"}); c.talked.add("x")
    assert goal_success(g, c, {}, 3) is True
    assert goal_success({"success": {"obs_done": True}}, c, {"done": False}, 1) is False
    assert goal_success({"success": {"obs_done": True}}, c, {"done": True}, 1) is True
    assert goal_success({"success": {"min_steps": 5}}, c, {}, 4) is False
