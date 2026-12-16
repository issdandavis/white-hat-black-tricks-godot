"""3-client mock LAN (real processes) against the game's live whbt-lan/1 contract: lan_status/obs.lan shape,
movement via `low`, host-authoritative build ids/tags, per-peer undo, any-peer remove, late-join snapshot, name
de-dup, build_save by the host, mock-only server-bot extras, and CLI parsing like LanMultiplayer.parse_args."""
import json
import subprocess
import sys
import time

import pytest

from lan_multiplayer import mock_lan as M
from lan_multiplayer.client import BridgeClient
from conftest import TOOL

LAN_KEYS = {"protocol", "role", "state", "connected", "peer_id", "bot_name", "color", "host", "port", "peer_count",
            "peers", "avatars", "build", "last_error", "stats"}


def wait_for(fn, timeout=3.0):
    t = time.time() + timeout
    while time.time() < t:
        v = fn()
        if v:
            return v
        time.sleep(0.05)
    return fn()


@pytest.fixture
def lan3(sessions):
    s = sessions("m3")
    s.up(["codet", "peyton"], "mock")
    es = {e["bot"]: e for e in s.reg.entries("m3")}
    cs = {b: BridgeClient(e["agent_port"]).connect() for b, e in es.items()}
    yield s, cs
    for c in cs.values():
        c.close()


def lan(c, records=False):
    return c.ok("lan_status", records=records)["result"]


def recs(c):
    return [(r["id"], r["piece"], tuple(r["pos"]), r["rot_y"], r["by"]) for r in lan(c, True)["build"]["records"]]


def same_everywhere(cs, n):
    rs = [recs(c) for c in cs.values()]
    return all(r == rs[0] for r in rs) and len(rs[0]) == n


def test_lan_status_shape_and_roster(lan3):
    s, cs = lan3
    for b, c in cs.items():
        st = wait_for(lambda: (lambda x: x if x["peer_count"] == 3 else None)(lan(c)))
        assert set(st) == LAN_KEYS and st["protocol"] == "whbt-lan/1" and st["connected"]
        assert st["bot_name"] == b and st["avatars"] == 2 and st["host"] == "127.0.0.1"
        assert st["role"] == ("host" if b == "host" else "client")
        assert st["state"] == ("listening" if b == "host" else "connected")
        assert (st["peer_id"] == 1) == (b == "host")
        assert sorted(p["name"] for p in st["peers"]) == ["codet", "host", "peyton"]
        me = [p for p in st["peers"] if p["me"]]
        assert len(me) == 1 and me[0]["name"] == b
        assert [p["name"] for p in st["peers"] if p["host"]] == ["host"]
        assert set(st["peers"][0]) == {"id", "name", "color", "pos", "yaw", "anim", "me", "host"}
        assert st["build"] == {"pieces": 0, "ids": [], "authority": "host"}
        assert "lan" in c.ok("observe")["obs"]
    # colours are the deterministic FNV hash of the name, identical on every peer
    cols = [{p["name"]: p["color"] for p in lan(c)["peers"]} for c in cs.values()]
    assert all(x == cols[0] for x in cols) and cols[0]["codet"] == M.color_for("codet")


def test_movement_low_replicates(lan3):
    s, cs = lan3
    r = cs["codet"].ok("low", move=[0.0, -1.0], look=[0.9, 0.0], frames=90)
    pos, yaw = r["obs"]["jules"]["pos"], r["obs"]["jules"]["yaw"]
    assert pos != [0.0, 0.0, 0.0]
    for b in ("host", "peyton"):
        p = wait_for(lambda: next((p for p in lan(cs[b])["peers"] if p["name"] == "codet" and p["pos"] == pos), None))
        assert p and p["yaw"] == yaw
    assert cs["codet"].call("low", move=[1], frames=5)["error"]["code"] == "bad_request"
    cs["peyton"].ok("build_mode", on=True)
    assert wait_for(lambda: any(p["name"] == "peyton" and p["anim"] == "build" for p in lan(cs["codet"])["peers"]))


def test_build_replication_ids_tags_undo(lan3):
    s, cs = lan3
    a = cs["codet"].ok("build_place", piece="wall", pos=[6, 0, 4], rot=0)["result"]
    assert a["id"] == "p0001" and a["record"]["by"] == "agent:codet" and a["lan"] == {"authority": "host", "req": 1}
    b = cs["peyton"].ok("build_place", piece="floor", pos=[14, 0, 14], rot=90)["result"]
    h = cs["host"].ok("build_place", piece="structures/ramp", pos=[22, 0, 22])["result"]
    assert (b["id"], h["id"]) == ("p0002", "p0003") and "lan" not in h and h["lan_pieces"] == 3
    assert wait_for(lambda: same_everywhere(cs, 3))
    r = cs["peyton"].call("build_place", piece="wall", pos=[6, 0, 4], rot=0)
    assert r["error"]["code"] == "blocked"
    assert cs["peyton"].call("build_place", piece="castle", pos=[1, 0, 1])["error"]["code"] == "unknown_piece"
    assert cs["peyton"].call("build_remove", id="p0999")["error"]["code"] == "unknown_id"
    # any peer may remove; the remover's undo puts it back with the same id and by tag
    r = cs["peyton"].ok("build_remove", id="p0001")["result"]
    assert r["by"] == "agent:peyton"
    assert wait_for(lambda: same_everywhere(cs, 2))
    u = cs["peyton"].ok("build_undo")["result"]
    assert u["undid"] == "remove" and u["id"] == "p0001"
    assert wait_for(lambda: same_everywhere(cs, 3)) and recs(cs["host"])[-1][4] == "agent:codet"
    # per-peer undo: codet undoes only its own wall place (p0001), not peyton's ops
    u = cs["codet"].ok("build_undo")["result"]
    assert u["undid"] == "place" and u["id"] == "p0001"
    assert wait_for(lambda: same_everywhere(cs, 2))
    assert cs["codet"].call("build_undo")["error"]["code"] == "nothing_to_undo"
    st = cs["peyton"].ok("build_status")["result"]
    assert st["lan_pieces"] == 2


def test_late_join_snapshot_and_name_dedup(lan3, tmp_path):
    s, cs = lan3
    cs["codet"].ok("build_place", piece="wall", pos=[6, 0, 4])
    cs["codet"].ok("build_place", piece="floor", pos=[14, 0, 14])
    e = s.join("graphy-2", zone="r1_0")
    with BridgeClient(e["agent_port"]).connect() as g:
        assert wait_for(lambda: recs(g) == recs(cs["host"]) and len(recs(g)) == 2)
        assert lan(g)["peer_count"] == 4
    # a second "codet" (outside the launcher) is renamed by the host, like the game (codet_2)
    lp = s.info()["host_lan_port"]
    p = subprocess.Popen([sys.executable, "-m", "lan_multiplayer.mock_lan", "--", "--agent-bridge", "--agent-port=0",
                          f"--lan-join=127.0.0.1:{lp}", "--bot-name=codet", f"--session-dir={tmp_path}"],
                         cwd=str(TOOL), stdout=subprocess.PIPE, text=True, start_new_session=True)
    try:
        assert wait_for(lambda: any(x["name"] == "codet_2" for x in lan(cs["host"])["peers"]), 5)
    finally:
        p.terminate()
        p.wait(5)
    assert wait_for(lambda: all(x["name"] != "codet_2" for x in lan(cs["host"])["peers"]), 5)


def test_build_save_written_once_by_host(lan3, tmp_path):
    s, cs = lan3
    cs["codet"].ok("build_place", piece="wall", pos=[6, 0, 4])
    cs["peyton"].ok("build_place", piece="crate", pos=[20, 0, 6])
    path = str(tmp_path / "live.json")
    r = cs["peyton"].ok("build_save", path=path)["result"]
    d = json.load(open(path))
    assert r["saved_by"] == "host" and r["host"] == "host" and r["count"] == 2 and r["abs_path"] == path
    assert d["schema"] == "player_build/live/1" and [p["by"] for p in d["pieces"]] == ["agent:codet", "agent:peyton"]
    assert d["pieces"][1]["category"] == "props" and d["pieces"][1]["wb_builtin"] == "builtin:crate"


def test_client_sees_host_gone(lan3):
    s, cs = lan3
    cs["host"].call("quit")
    st = wait_for(lambda: (lambda x: x if not x["connected"] else None)(lan(cs["codet"])), 5)
    assert st and st["state"] == "disconnected" and st["peer_count"] == 1
    r = cs["codet"].call("build_place", piece="wall", pos=[1, 0, 1])
    assert r["error"]["code"] == "lan_timeout"


def test_peer_leave_drops_roster(lan3):
    s, cs = lan3
    cs["peyton"].call("quit")
    for b in ("host", "codet"):
        assert wait_for(lambda: lan(cs[b])["peer_count"] == 2 and lan(cs[b])["avatars"] == 1, 5)


def test_server_bot_virtual_peers_mock_only(sessions):
    s = sessions("sb")
    started = s.up(["codet"], "mock", server_bots=["melon-diablo", "new-bot-1"])
    assert [e["role"] for e in started] == ["host", "headless-peer", "server-bot", "server-bot"]
    host = started[0]
    with BridgeClient(host["agent_port"]).connect() as h, BridgeClient(started[1]["agent_port"]).connect() as c:
        r = h.ok("peer_cmd", bot_name="new-bot-1", req={"action": "low", "move": [0, -1], "frames": 60})
        assert r["obs"]["lan"]["bot_name"] == "new-bot-1" and r["obs"]["lan"]["role"] == "server-bot"
        r = h.ok("peer_cmd", bot_name="melon-diablo", req={"action": "build_place", "piece": "bench", "pos": [20, 0, 6]})
        assert r["result"]["record"]["by"] == "agent:melon-diablo"
        assert wait_for(lambda: [x[4] for x in recs(c)] == ["agent:melon-diablo"])
        assert wait_for(lambda: lan(c)["peer_count"] == 4)
        assert h.call("peer_spawn", bot_name="codet")["error"]["code"] == "name_taken"
        assert h.call("peer_cmd", bot_name="ghost", req={"action": "observe"})["error"]["code"] == "no_such_peer"
        assert h.call("peer_cmd", bot_name="new-bot-1", req={"action": "quit"})["error"]["code"] == "bad_request"
        assert c.call("peer_spawn", bot_name="x")["error"]["code"] == "not_host"
        h.ok("peer_despawn", bot_name="new-bot-1")
        assert wait_for(lambda: lan(c)["peer_count"] == 3)


def test_parse_args_like_the_game():
    assert M.parse(["--lan-host"])["port"] == 7777
    assert M.parse(["--lan-host=7800"])["port"] == 7800
    assert M.parse(["--lan-host", "--lan-port=7801"])["port"] == 7801
    c = M.parse(["--lan-join", "127.0.0.1:7802", "--bot-name", "Gamer Grok!", "--bot-color=#5ce1e6", "--port", "9000"])
    assert (c["role"], c["port"], c["name"], c["color"], c["agent_port"]) == ("client", 7802, "gamer_grok_", "#5ce1e6", 9000)
    assert M.parse(["--lan-join=127.0.0.1:1", "--port=9000", "--agent-port=9001"])["agent_port"] == 9001
    assert M.parse(["--lan-host", "--bot-color=nope"])["color"] is None
    assert M.slug("Codet") == "codet" and M.color_for("gamer_grok") == M.color_for("gamer_grok")


def run_mock(args, timeout=20):
    return subprocess.run([sys.executable, "-m", "lan_multiplayer.mock_lan", "--"] + args, cwd=str(TOOL),
                          capture_output=True, text=True, timeout=timeout)


def test_mock_process_exit_codes(tmp_path):
    for args in (["--bot-name=a"], ["--lan-host", "--lan-join=127.0.0.1:1"], ["--lan-join=10.1.1.1:7777"]):
        p = run_mock(args)
        assert p.returncode == 2 and "LAN_FAILED reason=bad_args" in p.stdout, args
    p = run_mock(["--agent-port=0", "--lan-join=127.0.0.1:1", "--lan-connect-timeout=1", f"--session-dir={tmp_path}"])
    assert p.returncode == 3 and "LAN_CONNECT_FAILED" in p.stdout


def test_bridge_protocol_errors(lan3):
    s, cs = lan3
    c = cs["codet"]
    assert c.call("fly")["error"]["code"] == "unknown_action"
    assert c.call("build_place")["error"]["code"] == "bad_request"
    assert c.call("build_place", piece="wall")["error"]["code"] == "bad_request"
    assert c.call("build_remove", aim=True)["error"]["code"] == "bad_request"
    r = c.call("hello")
    assert r["ok"] and r["result"]["protocol"] == "wbt-agent/1" and r["id"] is not None
    c.sock.sendall(b"not json\n")
    while b"\n" not in c.buf:
        c.buf += c.sock.recv(65536)
    line, c.buf = c.buf.split(b"\n", 1)
    assert json.loads(line)["error"]["code"] == "bad_request"
