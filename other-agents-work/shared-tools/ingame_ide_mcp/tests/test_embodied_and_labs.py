"""Embodied agents + lab mode through the MCP tool layer, against the fake API (which mirrors IdePresence)."""
import pytest

from fake_api import FakeServer
from ide_client import IdeClient
from tools import ToolBox, list_tools


@pytest.fixture
def box(tmp_path):
    with FakeServer(tmp_path) as f:
        f.ide.embodied = True
        b = ToolBox(IdeClient(f.session, "pytest-agent"))
        yield b, f


def test_new_tools_listed():
    names = {t["name"] for t in list_tools()}
    for n in ["ide_spawn_character", "ide_claim_character", "ide_list_stations", "ide_sit", "ide_stand", "ide_leave_session",
              "ide_session_status", "ide_lab_list", "ide_lab_start", "ide_lab_status", "ide_lab_submit", "ide_lab_hint",
              "ide_lab_language", "ide_lab_close", "ide_terminal"]:
        assert n in names


def test_calls_need_a_session_and_a_seat(box):
    b, f = box
    r, err = b.call("ide_get_state", {})
    assert err and r["error"] == "no_session"
    r, err = b.call("ide_spawn_character", {"name": "Rook"})
    assert not err and b.session == r["session"]
    r, err = b.call("ide_get_state", {})
    assert err and r["error"] == "not_seated"
    r, err = b.call("ide_lab_start", {"lab": "last_bus"})
    assert err and r["error"] == "not_seated"
    r, err = b.call("ide_list_stations", {})
    assert not err and len(r["stations"]) == 2
    r, err = b.call("ide_sit", {"station": "desk"})
    assert not err and r["station"] == "desk"
    r, err = b.call("ide_get_state", {})
    assert not err
    assert all(p.get("session") == b.session for m, p, _ in f.ide.calls if m == "get_state" and "session" in p)


def test_two_agents_two_pcs_and_stand(box):
    b, f = box
    b2 = ToolBox(IdeClient(f.session, "second"))
    b.call("ide_spawn_character", {"name": "A"})
    b2.call("ide_spawn_character", {"name": "B"})
    assert b.session != b2.session
    assert not b.call("ide_sit", {"station": "desk"})[1]
    r, err = b2.call("ide_sit", {"station": "desk"})
    assert err and r["error"] == "station_occupied"
    r, err = b2.call("ide_sit", {})
    assert not err and r["station"] == "desk2"
    r, err = b.call("ide_stand", {})
    assert not err and not r["seated"]
    r, err = b.call("ide_write_file", {"path": "/x.harbor", "text": "1"})
    assert err and r["error"] == "not_seated"


def test_lab_tools_route_when_seated(box):
    b, f = box
    b.call("ide_spawn_character", {})
    b.call("ide_sit", {})
    r, err = b.call("ide_lab_list", {})
    assert not err and len(r["labs"]) == 3
    r, err = b.call("ide_lab_start", {"lab": "last_bus", "language": "harbor"})
    assert not err and f.ide.labs_started == ["last_bus"]
    for n, a in [("ide_lab_submit", {}), ("ide_lab_hint", {}), ("ide_lab_language", {"language": "python"}),
                 ("ide_terminal", {"command": "mail"}), ("ide_lab_status", {}), ("ide_lab_close", {})]:
        r, err = b.call(n, a)
        assert not err, (n, r)
    r, err = b.call("ide_lab_start", {})
    assert err and r["error"] == "bad_arguments"
    r, err = b.call("ide_wait_events", {"events": ["lab_passed"], "since": 0, "wait_ms": 10})
    assert not err
