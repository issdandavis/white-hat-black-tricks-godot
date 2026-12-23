"""Embodied body tools (body_observe / body_act / body_reset / body_set_policy) through the MCP tool layer, against
the fake API extended with a fake body registry that mirrors EmbodiedBodyApi's rules."""
import pytest

from fake_api import FakeServer
from ide_client import IdeClient
from tools import ToolBox, list_tools

DOF = 18


def _install_fake_bodies(ide):
    bodies = {}
    orig = ide.dispatch

    def dispatch(method, p, client):
        if not method.startswith("body_"):
            return orig(method, p, client)
        ide.calls.append((method, p, client))
        sid = p.get("session", "")
        if sid not in ide.sessions:
            return {"ok": False, "error": "no_session", "detail": "spawn first"}
        cid = ide.sessions[sid]
        b = bodies.setdefault(cid, {"pose": "stand", "action": [0.0] * DOF, "mode": "target", "policy": "", "enabled": False})
        if method == "body_list_policies":
            return {"ok": True, "policies": ["crawl", "roll"]}
        if method in ("body_act", "body_reset", "body_set_policy") and ide.characters[cid]["station"]:
            return {"ok": False, "error": "seated", "detail": "stand first"}
        if method == "body_observe":
            return {"ok": True, "character": cid, "pose": b["pose"], "observation": [0.0] * 58, "dof_names": ["d%d" % i for i in range(DOF)],
                    "contacts": {"hand_l": False}, "policy_enabled": b["enabled"]}
        if method == "body_act":
            a = p.get("action")
            if len(a) != DOF:
                return {"ok": False, "error": "bad_action", "detail": "need %d" % DOF}
            b["action"] = [max(-1.0, min(1.0, float(x))) for x in a]
            b["mode"] = p.get("mode", "target")
            b["enabled"] = False
            return {"ok": True, "applied": b["action"], "mode": b["mode"]}
        if method == "body_reset":
            b["pose"] = p.get("pose", "stand")
            return {"ok": True, "pose": b["pose"]}
        if method == "body_set_policy":
            if p["enabled"] and p.get("policy") not in ("crawl", "roll"):
                return {"ok": False, "error": "unknown_policy", "detail": "crawl, roll"}
            b["enabled"], b["policy"] = p["enabled"], p.get("policy", b["policy"])
            return {"ok": True, "enabled": b["enabled"], "policy": b["policy"]}
        return {"ok": False, "error": "unknown_method"}

    ide.dispatch = dispatch
    return bodies


@pytest.fixture
def box(tmp_path):
    with FakeServer(tmp_path) as f:
        f.ide.embodied = True
        bodies = _install_fake_bodies(f.ide)
        yield ToolBox(IdeClient(f.session, "pytest-agent")), f, bodies


def test_body_tools_listed_with_schemas():
    t = {x["name"]: x for x in list_tools()}
    for n in ["body_observe", "body_act", "body_reset", "body_set_policy", "body_list_policies"]:
        assert n in t and t[n]["description"]
    assert t["body_act"]["inputSchema"]["required"] == ["action"]
    assert t["body_reset"]["inputSchema"]["properties"]["pose"]["enum"] == ["stand", "supine", "prone", "quadruped"]


def test_body_needs_a_session(box):
    b, f, _ = box
    r, err = b.call("body_observe", {})
    assert err and r["error"] == "no_session"


def test_agent_controls_only_its_own_body(box):
    b, f, bodies = box
    r, err = b.call("ide_spawn_character", {"name": "Rook"})
    assert not err
    r, err = b.call("body_reset", {"pose": "quadruped"})
    assert not err and r["pose"] == "quadruped"
    r, err = b.call("body_act", {"action": [2.0] + [0.0] * (DOF - 1), "mode": "target"})
    assert not err and r["applied"][0] == 1.0
    # a second agent gets its own body; the first body is untouched
    b2 = ToolBox(IdeClient(f.session, "agent-2"))
    b2.call("ide_spawn_character", {"name": "Mara"})
    b2.call("body_act", {"action": [-1.0] * DOF})
    assert len(bodies) == 2
    a1 = bodies[f.ide.sessions[b.session]]["action"]
    a2 = bodies[f.ide.sessions[b2.session]]["action"]
    assert a1[0] == 1.0 and a2[0] == -1.0
    # session is injected by the toolbox (the agent never passes another session)
    sent = [p for m, p, c in f.ide.calls if m == "body_act"]
    assert sent[0]["session"] == b.session and sent[1]["session"] == b2.session


def test_schema_validation_happens_before_the_game(box):
    b, f, _ = box
    b.call("ide_spawn_character", {"name": "Rook"})
    r, err = b.call("body_act", {"action": ["left", 1]})
    assert err and r["error"] == "bad_arguments"
    r, err = b.call("body_act", {})
    assert err and r["error"] == "bad_arguments"
    r, err = b.call("body_set_policy", {"enabled": "yes"})
    assert err and r["error"] == "bad_arguments"
    r, err = b.call("body_act", {"action": [0.1, 0.2]})
    assert err and r["error"] == "bad_action"


def test_policy_toggle_and_seated_refusal(box):
    b, f, bodies = box
    b.call("ide_spawn_character", {"name": "Rook"})
    r, err = b.call("body_list_policies", {})
    assert not err and "crawl" in r["policies"]
    r, err = b.call("body_set_policy", {"enabled": True, "policy": "crawl"})
    assert not err and r["enabled"]
    r, err = b.call("body_observe", {})
    assert not err and r["policy_enabled"] is True
    r, err = b.call("body_set_policy", {"enabled": True, "policy": "moonwalk"})
    assert err and r["error"] == "unknown_policy"
    b.call("ide_sit", {"station": "desk"})
    r, err = b.call("body_act", {"action": [0.0] * DOF})
    assert err and r["error"] == "seated"
    r, err = b.call("body_observe", {})
    assert not err                       # sensing is allowed while seated
    b.call("ide_stand", {})
    r, err = b.call("body_act", {"action": [0.0] * DOF})
    assert not err
