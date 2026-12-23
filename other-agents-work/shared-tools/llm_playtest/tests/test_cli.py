import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import TOOL
from helpers import FakeOpenAI
from llmplay.cli import main
from llmplay.mock import MockClient, _text_of
from llmplay.providers import KEY_ENVS

SECRET = "xai-THIS-MUST-NEVER-APPEAR-9f8e7d"


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for k in KEY_ENVS + ["LOCAL_LLM_API_KEY"]:
        monkeypatch.delenv(k, raising=False)


def run_cli(*args, capsys=None):
    rc = main(list(args))
    return rc, capsys.readouterr() if capsys else None


def test_mock_pass_exit_0_and_reports_written(tmp_path, capsys):
    rc, out = run_cli("run", "--provider", "mock", "--fake-bridge", "--goal", "try_pc_and_npc", "--out-dir", str(tmp_path), "-q", capsys=capsys)
    assert rc == 0
    assert out.out.startswith("PLAYTEST PASS steps=")
    rep = json.loads((tmp_path / "report.json").read_text())
    assert rep["schema"] == "llm-playtest-report/1" and rep["verdict"] == "pass" and rep["exit_code"] == 0
    md = (tmp_path / "report.md").read_text()
    assert "# Playtest report" in md and "## Transcript" in md and "**Verdict: PASS**" in md
    for k in ("coverage", "bridge", "llm", "steps", "anomalies", "bugs", "failures", "goal", "run"):
        assert k in rep
    assert rep["llm"]["tokens"]["total"] > 0 and rep["bridge"]["latency_s"]["n"] > 0


@pytest.mark.parametrize("scenario,reason", [("stuck", "stuck"), ("loop", "action_loop"), ("bug", "goal_met"), ("malformed-hard", "llm_unusable")])
def test_failures_exit_1(tmp_path, capsys, scenario, reason):
    goal = "first_day" if scenario == "bug" else "explore_room"
    rc, out = run_cli("run", "--provider", "mock", "--fake-bridge", "--goal", goal, "--mock-scenario", scenario, "--out-dir", str(tmp_path), "-q", capsys=capsys)
    assert rc == 1 and out.out.startswith("PLAYTEST FAIL") and f"stop={reason}" in out.out
    assert json.loads((tmp_path / "report.json").read_text())["exit_code"] == 1


def test_connect_refused_exit_1_with_report(tmp_path, capsys):
    import socket
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    rc, out = run_cli("run", "--provider", "mock", "--connect", str(port), "--connect-timeout", "0.5", "--out-dir", str(tmp_path), "-q", capsys=capsys)
    assert rc == 1 and "bridge_disconnect" in out.out
    assert json.loads((tmp_path / "report.json").read_text())["failures"][0]["severity"] == "critical"


def test_missing_api_key_exit_2_names_env_var_only(tmp_path, capsys):
    rc, out = run_cli("run", "--provider", "grok", "--fake-bridge", "--out-dir", str(tmp_path), capsys=capsys)
    assert rc == 2 and "XAI_API_KEY" in out.err and not (tmp_path / "report.json").exists()


@pytest.mark.parametrize("args", [
    ["run", "--provider", "mock", "--fake-bridge", "--goal", "no_such_goal"],
    ["run", "--provider", "mock", "--fake-bridge", "--steps", "0"],
    ["run", "--provider", "mock", "--fake-bridge", "--fail-on", "apocalyptic"],
    ["run", "--provider", "mock", "--fake-bridge", "--actions", "go_to,teleport"],
    ["run", "--provider", "local", "--fake-bridge"],                               # local needs --model
    ["run", "--provider", "mock", "--fake-bridge", "--mock-plan", "/nonexistent.json"],
    ["run", "--provider", "mock", "--connect", "notaport"],
    ["run", "--provider", "nonsense"],
    ["bogus"],
    [],
])
def test_bad_input_exit_2(args, capsys, tmp_path):
    assert main(args + (["--out-dir", str(tmp_path)] if args[:1] == ["run"] else [])) == 2


def test_free_text_goal_and_actions_override(tmp_path, capsys):
    rc, out = run_cli("run", "--provider", "mock", "--fake-bridge", "--goal", "walk to the quad and say hi to anyone", "--steps", "4", "--actions", "go_to,talk,observe",
                      "--out-dir", str(tmp_path), "-q", capsys=capsys)
    rep = json.loads((tmp_path / "report.json").read_text())
    assert rep["goal"]["id"] == "custom" and rep["run"]["allowed_actions"] == ["go_to", "talk", "observe"] and rep["run"]["max_steps"] == 4


def test_mock_plan_file(tmp_path, capsys):
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps([{"action": "go_to", "args": {"target": "lab"}}, {"action": "observe", "done": True, "goal_met": True}]))
    rc, out = run_cli("run", "--provider", "mock", "--fake-bridge", "--mock-plan", str(plan), "--out-dir", str(tmp_path / "o"), "-q", capsys=capsys)
    rep = json.loads((tmp_path / "o" / "report.json").read_text())
    assert rc == 0 and [s["action"] for s in rep["steps"]] == ["go_to", "observe"]


def test_providers_command_prints_presence_not_values(monkeypatch, capsys):
    monkeypatch.setenv("XAI_API_KEY", SECRET)
    rc, out = run_cli("providers", capsys=capsys)
    assert rc == 0 and SECRET not in out.out and "set" in out.out and "grok" in out.out
    rc, out = run_cli("providers", "--json", capsys=capsys)
    rows = {r["name"]: r for r in json.loads(out.out)}
    assert rows["grok"]["key"] == "set" and rows["hf"]["key"] == "unset" and SECRET not in out.out
    assert set(rows) == {"grok", "hf", "openrouter", "together", "fireworks", "groq", "local", "mock"}


def test_goals_and_validate_goal_and_report_commands(tmp_path, capsys):
    rc, out = run_cli("goals", capsys=capsys)
    assert rc == 0 and "explore_room" in out.out and "boundary_breaker" in out.out and "try_pc_and_npc" in out.out
    g = tmp_path / "g.json"
    g.write_text(json.dumps({"id": "x", "goal": "do a thing", "max_steps": 5}))
    assert run_cli("validate-goal", str(g), capsys=capsys)[0] == 0
    g.write_text(json.dumps({"id": "x"}))
    assert main(["validate-goal", str(g)]) == 2
    main(["run", "--provider", "mock", "--fake-bridge", "--out-dir", str(tmp_path / "o"), "-q"])
    capsys.readouterr()
    rc, out = run_cli("report", str(tmp_path / "o" / "report.json"), capsys=capsys)
    assert rc == 0 and out.out.startswith("# Playtest report")


def test_full_stack_against_http_server_with_key_and_no_secret_leak(tmp_path, monkeypatch, capsys):
    """CLI -> real urllib HTTP -> fake OpenAI server (answers like the mock) -> real TCP bridge -> reports. The key must appear nowhere."""
    brain = MockClient("explore")

    def responder(body):
        return brain.chat(body["messages"]).text

    srv = FakeOpenAI(responder)
    monkeypatch.setenv("XAI_API_KEY", SECRET)
    try:
        rc, out = run_cli("run", "--provider", "grok", "--base-url", srv.base_url, "--model", "grok-test", "--fake-bridge", "--goal", "first_day",
                          "--out-dir", str(tmp_path), capsys=capsys)
    finally:
        srv.stop()
    assert rc == 0, out.out + out.err
    assert srv.requests and srv.requests[0]["headers"]["authorization"] == "Bearer " + SECRET
    assert srv.requests[0]["body"]["model"] == "grok-test" and srv.requests[0]["body"]["response_format"] == {"type": "json_object"}
    blob = out.out + out.err + "".join(p.read_text() for p in tmp_path.rglob("*") if p.is_file())
    assert SECRET not in blob
    rep = json.loads((tmp_path / "report.json").read_text())
    assert rep["meta"]["provider"] == "grok" and rep["meta"]["key_source"] == "XAI_API_KEY" and rep["llm"]["tokens"]["total"] == 120 * rep["llm"]["calls"]
    assert rep["llm"]["latency_s"]["n"] == rep["llm"]["calls"]


def test_wrong_key_401_exits_2_and_does_not_leak(tmp_path, monkeypatch, capsys):
    srv = FakeOpenAI(lambda b: "{}", statuses=[(401, {})])
    monkeypatch.setenv("XAI_API_KEY", SECRET)
    try:
        rc, out = run_cli("run", "--provider", "grok", "--base-url", srv.base_url, "--model", "m", "--fake-bridge", "--out-dir", str(tmp_path), capsys=capsys)
    finally:
        srv.stop()
    assert rc == 2
    assert SECRET not in out.out + out.err + (tmp_path / "report.json").read_text()


def test_vision_through_cli_sends_images_to_http_server(tmp_path, monkeypatch, capsys):
    brain = MockClient("explore")
    srv = FakeOpenAI(lambda body: brain.chat(body["messages"]).text)
    monkeypatch.setenv("OPENROUTER_API_KEY", "or-key-12345678")
    try:
        rc, out = run_cli("run", "--provider", "openrouter", "--base-url", srv.base_url, "--vision", "--steps", "3", "--fake-bridge", "-q", "--out-dir", str(tmp_path), capsys=capsys)
    finally:
        srv.stop()
    last = srv.requests[0]["body"]["messages"][-1]["content"]
    assert isinstance(last, list) and last[1]["type"] == "image_url"
    assert srv.requests[0]["body"]["model"] == "qwen/qwen2.5-vl-72b-instruct"          # preset's vision model
    assert json.loads((tmp_path / "report.json").read_text())["run"]["vision"] is True


def test_script_entry_points(tmp_path):
    env = dict(os.environ)
    for k in KEY_ENVS:
        env.pop(k, None)
    r = subprocess.run([sys.executable, str(TOOL / "llm_playtest.py"), "run", "--provider", "mock", "--fake-bridge", "-q", "--out-dir", str(tmp_path)],
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0 and "PLAYTEST PASS" in r.stdout
    r = subprocess.run([str(TOOL / "playtest"), "providers", "--json"], capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0 and json.loads(r.stdout)
    r = subprocess.run([str(TOOL / "playtest"), "run", "--provider", "grok", "--fake-bridge"], capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 2
