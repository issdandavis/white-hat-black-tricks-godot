import json, socket, threading
import pytest
from campusos.defender import Defender
from campusos.server import CampusOSServer
from campusos.session import Session
from campusos.cli import run_batch, main

H = "lab04.harborstate.edu"


def ev(kind, src="attacker1", host=H):
    return {"kind": kind, "src": src, "host": host}


def test_defender_alerts_on_known_pattern_and_predicts_next():
    d = Defender()
    assert d.ingest(ev("ping")) == []
    a = d.ingest(ev("port_scan"))
    assert a and a[0]["type"] == "defender_alert" and a[0]["pattern"] == "recon_then_login"
    assert a[0]["predicted_next"] == "login_attempt" and a[0]["severity"] == "medium"
    a = d.ingest(ev("login_attempt"))
    assert a and a[0]["severity"] == "high" and a[0]["predicted_next"] is None


def test_defender_per_source_and_benign_traffic_quiet():
    d = Defender()
    for k in ("ping", "dns_lookup", "file_read", "ping"):
        assert d.ingest(ev(k, src="student")) == []
    # interleaving different sources doesn't merge their windows
    d.ingest(ev("ping", "a")); d.ingest(ev("port_scan", "b"))
    assert d.ingest(ev("ping", "c")) == []


def test_defender_learns_only_fictional_patterns_and_detects_them():
    d = Defender(seed=False)
    assert d.ingest(ev("file_read")) == []
    d.learn("sneaky", ["file_read", "file_write", "data_export"])
    d.ingest(ev("file_read", "x"))
    assert d.ingest(ev("file_write", "x"))[0]["pattern"] == "sneaky"
    for bad in (["ping"], ["ping", "rm -rf"], "ping,scan", [1, 2]):
        with pytest.raises(ValueError):
            d.learn("p", bad)
    with pytest.raises(ValueError):
        d.learn("../../etc", ["ping", "port_scan"])


def test_defender_rejects_real_network_telemetry():
    d = Defender()
    for host in ("google.com", "8.8.8.8", "127.0.0.1", "evil.harborstate.edu"):
        with pytest.raises(ValueError):
            d.ingest(ev("ping", host=host))
    for e in ({"kind": "ping"}, {"kind": "exploit", "src": "a", "host": H}, {"kind": "ping", "src": "a b", "host": H}, "x"):
        with pytest.raises(ValueError):
            d.ingest(e)


def test_defender_burst_and_alert_cooldown():
    d = Defender(seed=False)
    alerts = [a for _ in range(8) for a in d.ingest(ev("login_attempt", "bot"))]
    assert [a["pattern"] for a in alerts] == ["burst"]
    more = [a for _ in range(3) for a in d.ingest(ev("login_attempt", "bot"))]
    assert more == []


def test_defender_deterministic_and_round_trip():
    seq = [ev(k) for k in ("ping", "port_scan", "login_attempt", "file_write", "data_export")]
    d1, d2 = Defender(), Defender()
    assert [d1.ingest(e) for e in seq] == [d2.ingest(e) for e in seq]
    d3 = Defender(seed=False); d3.load(json.loads(json.dumps(d1.to_dict())))
    assert d3.to_dict() == d1.to_dict()


def test_shell_activity_feeds_defender_alert_event():
    s = Session()
    s.handle("exec_shell", {"line": "ping lms.harborstate.edu"})
    r = s.handle("exec_shell", {"line": "scan lms.harborstate.edu"})
    assert [e["type"] for e in r["events"]] == ["defender_alert"]


# ---------------------------- TCP server ----------------------------
class Client:
    def __init__(self, addr):
        self.sock = socket.create_connection(addr, timeout=5)
        self.f = self.sock.makefile("rwb")
        self.n = 0
    def call(self, cmd, **args):
        self.n += 1
        self.f.write((json.dumps({"id": self.n, "cmd": cmd, "args": args}) + "\n").encode()); self.f.flush()
        r = json.loads(self.f.readline())
        assert r["id"] == self.n
        return r
    def raw(self, data: bytes):
        self.f.write(data); self.f.flush()
        return json.loads(self.f.readline())
    def close(self): self.f.close(); self.sock.close()


@pytest.fixture
def server():
    srv = CampusOSServer(port=0)
    srv.start_background()
    yield srv
    srv.stop()


def test_server_binds_loopback_only():
    with pytest.raises(ValueError):
        CampusOSServer(port=0, host="0.0.0.0")
    srv = CampusOSServer(port=0)
    try:
        assert srv.address[0] == "127.0.0.1" and srv.address[1] > 0
    finally:
        srv.server_close()


def test_tcp_round_trip_all_commands(server):
    c = Client(server.address)
    r = c.call("hello"); assert r["ok"] and r["result"]["service"] == "campusos"
    r = c.call("exec_shell", line="lab start intro_python_01"); assert r["ok"]
    r = c.call("exec_shell", line="edit labs/intro_python_01/grade_calc.py",
               content="def average(s):\n    return 0\ndef letter_grade(a):\n    return 'F'\ndef count_passing(s, c):\n    return 0\n")
    assert r["result"]["ok"]
    r = c.call("run_lab", lab_id="intro_python_01")
    assert r["ok"] and r["result"]["passed"] is False
    assert any(e["type"] == "grade_written" for e in r["events"])
    r = c.call("record_action", faction="first_years", direction="down", visibility="public", magnitude=2)
    assert r["ok"] and r["result"]["standing"]["notoriety"] == 4 and r["events"][0]["type"] == "reputation_changed"
    r = c.call("npc_interact", npc="mara", t=1 * 1440 + 14 * 60, jules_location="student_union_counter", kind="order", tone="kind")
    assert r["ok"] and r["result"]["counted"] and any(e["type"] == "visit_counted" for e in r["events"])
    r = c.call("npc_position", npc="mara", t=14 * 60); assert r["result"]["location"] == "offsite"   # Monday
    r = c.call("defender_ingest", events=[ev("ping"), ev("port_scan")])
    assert r["result"]["alerts"] == 1 and r["events"][0]["type"] == "defender_alert"
    snap = c.call("snapshot_save")["result"]
    assert snap["schema"] == "campusos.session/1"
    c.call("exec_shell", line="edit scratch.txt", content="temp")
    assert c.call("snapshot_load", snapshot=snap)["ok"]
    assert not c.call("exec_shell", line="cat scratch.txt")["result"]["ok"]       # rolled back
    assert c.call("reputation")["result"]["standings"][1]["notoriety"] == 4          # persisted
    c.close()


def test_snapshot_survives_new_session_and_rejects_garbage(server):
    c = Client(server.address)
    c.call("exec_shell", line="edit keep.txt", content="saved")
    c.call("npc_interact", npc="mara", t=1 * 1440 + 14 * 60, jules_location="student_union_counter", kind="order")
    snap = c.call("snapshot_save")["result"]
    snap = json.loads(json.dumps(snap))
    srv2 = CampusOSServer(port=0); srv2.start_background()
    try:
        c2 = Client(srv2.address)
        assert c2.call("snapshot_load", snapshot=snap)["ok"]
        assert c2.call("exec_shell", line="cat keep.txt")["result"]["output"] == "saved"
        assert srv2.session.npcs["mara"].visits == 1
        for bad in ({}, {"schema": "campusos.session/1"}, "x", None,
                    {**snap, "vfs": {"schema": "campusos.vfs/1", "dirs": ["/"], "files": {"/../x": "y"}}},
                    {**snap, "npcs": {"bob": snap["npcs"]["mara"]}}):
            assert not c2.call("snapshot_load", snapshot=bad)["ok"]
        assert c2.call("exec_shell", line="cat keep.txt")["result"]["output"] == "saved"  # nothing half-applied
        c2.close()
    finally:
        srv2.stop()
    c.close()


def test_server_survives_bad_input(server):
    c = Client(server.address)
    assert not c.raw(b"not json\n")["ok"]
    assert not c.raw(b"[1,2]\n")["ok"]
    assert not c.raw(b"\xff\xfe\n")["ok"]
    assert not c.call("nope")["ok"]
    assert not c.call("exec_shell", line=5)["result"]["ok"]
    assert not c.call("npc_interact", npc="mara", t=-1, jules_location="x")["ok"]
    assert not c.call("npc_interact", npc="ghost", t=1, jules_location="x")["ok"]
    assert not c.call("record_action", faction="x", direction="up")["ok"]
    assert not c.call("defender_ingest", event={"kind": "ping", "src": "a", "host": "google.com"})["ok"]
    assert not c.call("exec_shell", line="ping 8.8.8.8")["result"]["ok"]
    assert c.call("hello")["ok"]
    c.close()


def test_concurrent_clients(server):
    results = []
    def work(i):
        c = Client(server.address)
        for _ in range(20):
            results.append(c.call("exec_shell", line="pwd")["ok"])
        c.close()
    ts = [threading.Thread(target=work, args=(i,)) for i in range(5)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert len(results) == 100 and all(results)


def test_cli_batch(tmp_path, capsys):
    f = tmp_path / "b.ndjson"
    f.write_text('# comment\n{"id":1,"cmd":"exec_shell","args":{"line":"pwd"}}\n{"id":2,"cmd":"bogus"}\n')
    rc = main(["batch", str(f)])
    out = capsys.readouterr().out.strip().splitlines()
    assert rc == 1 and json.loads(out[0])["result"]["output"] == "/home/jules" and not json.loads(out[1])["ok"]


def test_cli_shell(capsys):
    import io
    from campusos.cli import run_shell
    run_shell(Session(), inp=io.StringIO("pwd\nping google.com\nexit\n"))
    out = capsys.readouterr().out
    assert "/home/jules" in out and "not a HarborNet host" in out
