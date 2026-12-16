import json

import pytest

from llmplay.actions import DEFAULT_ACTIONS, DecisionError, extract_json, fallback, parse_decision


def P(obj, **kw):
    return parse_decision(obj if isinstance(obj, str) else json.dumps(obj), **kw)


def test_plain_json_full_decision():
    d = P({"action": "go_to", "args": {"target": "objective", "gait": "sprint"}, "thought": "go", "observation_note": "n",
           "bug_flag": None, "done": False})
    assert d.action == "go_to" and d.args == {"target": "objective", "gait": "sprint"} and d.thought == "go" and d.note == "n" and not d.done
    assert d.request() == {"action": "go_to", "target": "objective", "gait": "sprint"}


def test_flat_form_and_aliases():
    d = P({"action": "go_to", "place": "cafe_row"})
    assert d.args == {"target": "cafe_row"}
    assert P({"action": "talk", "target": "npc_dez"}).args == {"id": "npc_dez"}


def test_fenced_and_prose_wrapped_json():
    raw = 'Sure, here you go:\n```json\n{"action": "observe", "args": {}}\n```\nHope that helps'
    assert P(raw).action == "observe"
    raw2 = 'I will do {"action": "wait", "args": {"minutes": 5}, "thought": "a } brace in a string"} ok'
    d = P(raw2)
    assert d.action == "wait" and d.thought == "a } brace in a string"


@pytest.mark.parametrize("raw", ["", "   ", "no json here", "{action: go_to}", "[1,2]", '{"action": '])
def test_malformed_raises_decision_error(raw):
    with pytest.raises(DecisionError):
        parse_decision(raw)


@pytest.mark.parametrize("obj,why", [
    ({"action": 5}, "string"),
    ({"action": "reset"}, "reserved"),
    ({"action": "quit"}, "reserved"),
    ({"action": "profile"}, "reserved"),
    ({"action": "teleport"}, "unknown"),
    ({"action": "attack"}, "unknown"),                       # stubs are not allowed unless enabled
    ({"action": "go_to", "args": {}}, "target"),
    ({"action": "go_to", "args": {"target": ""}}, "target"),
    ({"action": "go_to", "args": {"target": "x", "gait": "fly"}}, "gait"),
    ({"action": "go_to", "args": {"target": "x", "via": "taxi"}}, "via"),
    ({"action": "go_to", "args": {"target": "x" * 200}}, "long"),
    ({"action": "interact", "args": {}}, "id"),
    ({"action": "choose", "args": {"index": "0"}}, "index"),
    ({"action": "choose", "args": {"index": -1}}, "index"),
    ({"action": "choose", "args": {"index": True}}, "index"),
    ({"action": "wait", "args": {}}, "exactly one"),
    ({"action": "wait", "args": {"minutes": 5, "seconds": 5}}, "exactly one"),
    ({"action": "wait", "args": {"minutes": 99999}}, "within"),
    ({"action": "low", "args": {}}, "needs"),
    ({"action": "low", "args": {"move": [0, 5]}}, "within"),
    ({"action": "low", "args": {"move": [0]}}, "pair"),
    ({"action": "low", "args": {"move": [0, -1], "frames": 0}}, "frames"),
    ({"action": "low", "args": {"move": [0, -1], "frames": 601}}, "frames"),
    ({"action": "low", "args": {"buttons": {"fly": True}}}, "button"),
    ({"action": "low", "args": {"buttons": {"jump": "yes"}}}, "true/false"),
    ({"action": "skate_trick", "args": {"name": "kickflip"}}, "ollie"),
    ({"action": "go_to", "args": "objective"}, "object"),
])
def test_validation_rejects(obj, why):
    with pytest.raises(DecisionError):
        P(obj)


def test_valid_low_wait_choose_trick():
    d = P({"action": "low", "args": {"move": [0, -1], "look": [0.3, -0.1], "buttons": {"sprint": True}, "frames": 30}})
    assert d.args == {"move": [0, -1], "look": [0.3, -0.1], "buttons": {"sprint": True}, "frames": 30}
    assert P({"action": "low", "args": {"look": [3, 0]}}).args["frames"] == 6
    assert P({"action": "wait", "args": {"seconds": 12}}).args == {"seconds": 12}
    assert P({"action": "wait", "args": {"minutes": 10, "skip": True}}).args == {"minutes": 10, "skip": True}
    assert P({"action": "choose", "args": {"index": 2}}).args == {"index": 2}
    assert P({"action": "skate_trick", "args": {"name": "ollie"}}).args == {"name": "ollie"}


def test_stub_actions_only_when_enabled():
    assert P({"action": "dodge"}, allowed=DEFAULT_ACTIONS + ["dodge"]).action == "dodge"


def test_extra_args_are_dropped_and_reported():
    d = P({"action": "observe", "args": {"verbose": True}})
    assert d.args == {} and d.dropped_args == ["verbose"]


@pytest.mark.parametrize("flag,sev,txt", [
    ({"severity": "critical", "summary": "fell through floor"}, "critical", "fell through floor"),
    ("camera clips the wall", "major", "camera clips the wall"),
    (True, "major", "(model flagged a bug without details)"),
    ({"severity": "catastrophic", "summary": "x"}, "major", "x"),
    ({"severity": "minor"}, "minor", "(no summary)"),
])
def test_bug_flag_normalisation(flag, sev, txt):
    d = P({"action": "observe", "bug_flag": flag})
    assert d.bug == {"severity": sev, "summary": txt}


@pytest.mark.parametrize("flag", [None, False, "", "none", {}])
def test_no_bug(flag):
    assert P({"action": "observe", "bug_flag": flag}).bug is None


def test_done_and_goal_met():
    d = P({"action": "observe", "done": "true", "goal_met": True})
    assert d.done is True and d.goal_met is True
    assert P({"action": "observe"}).done is False and P({"action": "observe"}).goal_met is None


def test_fallback_is_a_safe_read_only_action():
    f = fallback("garbled")
    assert f.action == "observe" and f.fallback and f.request() == {"action": "observe"}


def test_extract_json_prefers_whole_document():
    assert extract_json('{"a": {"b": 1}}') == {"a": {"b": 1}}
