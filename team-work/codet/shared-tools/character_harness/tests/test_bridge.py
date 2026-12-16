import json

import pytest
from conftest import SAMPLE

from charharness import build_context, load_package
from charharness.bridge import BridgeClient, BridgeError, InProcessTransport, SimAgentBridge, TcpTransport, serve_tcp
from charharness.bridge_checks import check_bridge, independence_check


@pytest.fixture
def client(ctx):
    return BridgeClient(InProcessTransport(SimAgentBridge(ctx, seed=3, start="D1 06:00")))


def test_hello_and_schema(client):
    h = client.hello()["result"]
    assert h["protocol"] == "wbt-agent/1" and {"wait", "go_to", "talk", "observe", "places"} <= set(h["actions"])
    o = client.observe()["obs"]
    for k in ("schema_version", "step", "sim_s", "day", "clock", "place", "jules", "nearby", "events", "done"):
        assert k in o
    assert o["schema_version"] == 1 and o["day"] == 1 and o["clock"] == "06:00"


def test_places_lists_overlay_objects(client):
    r = client.places()["result"]
    assert "landing" in {p["id"] for p in r["places"]}
    assert "landing_lamp" in {o["id"] for o in r["objects"]}


def test_wait_advances_clock_and_steps(client):
    r = client.wait(90)
    assert r["obs"]["clock"] == "07:30" and r["step"] > 0
    assert client.reset(3)["obs"]["clock"] == "06:00"


def test_errors_are_structured(client):
    for line in ["not json", "[]", '{"action": 5}', '{"action": "teleport"}', '{"action":"wait"}', '{"action":"wait","minutes":-1}',
                 '{"action":"go_to","target":"atlantis"}', '{"action":"go_to","target":"landing","gait":"fly"}', '{"action":"talk","id":"nobody"}']:
        r = client.raw(line)
        assert r["ok"] is False and r["error"]["code"] and r["error"]["message"], line


def test_stub_actions_are_not_available(client):
    for a in ("attack", "skate_trick", "sleep"):
        r = client.raw(json.dumps({"action": a}))
        assert r["ok"] is False and r["error"]["code"] == "not_available"


def test_strict_client_raises(client):
    with pytest.raises(BridgeError):
        client.go_to("atlantis")


def test_go_to_moves_jules_and_costs_time(client):
    r = client.go_to("landing", "walk")
    assert r["result"]["arrived"] == "landing" and r["result"]["minutes"] >= 1
    assert client.observe()["obs"]["place"] == "landing"


def test_same_seed_same_stream(ctx):
    def stream(seed):
        c = BridgeClient(InProcessTransport(SimAgentBridge(ctx, seed=seed, start="D1 06:00")))
        return [c.wait(30)["obs"]["x_npcs"] for _ in range(20)]
    assert stream(3) == stream(3)


def test_npc_reaches_the_lamp_at_dusk(client):
    client.wait_until("D1 17:40")
    x = client.observe()["obs"]["x_npcs"][0]
    assert x["place"] == "landing"


def test_talk_requires_nearness(client):
    client.wait_until("D1 17:40")
    client.go_to("bus_stop")
    with pytest.raises(BridgeError) as e:
        client.talk("Wick* (lamp lighter)")
    assert e.value.reply["error"]["code"] in ("not_nearby", "too_far")
    client.go_to("landing")
    r = client.talk("Wick* (lamp lighter)")
    assert r["result"]["talked_to"] and r["result"]["line"]
    assert client.observe()["obs"]["x_npcs"][0]["place"] == "landing"      # talking does not move the NPC


def test_wait_until_past_time_errors(client):
    client.wait(120)
    with pytest.raises(ValueError):
        client.wait_until("D1 06:30")


def test_tcp_roundtrip(ctx):
    a = SimAgentBridge(ctx, seed=3, start="D1 06:00")
    srv, port = serve_tcp(a, 0)
    try:
        c = BridgeClient(TcpTransport("127.0.0.1", port, timeout=20))
        assert c.hello()["result"]["protocol"] == "wbt-agent/1"
        assert c.wait(60)["obs"]["clock"] == "07:00"
        assert c.raw("garbage")["ok"] is False
        c.close()
    finally:
        srv.shutdown()
        srv.server_close()


def test_server_refuses_non_loopback(ctx):
    with pytest.raises(ValueError):
        serve_tcp(SimAgentBridge(ctx, seed=1), 0, host="0.0.0.0")


def test_independence_from_jules(ctx):
    c = independence_check(ctx, ctx.pkg.spec, 3, "D1 06:00")
    assert c.ok, c.detail


def test_full_bridge_suite_passes(ctx):
    out = check_bridge(ctx, ctx.pkg.spec, 3, "D1 06:00")
    bad = [c.name + ": " + c.detail for c in out if not c.ok and not c.warn]
    assert out and not bad, bad
