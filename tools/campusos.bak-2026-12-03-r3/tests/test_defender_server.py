import json, socket, threading, time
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
    def __init__(self, addr, token=None):
        self.token = token
        self.sock = socket.create_connection(addr, timeout=5)
        self.f = self.sock.makefile("rwb")
        self.n = 0
    def call(self, cmd, **args):
        self.n += 1
        self.f.write((json.dumps({"id": self.n, "token": self.token, "cmd": cmd, "args": args}) + "\n").encode()); self.f.flush()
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
    c = Client(server.address, server.token)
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
    c = Client(server.address, server.token)
    c.call("exec_shell", line="edit keep.txt", content="saved")
    c.call("npc_interact", npc="mara", t=1 * 1440 + 14 * 60, jules_location="student_union_counter", kind="order")
    snap = c.call("snapshot_save")["result"]
    snap = json.loads(json.dumps(snap))
    srv2 = CampusOSServer(port=0); srv2.start_background()
    try:
        c2 = Client(srv2.address, srv2.token)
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
    c = Client(server.address, server.token)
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
        c = Client(server.address, server.token)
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


# ---------------- token auth + fail-closed non-JSON ----------------
def _recv_all(sock):
    sock.settimeout(5)
    data = b""
    try:
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                return data, True        # clean EOF: server closed
            data += chunk
    except ConnectionResetError:
        return data, True
    except socket.timeout:
        return data, False


def test_token_is_per_launch_urlsafe_and_unique():
    a, b = CampusOSServer(port=0), CampusOSServer(port=0)
    try:
        assert a.token != b.token and len(a.token) >= 43
        import re
        assert re.fullmatch(r"[A-Za-z0-9_-]+", a.token)
    finally:
        a.server_close(); b.server_close()


def test_missing_or_wrong_token_executes_nothing(server):
    before = server.session.snapshot()
    for tok in (None, "", "wrong", server.token[:-1], server.token + "x", 5, ["x"], "\u00e9" * 10):
        s = socket.create_connection(server.address, timeout=5)
        req = {"id": 1, "cmd": "record_action",
               "args": {"faction": "service_staff", "direction": "down", "visibility": "public", "magnitude": 5}}
        if tok is not None:
            req["token"] = tok
        s.sendall((json.dumps(req) + "\n").encode())
        resp = json.loads(s.makefile("rb").readline())
        assert resp == {"id": 1, "ok": False, "error": "unauthorized"}
        s.close()
    assert server.session.snapshot() == before        # nothing ran
    assert server.session.seq == 0


def test_token_required_on_every_command_even_hello(server):
    s = socket.create_connection(server.address, timeout=5)
    f = s.makefile("rwb")
    for cmd in ("hello", "exec_shell", "snapshot_save", "reputation", "bogus"):
        f.write((json.dumps({"id": cmd, "cmd": cmd, "args": {}}) + "\n").encode()); f.flush()
        assert json.loads(f.readline())["error"] == "unauthorized"
    f.write((json.dumps({"id": 9, "token": server.token, "cmd": "hello"}) + "\n").encode()); f.flush()
    assert json.loads(f.readline())["ok"] is True
    s.close()


def test_http_garbage_then_valid_command_executes_nothing_and_closes(server):
    before = server.session.snapshot()
    s = socket.create_connection(server.address, timeout=5)
    valid = json.dumps({"id": 1, "token": server.token, "cmd": "record_action",
                        "args": {"faction": "service_staff", "direction": "down", "visibility": "public", "magnitude": 5}})
    edit = json.dumps({"id": 2, "token": server.token, "cmd": "exec_shell",
                       "args": {"line": "edit pwned.txt", "content": "x"}})
    s.sendall(b"POST / HTTP/1.1\r\n" + valid.encode() + b"\n" + edit.encode() + b"\n")
    data, closed = _recv_all(s)
    assert closed and data == b""                      # no response at all, connection closed
    s.close()
    assert server.session.snapshot() == before        # NOTHING executed
    assert server.session.seq == 0
    assert server.session.ledger.notoriety["service_staff"] == 0
    assert not server.session.vfs.exists("/home/jules/pwned.txt")


@pytest.mark.parametrize("junk", [b"not json\n", b"[1,2]\n", b"42\n", b"\xff\xfe\n", b"\n", b'"str"\n', b"{bad\n"])
def test_first_non_json_object_line_closes_connection(server, junk):
    s = socket.create_connection(server.address, timeout=5)
    ok = json.dumps({"id": 1, "token": server.token, "cmd": "hello"}).encode() + b"\n"
    s.sendall(junk + ok)
    data, closed = _recv_all(s)
    assert closed and data == b""
    s.close()


def test_valid_commands_before_junk_still_work_then_close(server):
    s = socket.create_connection(server.address, timeout=5)
    f = s.makefile("rwb")
    f.write((json.dumps({"id": 1, "token": server.token, "cmd": "hello"}) + "\n").encode()); f.flush()
    assert json.loads(f.readline())["ok"]
    f.write(b"GET / HTTP/1.1\r\n"); f.flush()
    assert f.readline() == b""                         # closed
    s.close()


def test_serve_subprocess_prints_port_and_token_and_authenticates():
    import os, subprocess, sys, pathlib
    tools = str(pathlib.Path(__file__).resolve().parents[2])
    env = {**os.environ, "PYTHONPATH": tools}
    p = subprocess.Popen([sys.executable, "-m", "campusos", "serve", "--port", "0"],
                         stdout=subprocess.PIPE, env=env, text=True)
    try:
        info = json.loads(p.stdout.readline())
        assert info["campusos"] == "listening" and info["host"] == "127.0.0.1" and len(info["token"]) >= 43
        c = Client(("127.0.0.1", info["port"]), info["token"])
        assert c.call("hello")["ok"]
        c.close()
        bad = Client(("127.0.0.1", info["port"]), "nope")
        assert bad.call("hello")["error"] == "unauthorized"
        bad.close()
    finally:
        p.kill(); p.wait(); p.stdout.close()


# ---------------- NLMS + promotion gate (exact) ----------------
from fractions import Fraction as F
from campusos.defender import NLMS, Confusion, promotion_ok


def test_nlms_exact_two_steps():
    m = NLMS(3, mu=F(1, 2), eps=F(1))
    assert m.w == [0, 0, 0]
    y_hat, e = m.update((1, 2, 2), 1)
    assert (y_hat, e) == (0, 1)
    assert m.w == [F(1, 20), F(1, 10), F(1, 10)]
    y_hat, e = m.update((2, 0, 1), 0)
    assert (y_hat, e) == (F(1, 5), F(-1, 5))
    assert m.w == [F(1, 60), F(1, 10), F(1, 12)]


def test_nlms_float_inputs_close_and_deterministic():
    a, b = NLMS(3, mu=0.5, eps=1.0), NLMS(3, mu=0.5, eps=1.0)
    for m in (a, b):
        m.update((1, 2, 2), 1); m.update((2, 0, 1), 0)
    assert a.w == b.w
    for got, want in zip(a.w, (1 / 60, 1 / 10, 1 / 12)):
        assert got == pytest.approx(want, abs=1e-12)


@pytest.mark.parametrize("mu", [0, -1, 2, 3, F(2), 0.0, 2.0, float("nan"), True])
def test_nlms_rejects_bad_mu(mu):
    with pytest.raises(ValueError):
        NLMS(3, mu=mu, eps=1)


@pytest.mark.parametrize("eps", [0, -1, F(-1, 2), 0.0, float("nan"), False])
def test_nlms_rejects_bad_eps(eps):
    with pytest.raises(ValueError):
        NLMS(3, mu=1, eps=eps)


def test_nlms_accepts_boundaries_and_rejects_bad_input_vectors():
    NLMS(3, mu=F(1, 1000), eps=F(1, 1000)); NLMS(3, mu=F(199, 100), eps=1)
    m = NLMS(3)
    for x in ((1, 2), (1, 2, 3, 4), "abc", (1, 2, "x"), (1, 2, True)):
        with pytest.raises(ValueError):
            m.update(x, 1)
    m.update((0, 0, 0), 1)      # zero vector is fine because eps > 0
    assert m.w == [0, 0, 0]


def test_promotion_gate_cases():
    live = Confusion(tp=15, fn=5, fp=10)
    assert (live.recall, live.precision) == (F(3, 4), F(3, 5))
    a, b, c = Confusion(12, 8, 2), Confusion(16, 4, 8), Confusion(18, 2, 30)
    assert a.recall == F(3, 5) and not promotion_ok(live, a)          # recall regressed
    assert (b.recall, b.precision) == (F(4, 5), F(2, 3)) and promotion_ok(live, b)
    assert c.precision == F(3, 8) and not promotion_ok(live, c)       # precision < 1/2
    assert promotion_ok(live, Confusion(15, 5, 15))                    # equal recall, precision exactly 1/2
    assert not promotion_ok(live, Confusion(15, 5, 16))
    assert not promotion_ok(Confusion(0, 0, 0), Confusion(0, 0, 0))    # no positives: precision 0 -> rejected


def _onehot_holdout():
    """20 positives (dims 0-19) and 40 negatives (dims 20-59); one-hot so a model's
    weight vector chooses exactly which samples it flags."""
    h = []
    for i in range(60):
        x = [0] * 60
        x[i] = 1
        h.append((tuple(x), 1 if i < 20 else 0))
    return h


def _flagging(pos, neg):
    w = [0] * 60
    for i in range(pos):
        w[i] = 1
    for i in range(neg):
        w[20 + i] = 1
    return NLMS(60, weights=w)


def test_defender_applies_gate_to_live_model_on_same_holdout():
    h = _onehot_holdout()
    d = Defender()
    live, A, B, C = _flagging(15, 10), _flagging(12, 2), _flagging(16, 8), _flagging(18, 30)
    assert Defender.evaluate(live, h).recall == F(3, 4) and Defender.evaluate(live, h).precision == F(3, 5)
    assert (Defender.evaluate(A, h).tp, Defender.evaluate(A, h).fn, Defender.evaluate(A, h).fp) == (12, 8, 2)
    assert d.propose_model(live, h) and d.model is live              # first model: precision-only rule
    assert not d.propose_model(A, h) and d.model is live             # recall 3/5 < 3/4
    assert d.propose_model(B, h) and d.model is B                    # recall 4/5, precision 2/3
    assert not d.propose_model(C, h) and d.model is B                # precision 3/8
    assert not d.propose_model(_flagging(0, 0), h) and d.model is B


def test_first_model_needs_precision_at_least_half():
    h = _onehot_holdout()
    d = Defender()
    assert not d.propose_model(_flagging(18, 30), h) and d.model is None   # precision 3/8
    assert d.propose_model(_flagging(10, 10), h) and d.model is not None   # precision exactly 1/2


def test_same_holdout_rejects_candidate_that_stale_stats_would_admit():
    h = _onehot_holdout()
    live = _flagging(20, 0)                       # perfect on this holdout
    cand = _flagging(10, 0)                       # recall 1/2, precision 1
    d = Defender()
    assert d.propose_model(live, h)
    stale = Confusion(tp=1, fn=19, fp=0)          # what an old promotion on other data might have recorded
    assert promotion_ok(stale, Defender.evaluate(cand, h))     # the OLD comparison would let it through
    assert not d.propose_model(cand, h) and d.model is live    # same-holdout comparison rejects it


def test_propose_model_validates_inputs():
    d = Defender()
    for bad in ([], None, "x", [((1, 0, 0), 2)], [((1, 0, 0), True)], [((1, 0), 1)], [(1, 1, 1)], [5]):
        with pytest.raises(ValueError):
            d.propose_model(NLMS(3), bad)
    with pytest.raises(ValueError):
        d.propose_model("not a model", [((1, 0, 0), 1)])


def test_nlms_denominators_stay_bounded_5000_random_updates():
    import random
    rng = random.Random(12345)
    m = NLMS(8, mu=F(1, 2), eps=F(1))
    for _ in range(5000):
        m.update(tuple(rng.randint(0, 5) for _ in range(8)), rng.randint(0, 1))
        assert all(isinstance(w, F) and w.denominator <= 2 ** 32 for w in m.w)
    assert any(w != 0 for w in m.w)


def test_nlms_floats_untouched_by_denominator_bound():
    m = NLMS(2, mu=0.5, eps=1.0)
    m.update((1.5, 2.5), 1)
    assert all(isinstance(w, float) for w in m.w)


def test_model_snapshot_round_trip_matches_never_saving():
    h = _onehot_holdout()
    s = Session()
    m = NLMS(3, mu=F(1, 2), eps=F(1))
    m.update((1, 2, 2), 1); m.update((2, 0, 1), 0)
    s.defender.model = m
    snap = json.loads(json.dumps(s.handle("snapshot_save")["result"]))
    saved = snap["defender"]["model"]
    assert saved == {"dim": 3, "mu": "1/2", "eps": "1/1", "weights": ["1/60", "1/10", "1/12"]}
    s2 = Session()
    assert s2.handle("snapshot_load", {"snapshot": snap})["result"]["loaded"]
    restored = s2.defender.model
    assert restored.w == m.w and restored.mu == m.mu and restored.eps == m.eps and restored.dim == 3
    m.update((3, 1, 4), 1); restored.update((3, 1, 4), 1)         # one more update on each
    assert restored.w == m.w
    assert s2.defender.propose_model(NLMS(3), [((1, 0, 0), 1)]) in (True, False)  # still usable


def test_float_model_snapshot_round_trip():
    s = Session()
    m = NLMS(2, mu=0.5, eps=1.0); m.update((1.5, 2.5), 1)
    s.defender.model = m
    snap = json.loads(json.dumps(s.handle("snapshot_save")["result"]))
    s2 = Session(); s2.handle("snapshot_load", {"snapshot": snap})
    assert s2.defender.model.w == m.w and s2.defender.model.mu == 0.5


@pytest.mark.parametrize("bad_model", [
    {"dim": 3, "mu": "1/2", "eps": "1/1", "weights": ["1/0", "0/1", "0/1"]},
    {"dim": 3, "mu": "2/1", "eps": "1/1", "weights": ["0/1"] * 3},
    {"dim": 3, "mu": "1/2", "eps": "0/1", "weights": ["0/1"] * 3},
    {"dim": 3, "mu": "1/2", "eps": "1/1", "weights": ["0/1"] * 2},
    {"dim": 3, "mu": "1/2", "eps": "1/1", "weights": ["abc", "0/1", "0/1"]},
    {"dim": 3, "mu": "1/2", "eps": "1/1", "weights": ["1" * 200 + "/1", "0/1", "0/1"]},
    {"dim": 0, "mu": "1/2", "eps": "1/1", "weights": []},
    {"dim": 3, "mu": True, "eps": "1/1", "weights": ["0/1"] * 3},
    "nope",
])
def test_bad_model_snapshot_rejected_atomically(bad_model):
    s = Session()
    s.handle("exec_shell", {"line": "edit keep.txt", "content": "k"})
    snap = json.loads(json.dumps(s.handle("snapshot_save")["result"]))
    snap["defender"]["model"] = bad_model
    s3 = Session()
    with pytest.raises(Exception):
        s3.handle("snapshot_load", {"snapshot": snap})
    assert not s3.vfs.exists("/home/jules/keep.txt")         # nothing half-applied


def test_old_snapshot_without_model_key_still_loads():
    s = Session()
    snap = json.loads(json.dumps(s.handle("snapshot_save")["result"]))
    del snap["defender"]["model"]
    assert Session().handle("snapshot_load", {"snapshot": snap})["result"]["loaded"]


def test_confusion_rejects_bad_counts():
    for args in ((-1, 0, 0), (1.5, 0, 0), (True, 0, 0), ("1", 0, 0)):
        with pytest.raises(ValueError):
            Confusion(*args)


def test_nlms_defender_still_fictional_only_and_alerts_deterministic():
    d = Defender()
    d.propose_model(NLMS(3), [((1, 0, 0), 1)])
    with pytest.raises(ValueError):
        d.ingest(ev("ping", host="8.8.8.8"))
    assert d.ingest(ev("ping")) == [] and d.ingest(ev("port_scan"))[0]["type"] == "defender_alert"


# ---------------- lone-surrogate token ----------------
def test_lone_surrogate_token_is_unauthorized_not_a_crash(server, capfd):
    capfd.readouterr()
    s = socket.create_connection(server.address, timeout=5)
    f = s.makefile("rwb")
    for payload in (b'{"id":1,"token":"\\ud800","cmd":"hello"}\n',
                    b'{"id":2,"token":"\\udfff\\ud800x","cmd":"hello"}\n',
                    b'{"id":3,"token":"\\ud83d","cmd":"snapshot_save"}\n'):
        f.write(payload); f.flush()
        resp = json.loads(f.readline())
        assert resp["ok"] is False and resp["error"] == "unauthorized" and resp["id"] == json.loads(payload)["id"]
    # same connection is still alive and usable with the real token
    f.write((json.dumps({"id": 9, "token": server.token, "cmd": "hello"}) + "\n").encode()); f.flush()
    assert json.loads(f.readline())["ok"] is True
    # lone surrogates in other fields must not crash either
    f.write((json.dumps({"id": 10, "token": server.token, "cmd": "exec_shell",
                         "args": {"line": "edit s.txt", "content": "\ud800"}}) + "\n").encode()); f.flush()
    r = json.loads(f.readline())
    assert r["ok"] in (True, False)
    f.write((json.dumps({"id": "\ud800", "token": server.token, "cmd": "hello"}) + "\n").encode()); f.flush()
    assert json.loads(f.readline())["ok"] is True
    s.close()
    time.sleep(0.2)
    assert capfd.readouterr().err == ""          # no traceback on stderr
