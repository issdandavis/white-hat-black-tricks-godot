import json
import socket
import threading
import time

import pytest

from llmplay.bridge import BridgeBusy, BridgeClient, BridgeDisconnected, BridgeError, BridgeProtocolError, BridgeTimeout
from llmplay.fakebridge import FakeTown


def client(srv, **kw):
    return BridgeClient("127.0.0.1", srv.port, connect_timeout=2, call_timeout=kw.pop("call_timeout", 3), **kw).connect()


def test_hello_reset_places_observe_over_real_tcp(town_server):
    srv = town_server()
    with client(srv) as b:
        h = b.hello()
        assert h["result"]["protocol"] == "wbt-agent/1" and "go_to" in h["result"]["high"]
        r = b.call("reset", seed=7, start="day1")
        assert r["ok"] and r["result"]["seed"] == 7 and r["obs"]["schema_version"] == 1
        p = b.call("places")
        assert [x["id"] for x in p["result"]["places"]] == ["apt", "cafe_row", "quad", "lab"]
        o = b.call("observe")
        assert o["obs"]["jules"]["pos"] == [0.0, 0.0, 0.0] and b.calls == 4


def test_requests_are_one_json_object_per_line(town_server):
    srv = town_server()
    with client(srv) as b:
        b.call("go_to", target="cafe_row", gait="walk")
    req = srv.town.requests[-1]
    assert req == {"action": "go_to", "target": "cafe_row", "gait": "walk"}


def test_interact_id_is_the_object_id_and_echoed(town_server):
    srv = town_server()
    with client(srv) as b:
        b.call("go_to", target="pc_1")
        r = b.call("interact", id="pc_1")
        assert r["ok"] and r["id"] == "pc_1" and r["obs"]["menu"]["title"] == "Desk PC"


def test_error_replies_are_returned_not_raised(town_server):
    srv = town_server()
    with client(srv) as b:
        r = b.call("interact", id="pc_1")
        assert r["ok"] is False and r["error"]["code"] == "too_far"
        assert b.call("nonsense")["error"]["code"] == "unknown_action"
        assert b.send_raw("not json at all")["error"]["code"] == "bad_request"


def test_second_client_gets_busy(town_server):
    srv = town_server()
    with client(srv) as first:
        first.hello()
        second = BridgeClient("127.0.0.1", srv.port, connect_timeout=2, call_timeout=2).connect()
        try:
            with pytest.raises(BridgeBusy):
                second.call("hello")
        finally:
            second.close()


def test_partial_lines_and_chunked_replies_are_reassembled():
    """A reply split across many TCP segments, and two replies in one segment, both parse."""
    srv = socket.socket()
    srv.bind(("127.0.0.1", 0))
    srv.listen(1)
    port = srv.getsockname()[1]
    body = json.dumps({"ok": True, "result": {"x": "y" * 5000}, "obs": {}}).encode() + b"\n"
    two = json.dumps({"ok": True, "result": {"n": 1}}).encode() + b"\n" + json.dumps({"ok": True, "result": {"n": 2}}).encode() + b"\n"

    def serve():
        c, _ = srv.accept()
        c.recv(4096)
        for i in range(0, len(body), 700):
            c.sendall(body[i:i + 700])
            time.sleep(0.002)
        c.recv(4096)
        c.sendall(two)
        c.recv(4096)
        c.close()

    threading.Thread(target=serve, daemon=True).start()
    with BridgeClient("127.0.0.1", port, connect_timeout=2, call_timeout=3) as b:
        assert len(b.call("a")["result"]["x"]) == 5000
        assert b.call("b")["result"]["n"] == 1
        assert b.call("c")["result"]["n"] == 2          # came from the buffer, same TCP segment as the previous reply
    srv.close()


def test_garbage_reply_is_a_protocol_error(town_server):
    srv = town_server(garbage_at=2)
    with client(srv) as b:
        b.call("hello")
        with pytest.raises(BridgeProtocolError):
            b.call("observe")


def test_reply_without_ok_is_a_protocol_error():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); s.listen(1)
    threading.Thread(target=lambda: (lambda c: (c.recv(100), c.sendall(b'{"hello": 1}\n'), c.close()))(s.accept()[0]), daemon=True).start()
    with BridgeClient("127.0.0.1", s.getsockname()[1], connect_timeout=2) as b:
        with pytest.raises(BridgeProtocolError):
            b.call("hello")
    s.close()


def test_disconnect_mid_run(town_server):
    srv = town_server(drop_after=1)
    with client(srv) as b:
        b.call("hello")
        with pytest.raises(BridgeDisconnected):
            b.call("observe")


def test_timeout_when_bridge_never_replies(town_server):
    srv = town_server(hang_at=2, hang_s=2.0)
    with client(srv, call_timeout=0.4) as b:
        b.call("hello")
        t0 = time.time()
        with pytest.raises(BridgeTimeout):
            b.call("observe")
        assert time.time() - t0 < 1.5


def test_connect_refused_reports_clearly():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    with pytest.raises(BridgeDisconnected) as e:
        BridgeClient("127.0.0.1", port, connect_timeout=0.6).connect()
    assert str(port) in str(e.value)


def test_only_loopback_allowed():
    with pytest.raises(BridgeError):
        BridgeClient("10.0.0.5", 8765)
    with pytest.raises(BridgeError):
        BridgeClient("example.com", 8765)


def test_hello_protocol_mismatch(town_server, monkeypatch):
    srv = town_server()
    import llmplay.fakebridge as fb
    orig = fb.FakeTown.handle

    def bad(self, req):
        r = orig(self, req)
        if req.get("action") == "hello":
            r["result"]["protocol"] = "wbt-agent/9"
        return r
    monkeypatch.setattr(fb.FakeTown, "handle", bad)
    with client(srv) as b:
        with pytest.raises(BridgeProtocolError):
            b.hello()


def test_quit_closes_the_connection(town_server):
    srv = town_server()
    with client(srv) as b:
        assert b.call("quit")["result"] == {"bye": True}
        with pytest.raises(BridgeDisconnected):
            b.call("observe")


def test_game_level_busy_error_is_an_ordinary_reply_not_a_connection_refusal(town_server):
    """The real bridge answers go_to with code "busy" while a menu is open; only 'one client at a time' means a second client."""
    srv = town_server()
    with client(srv) as b:
        b.call("go_to", target="pc_1")
        b.call("interact", id="pc_1")                      # opens a menu
        r = b.call("go_to", target="quad")
        assert r["ok"] is False and r["error"]["code"] == "busy" and "menu" in r["error"]["message"]
