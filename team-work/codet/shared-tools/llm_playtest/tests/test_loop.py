import json

import pytest

from conftest import ScriptedLLM, act
from llmplay.bridge import BridgeClient
from llmplay.client import LLMAuthError, LLMError
from llmplay.fakebridge import FakeTown
from llmplay.frames import FrameSource
from llmplay.loop import Config, PlaytestRun
from llmplay.mock import MockClient
from llmplay.prompts import load_goal

GOAL = {"id": "t", "title": "T", "persona": "p", "goal": "g", "max_steps": 10, "success": {}}


def run(srv, llm, goal=None, frames=None, **cfg):
    b = BridgeClient("127.0.0.1", srv.port, connect_timeout=2, call_timeout=cfg.pop("call_timeout", 3)).connect()
    try:
        return PlaytestRun(b, llm, goal or dict(GOAL), Config(**{"max_steps": 10, **cfg}), frames, {"provider": "test", "model": "scripted"}).run()
    finally:
        b.close()


def test_happy_path_executes_actions_and_reports(town_server):
    srv = town_server()
    llm = ScriptedLLM([act("go_to", target="pc_1"), act("interact", id="pc_1"), act("choose", index=1), act("go_to", target="cafe_row")], loop_last=False)
    llm.replies.append({**act("observe"), "done": True, "goal_met": True})
    rep = run(srv, llm, max_steps=10)
    assert rep["verdict"] == "pass" and rep["exit_code"] == 0 and rep["stop_reason"] == "model_done"
    assert rep["run"]["steps_taken"] == 5 and rep["goal"]["model_claimed_done"] and rep["goal"]["model_goal_met"] is True
    assert [s["action"] for s in rep["steps"]] == ["go_to", "interact", "choose", "go_to", "observe"]
    assert rep["coverage"]["interacted"] == ["pc_1"] and "cafe_row" in rep["coverage"]["places_visited"]
    assert rep["llm"]["tokens"]["total"] == 50 and rep["bridge"]["calls"] == 7
    # the actions really reached the bridge in protocol form, and WITHOUT an "id" that would clobber the object id
    reqs = srv.town.requests
    assert {"action": "interact", "id": "pc_1"} in reqs
    assert all(r.get("id") in (None, "pc_1") for r in reqs)


def test_hello_reset_places_are_sent_first_with_seed(town_server):
    srv = town_server()
    run(srv, ScriptedLLM([{**act("observe"), "done": True}]), seed=42, start="day2")
    assert [r["action"] for r in srv.town.requests[:3]] == ["hello", "reset", "places"]
    assert srv.town.requests[1] == {"action": "reset", "seed": 42, "start": "day2"}


def test_no_reset_attaches(town_server):
    srv = town_server()
    run(srv, ScriptedLLM([{**act("observe"), "done": True}]), do_reset=False)
    assert "reset" not in [r["action"] for r in srv.town.requests]


def test_malformed_json_is_repaired_with_a_reprompt(town_server):
    srv = town_server()
    llm = ScriptedLLM(["Sorry, I will go {action go_to", act("go_to", target="pc_1"), {**act("observe"), "done": True}], loop_last=False)
    rep = run(srv, llm)
    assert rep["llm"]["malformed_replies"] == 1 and rep["llm"]["repaired"] == 1 and rep["llm"]["fallbacks"] == 0
    assert rep["steps"][0]["action"] == "go_to" and rep["steps"][0]["repaired"] is True
    repair_turn = llm.calls[1]
    assert repair_turn[-1]["content"].startswith("Your last reply could not be used")
    assert repair_turn[-2]["role"] == "assistant"


def test_unrecoverable_reply_falls_back_to_observe(town_server):
    srv = town_server()
    llm = ScriptedLLM(["garbage", "still garbage", act("go_to", target="pc_1"), {**act("observe"), "done": True}], loop_last=False)
    rep = run(srv, llm)
    assert rep["steps"][0]["action"] == "observe" and rep["steps"][0]["fallback"] and rep["llm"]["fallbacks"] == 1
    assert rep["verdict"] == "pass"


def test_invalid_args_are_rejected_before_the_bridge(town_server):
    srv = town_server()
    llm = ScriptedLLM([act("low", move=[0, 9]), act("observe"), {**act("observe"), "done": True}], loop_last=False)
    rep = run(srv, llm, repair_attempts=0)
    assert rep["steps"][0]["fallback"] and not any(r["action"] == "low" for r in srv.town.requests)


def test_endless_garbage_aborts_as_llm_unusable(town_server):
    srv = town_server()
    rep = run(srv, ScriptedLLM(["nope"]), malformed_abort=3)
    assert rep["stop_reason"] == "llm_unusable" and rep["verdict"] == "fail" and rep["exit_code"] == 1
    assert rep["failures"][0]["kind"] == "llm_unusable"


def test_stuck_is_detected_and_fails_the_run(town_server):
    srv = town_server(bounds=(-60, -3, 60, 60), start=(0.0, -3.0))
    n = iter(range(1000))
    llm = ScriptedLLM([lambda m: act("low", move=[0, -1], frames=10 + next(n))])
    rep = run(srv, llm, max_steps=30)
    assert rep["stop_reason"] == "stuck" and rep["verdict"] == "fail" and rep["exit_code"] == 1
    st = [a for a in rep["anomalies"] if a["kind"] == "stuck"][0]
    assert st["severity"] == "critical" and st["escalated"]
    assert any("not making progress" in json.dumps(c[-1]) for c in llm.calls)           # the model was told before it was failed


def test_stuck_that_recovers_is_only_a_warning(town_server):
    srv = town_server(bounds=(-60, -3, 60, 60), start=(0.0, -3.0))
    n = iter(range(1000))
    seq = [lambda m: act("low", move=[0, -1], frames=10 + next(n))] * 7
    llm = ScriptedLLM(seq + [act("go_to", target="quad"), {**act("observe"), "done": True}], loop_last=False)
    rep = run(srv, llm, patience=5, max_steps=12)
    st = [a for a in rep["anomalies"] if a["kind"] == "stuck"]
    assert st and st[0]["recovered"] and st[0]["severity"] == "minor"
    assert rep["verdict"] == "pass"


def test_action_loop_detected(town_server):
    srv = town_server()
    llm = ScriptedLLM([lambda m: act("low", look=[0.5, 0]), lambda m: act("low", look=[-0.5, 0])])
    rep = run(srv, llm, max_steps=20)
    assert rep["stop_reason"] == "action_loop" and rep["exit_code"] == 1


def test_llm_flagged_bug_fails_at_threshold(town_server):
    srv = town_server()
    flagged = {**act("observe"), "bug_flag": {"severity": "major", "summary": "table has no collision"}}
    rep = run(srv, ScriptedLLM([flagged, {**act("observe"), "done": True}], loop_last=False))
    assert rep["verdict"] == "fail" and rep["bugs"][0]["summary"] == "table has no collision" and rep["failures"][0]["kind"] == "llm_bug"
    minor = {**act("observe"), "bug_flag": {"severity": "minor", "summary": "odd"}}
    rep = run(srv, ScriptedLLM([minor, {**act("observe"), "done": True}], loop_last=False))
    assert rep["verdict"] == "pass" and len(rep["bugs"]) == 1
    rep = run(srv, ScriptedLLM([minor, {**act("observe"), "done": True}], loop_last=False), fail_on="minor")
    assert rep["verdict"] == "fail"


def test_bridge_disconnect_mid_run_is_critical_and_still_reports(town_server):
    srv = town_server(drop_after=6)
    llm = ScriptedLLM([act("go_to", target="pc_1"), act("go_to", target="quad"), act("go_to", target="lab")])
    rep = run(srv, llm, max_steps=10)
    assert rep["stop_reason"] == "bridge_disconnect" and rep["verdict"] == "fail"
    assert rep["failures"][0]["severity"] == "critical" and rep["steps"][-1]["bridge_ok"] is None


def test_bridge_timeout_is_reported(town_server):
    srv = town_server(hang_at=5, hang_s=2.0)
    rep = run(srv, ScriptedLLM([act("go_to", target="pc_1")]), call_timeout=0.4)
    assert rep["stop_reason"] == "bridge_timeout" and rep["exit_code"] == 1


def test_garbage_from_bridge_is_a_protocol_failure(town_server):
    srv = town_server(garbage_at=5)
    rep = run(srv, ScriptedLLM([act("go_to", target="pc_1")]))
    assert rep["stop_reason"] == "bridge_protocol_error" and rep["exit_code"] == 1


def test_bridge_busy_is_reported(town_server):
    srv = town_server()
    hog = BridgeClient("127.0.0.1", srv.port, connect_timeout=2).connect()
    hog.hello()
    try:
        rep = run(srv, ScriptedLLM([act("observe")]))
    finally:
        hog.close()
    assert rep["stop_reason"] == "bridge_busy" and rep["exit_code"] == 1


def test_expected_refusals_are_not_bugs_but_unexpected_codes_are(town_server):
    srv = town_server()
    llm = ScriptedLLM([act("interact", id="pc_1"), {**act("observe"), "done": True}], loop_last=False)
    rep = run(srv, llm)
    assert rep["steps"][0]["error"]["code"] == "too_far" and rep["verdict"] == "pass"
    assert rep["coverage"]["bridge_errors_by_code"] == {"too_far": 1}
    srv2 = town_server(error_at=4)                         # request 4 = the model's first action -> {"code": "internal"}
    rep = run(srv2, ScriptedLLM([act("observe"), {**act("observe"), "done": True}], loop_last=False))
    assert any(a["kind"] == "unexpected_error_code" for a in rep["anomalies"]) and rep["verdict"] == "fail"


def test_error_streak_stops_the_run_but_is_not_a_bug_for_model_mistakes(town_server):
    srv = town_server()
    n = iter(range(100))
    llm = ScriptedLLM([lambda m: act("interact", id="pc_1") if next(n) % 2 else act("talk", id="npc_dez")])
    rep = run(srv, llm, max_steps=30, patience=1)
    assert rep["stop_reason"] in ("error_streak", "action_loop")


def test_goal_success_conditions_stop_the_run(town_server):
    srv = town_server()
    goal = dict(GOAL, success={"min_places": 3})
    llm = ScriptedLLM([act("go_to", target="cafe_row"), act("go_to", target="quad"), act("go_to", target="lab")])
    rep = run(srv, llm, goal=goal)
    assert rep["stop_reason"] == "goal_met" and rep["goal"]["conditions_met"] is True and rep["run"]["steps_taken"] == 2


def test_require_goal(town_server):
    srv = town_server()
    goal = dict(GOAL, success={"min_places": 99})
    rep = run(srv, ScriptedLLM([act("go_to", target="cafe_row"), {**act("observe"), "done": True}], loop_last=False), goal=goal, require_goal=True)
    assert rep["verdict"] == "fail" and rep["failures"][0]["kind"] == "goal_not_met"


def test_max_steps_and_token_budget_and_wall_clock(town_server):
    srv = town_server()
    n = iter(range(100))
    llm = ScriptedLLM([lambda m: act("go_to", target=["cafe_row", "quad", "lab", "apt"][next(n) % 4])])
    rep = run(srv, llm, max_steps=3)
    assert rep["stop_reason"] == "max_steps" and rep["run"]["steps_taken"] == 3
    llm = ScriptedLLM([lambda m: act("go_to", target=["cafe_row", "quad", "lab", "apt"][next(n) % 4])])
    rep = run(srv, llm, max_total_tokens=25, max_steps=50)
    assert rep["stop_reason"] == "token_budget" and rep["run"]["steps_taken"] == 3
    t = iter(range(0, 1000, 100))
    b = BridgeClient("127.0.0.1", srv.port, connect_timeout=2).connect()
    rep = PlaytestRun(b, ScriptedLLM([act("observe")]), dict(GOAL), Config(max_steps=20, max_wall_s=250), clock=lambda: next(t)).run()
    b.close()
    assert rep["stop_reason"] == "wall_clock"


def test_llm_api_errors_degrade_then_abort(town_server):
    srv = town_server()
    llm = ScriptedLLM([LLMError("HTTP 503: down", "server", 503, 4)])
    rep = run(srv, llm, llm_error_abort=3)
    assert rep["stop_reason"] == "llm_error" and rep["verdict"] == "fail" and rep["llm"]["llm_errors"] == 3 and len(rep["failures"]) == 1


def test_auth_failure_exits_2(town_server):
    srv = town_server()
    rep = run(srv, ScriptedLLM([LLMAuthError("HTTP 401: bad key", "auth", 401, 1)]))
    assert rep["stop_reason"] == "llm_auth_failed" and rep["exit_code"] == 2 and rep["verdict"] == "error"


def test_history_window_bounds_prompt_size(town_server):
    srv = town_server()
    n = iter(range(100))
    llm = ScriptedLLM([lambda m: act("go_to", target=["cafe_row", "quad", "lab", "apt"][next(n) % 4])])
    run(srv, llm, max_steps=12, history_window=2)
    assert max(len(c) for c in llm.calls) == 1 + 4 + 1


def test_system_prompt_lists_places_and_actions_and_goal(town_server):
    srv = town_server()
    llm = ScriptedLLM([{**act("observe"), "done": True}])
    run(srv, llm, goal=dict(GOAL, persona="a gremlin", goal="find the gizmo"))
    sysm = llm.calls[0][0]["content"]
    assert "a gremlin" in sysm and "find the gizmo" in sysm and "cafe_row" in sysm and "go_to {" in sysm and "reset" not in sysm.split("Allowed actions")[1].split("Rules")[0]
    user = llm.calls[0][-1]["content"]
    assert "OBS_JSON=" in user and user.startswith("Step 1/10")


def test_vision_sends_png_frames_as_image_url_blocks(town_server, tmp_path):
    srv = town_server(png_dir=str(tmp_path / "png"))
    llm = ScriptedLLM([act("go_to", target="pc_1"), {**act("observe"), "done": True}], loop_last=False)
    rep = run(srv, llm, frames=FrameSource(["first", "third"]))
    first_user = llm.calls[0][-1]["content"]
    assert isinstance(first_user, list) and [b["type"] for b in first_user] == ["text", "image_url", "image_url"]
    assert first_user[1]["image_url"]["url"].startswith("data:image/png;base64,")
    assert rep["run"]["vision"] and rep["llm"]["frames_sent"] >= 4 and rep["llm"]["frames_missing"] == 0
    req = [r for r in srv.town.requests if r.get("action") == "go_to"][0]
    assert req["screenshot"] is True and req["views"] == ["first", "third"] and req["view_size"] == [640, 360]
    assert isinstance(llm.calls[1][-1]["content"], list)
    assert all(isinstance(m["content"], str) for m in llm.calls[1][1:-1])     # history stays text-only (token cost)


def test_vision_without_frames_falls_back_to_text_and_says_so(town_server):
    srv = town_server()                                       # no png_dir: like --headless/--agent-fast
    llm = ScriptedLLM([act("go_to", target="pc_1"), {**act("observe"), "done": True}], loop_last=False)
    rep = run(srv, llm, frames=FrameSource(["first"]))
    assert all(isinstance(c[-1]["content"], str) for c in llm.calls)
    assert rep["llm"]["frames_sent"] == 0 and rep["llm"]["frames_missing"] >= 1
    assert any(a["kind"] == "no_frames" and a["severity"] == "info" for a in rep["anomalies"]) and rep["verdict"] == "pass"


def test_mock_explore_plays_the_fake_town_to_completion(town_server):
    srv = town_server()
    rep = run(srv, MockClient("explore", seed=1), goal=load_goal("first_day"), max_steps=40)
    assert rep["verdict"] == "pass" and rep["stop_reason"] == "goal_met" and rep["goal"]["conditions_met"] is True


@pytest.mark.parametrize("scenario,reason", [("stuck", "stuck"), ("loop", "action_loop"), ("malformed-hard", "llm_unusable"), ("llm-error", "llm_error")])
def test_mock_failure_scenarios(town_server, scenario, reason):
    srv = town_server(bounds=(-60, -3, 60, 60))
    rep = run(srv, MockClient(scenario), max_steps=40, malformed_abort=4)
    assert rep["stop_reason"] == reason and rep["exit_code"] == 1


def test_mock_malformed_recovers_and_bug_scenario(town_server):
    srv = town_server()
    rep = run(srv, MockClient("malformed", bad_turns=2), goal=load_goal("first_day"), max_steps=40)
    assert rep["llm"]["repaired"] == 2 and rep["verdict"] == "pass"
    srv = town_server()
    rep = run(srv, MockClient("bug", bug_turn=2), goal=load_goal("first_day"), max_steps=40)
    assert rep["verdict"] == "fail" and rep["bugs"]


def test_mock_plan_can_replay_raw_strings(town_server):
    srv = town_server()
    plan = ["not json", {"action": "go_to", "args": {"target": "quad"}}, {"action": "observe", "done": True}]
    rep = run(srv, MockClient("plan", plan=plan), max_steps=6, repair_attempts=0)
    assert rep["steps"][0]["fallback"] and rep["steps"][1]["action"] == "go_to"
