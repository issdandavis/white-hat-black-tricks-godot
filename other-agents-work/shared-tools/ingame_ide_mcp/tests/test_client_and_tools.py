import json
import os

import pytest

from fake_api import FakeServer
from ide_client import IdeApiError, IdeClient, find_session, load_session
from tools import TOOLS, ToolBox, list_tools


@pytest.fixture
def fake(tmp_path):
    with FakeServer(tmp_path) as f:
        yield f


def test_find_session_prefers_explicit_then_env(tmp_path, monkeypatch):
    monkeypatch.setenv("INGAME_IDE_SESSION", "/env/path.json")
    assert find_session("/explicit.json") == "/explicit.json"
    assert find_session() == "/env/path.json"


def test_load_session_refuses_lan_by_default(tmp_path, monkeypatch):
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"url": "http://192.168.1.9:47615/rpc", "token": "x" * 48}))
    monkeypatch.delenv("INGAME_IDE_ALLOW_LAN", raising=False)
    with pytest.raises(IdeApiError) as e:
        load_session(str(p))
    assert e.value.code == "lan_refused"
    monkeypatch.setenv("INGAME_IDE_ALLOW_LAN", "1")
    assert load_session(str(p))["url"].startswith("http://192.168.1.9")


def test_load_session_needs_token(tmp_path):
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"port": 1}))
    with pytest.raises(IdeApiError):
        load_session(str(p))


def test_repr_never_shows_token(fake):
    c = IdeClient(fake.session)
    c.call("get_state")
    assert fake.token not in repr(c) and fake.token not in str(c.__dict__.get("session_path"))


def test_client_name_header(fake):
    IdeClient(fake.session, "gamer-grok").call("get_state")
    assert fake.ide.calls[-1][2] == "gamer-grok"


def test_bad_token_rejected_then_reload_recovers(fake):
    c = IdeClient(fake.session)
    c.call("get_state")
    fake.rotate_token()                       # game restarted: new token in the session file
    assert c.call("get_state")["ok"] is True
    assert fake.httpd.rejected == 1


def test_wrong_token_is_unauthorized(fake, tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"url": "http://127.0.0.1:%d/rpc" % fake.port, "token": "0" * 48}))
    with pytest.raises(IdeApiError) as e:
        IdeClient(str(bad)).call("get_state")
    assert e.value.code == "unauthorized"


def test_rate_limited_maps_to_code(fake):
    fake.httpd.limit = 1
    c = IdeClient(fake.session)
    c.call("get_state")
    with pytest.raises(IdeApiError) as e:
        c.call("get_state")
    assert e.value.code == "rate_limited"


def test_unreachable(tmp_path):
    p = tmp_path / "s.json"
    p.write_text(json.dumps({"url": "http://127.0.0.1:9/rpc", "token": "a" * 48}))
    with pytest.raises(IdeApiError) as e:
        IdeClient(str(p), timeout=2).call("get_state")
    assert e.value.code == "unreachable"


def test_missing_session(tmp_path):
    with pytest.raises(IdeApiError) as e:
        IdeClient(str(tmp_path / "nope.json")).call("get_state")
    assert e.value.code == "unreachable"


def test_tool_list_shape():
    tl = list_tools()
    assert len(tl) == len(TOOLS) == 38
    for t in tl:
        assert t["name"].startswith(("ide_", "body_")) and t["description"]
        assert t["inputSchema"]["type"] == "object"
    names = {t["name"] for t in tl}
    for need in ["ide_list_files", "ide_read_file", "ide_write_file", "ide_open_file", "ide_get_buffer", "ide_set_buffer",
                 "ide_insert_text", "ide_run", "ide_stop", "ide_get_output", "ide_get_cursor", "ide_set_cursor",
                 "ide_get_state", "ide_wait_events"]:
        assert need in names


def test_tools_round_trip(fake):
    box = ToolBox(IdeClient(fake.session, "codet"))
    r, err = box.call("ide_write_file", {"path": "/home/jules/a.harbor", "text": "print(1)\n"})
    assert not err and r["ok"]
    r, err = box.call("ide_open_file", {"path": "/home/jules/a.harbor"})
    assert not err
    r, err = box.call("ide_insert_text", {"text": "print(2)\n"})
    assert not err
    r, err = box.call("ide_get_buffer", {})
    assert r["text"] == "print(1)\nprint(2)\n"
    r, err = box.call("ide_read_file", {"path": "/home/jules/a.harbor"})
    assert r["text"] == "print(1)\n"
    r, err = box.call("ide_list_files", {})
    assert any(f["path"] == "/home/jules/a.harbor" for f in r["files"])


def test_tool_errors_are_results_not_exceptions(fake):
    box = ToolBox(IdeClient(fake.session))
    r, err = box.call("ide_read_file", {"path": "../../etc/passwd"})
    assert err and r["error"] == "bad_path"
    r, err = box.call("ide_get_buffer", {})
    assert err and r["error"] == "no_buffer"
    r, err = box.call("ide_nope", {})
    assert err and r["error"] == "unknown_tool"


def test_argument_validation(fake):
    box = ToolBox(IdeClient(fake.session))
    assert box.call("ide_read_file", {})[0]["error"] == "bad_arguments"
    assert box.call("ide_set_cursor", {"line": "1", "col": 0})[0]["error"] == "bad_arguments"
    assert box.call("ide_get_state", {"extra": 1})[0]["error"] == "bad_arguments"
    assert box.call("ide_set_cursor", {"line": True, "col": 0})[0]["error"] == "bad_arguments"
    assert not fake.ide.calls, "invalid calls must not reach the game"


def test_run_and_wait(fake):
    box = ToolBox(IdeClient(fake.session))
    box.call("ide_open_file", {"path": "/home/jules/hello.harbor"})
    r, err = box.call("ide_run_and_wait", {"timeout_s": 5})
    assert not err
    assert r["run"]["state"] == "done"
    assert r["output"][-1] == "-- finished"


def test_wait_events(fake):
    box = ToolBox(IdeClient(fake.session))
    box.call("ide_open_file", {"path": "/home/jules/hello.harbor"})
    r, err = box.call("ide_wait_events", {"events": ["buffer_changed"], "since": 0, "wait_ms": 50})
    assert not err and r["events"] == []
    box.call("ide_insert_text", {"text": "x"})
    r, err = box.call("ide_wait_events", {"events": ["buffer_changed"], "since": 0, "wait_ms": 1000})
    assert [e["name"] for e in r["events"]] == ["buffer_changed"]
