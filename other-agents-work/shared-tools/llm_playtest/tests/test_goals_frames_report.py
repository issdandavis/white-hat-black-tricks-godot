import json
from pathlib import Path

import pytest

from llmplay import prompts
from llmplay.fakebridge import tiny_png
from llmplay.frames import PNG_SIG, FrameSource
from llmplay.report import render_markdown


def test_all_builtin_goals_validate_and_have_required_personas():
    names = prompts.list_goals()
    assert {"explore_room", "try_pc_and_npc", "boundary_breaker", "first_day"} <= set(names)
    for n in names:
        g = prompts.load_goal(n)
        assert g["id"] == n and g["goal"] and g["persona"]


@pytest.mark.parametrize("bad", [
    [], {"goal": "x"}, {"id": "a"}, {"id": "a", "goal": "x", "max_steps": 0}, {"id": "a", "goal": "x", "max_steps": True},
    {"id": "a", "goal": "x", "allowed_actions": ["fly"]}, {"id": "a", "goal": "x", "success": {"nonsense": 1}},
    {"id": "a", "goal": "x", "success": {"obs_done": "yes"}}, {"id": "a", "goal": "x", "success": {"min_places": -1}},
])
def test_goal_validation_errors(bad):
    with pytest.raises(prompts.GoalError):
        prompts.validate_goal(bad)


def test_load_goal_from_file_and_text(tmp_path):
    f = tmp_path / "mine.json"
    f.write_text(json.dumps({"id": "mine", "goal": "g", "max_steps": 7}))
    assert prompts.load_goal(str(f))["max_steps"] == 7
    assert prompts.load_goal(text="find the vending machine")["id"] == "custom"
    with pytest.raises(prompts.GoalError):
        prompts.load_goal("nope")
    f.write_text("{")
    with pytest.raises(prompts.GoalError):
        prompts.load_goal(str(f))


def test_summarize_obs_is_compact_and_keeps_the_key_fields():
    obs = {"clock": "07:30", "day": 1, "place": "apt", "area": "Apartment", "jules": {"pos": [1.234567, 0, 2.0], "yaw": 0.12345, "gait": "jog"},
           "objective": {"title": "T", "step": "s", "target_id": "pc", "target_dist": 3.0, "lines": ["a", "b", "c", "d"], "mission": "m"},
           "nearby": [{"id": f"o{i}", "name": "n", "kind": "object", "distance": 1.23456, "bearing_deg": 10.0, "verbs": ["use"], "pos": [0, 0, 0]} for i in range(20)],
           "events": [["say", str(i)] for i in range(10)], "menu": None, "needs": None, "meters": {}, "money": 0, "done": False}
    s = prompts.summarize_obs(obs)
    assert len(s["nearby"]) == 8 and len(s["events"]) == 6 and s["pos"] == [1.23, 0, 2.0] and len(s["objective"]["lines"]) == 3
    assert "menu" not in s and "needs" not in s and "money" not in s and "pos" not in s["nearby"][0]
    assert len(json.dumps(s)) < len(json.dumps(obs))
    assert prompts.summarize_obs(None) == {}


def test_result_summary_truncates_huge_results():
    r = prompts.result_summary({"ok": True, "result": {"blob": "x" * 5000}})
    assert r["note"] == "result truncated"
    assert prompts.result_summary({"ok": False, "error": {"code": "too_far", "message": "m"}})["error"]["code"] == "too_far"
    assert prompts.result_summary(None) is None


def test_frame_source_reads_views_screenshot_and_validates(tmp_path):
    good = tmp_path / "a.png"
    good.write_bytes(tiny_png())
    notpng = tmp_path / "b.png"
    notpng.write_bytes(b"GIF89a....")
    big = tmp_path / "c.png"
    big.write_bytes(PNG_SIG + b"0" * 5000)
    fs = FrameSource(["first", "third"], max_bytes=4000)
    fr = fs.from_reply({"obs": {"views": {"first": str(good), "third": str(notpng), "_second_from": {"who": "x"}}}})
    assert [f.name for f in fr] == ["first"] and fs.captured == 1
    fr = fs.from_reply({"obs": {"screenshot_path": str(good)}})
    assert [f.name for f in fr] == ["screenshot"]
    assert fs.from_reply({"obs": {"screenshot_path": str(big)}}) == [] and "larger" in fs.last_reason
    assert fs.from_reply({"obs": {"screenshot_path": ""}}) == [] and fs.skipped == 2
    assert fs.from_reply({"obs": {"screenshot_path": str(tmp_path / "missing.png")}}) == []
    assert fs.request_fields() == {"screenshot": True, "views": ["first", "third"], "view_size": [640, 360]}


def test_frame_headless_reason_is_surfaced():
    fs = FrameSource(["first"])
    assert fs.from_reply({"obs": {"views": {"first": None, "_unavailable": "headless (--agent-fast): no renderer, views are off"}}}) == []
    assert "headless" in fs.last_reason


def test_capture_hook(tmp_path):
    src = tmp_path / "src.png"
    src.write_bytes(tiny_png())
    fs = FrameSource([], capture_cmd=f"cp {src} {{out}}")
    fr = fs.from_reply({"obs": {}})
    assert [f.name for f in fr] == ["capture"] and fr[0].png.startswith(PNG_SIG)
    assert FrameSource([], capture_cmd="false").from_reply({"obs": {}}) == []
    assert FrameSource([], capture_cmd="/nonexistent/binary {out}").from_reply({"obs": {}}) == []


def test_image_block_shape():
    from llmplay.frames import Frame
    blk = Frame("x", tiny_png()).block()
    assert blk["type"] == "image_url" and blk["image_url"]["url"].startswith("data:image/png;base64,")


def test_markdown_renders_even_with_minimal_report(tmp_path):
    from llmplay.cli import _failed_report
    from llmplay.loop import Config
    rep = _failed_report(prompts.load_goal("explore_room"), Config(), {"provider": "x", "model": "y"}, "could not connect")
    md = render_markdown(rep)
    assert "FAIL" in md and "bridge_disconnect" in md and "| step |" in md
