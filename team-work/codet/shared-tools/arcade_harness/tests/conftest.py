import json
import socket
import sys
import threading
from pathlib import Path

import pytest

TOOL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOL))

from arcadeh import cabinets  # noqa: E402
from arcadeh.capture import capture  # noqa: E402
from arcadeh.ladder import SimSpec  # noqa: E402
from arcadeh.server import arcade_state  # noqa: E402


@pytest.fixture(scope="session")
def spec():
    return SimSpec("parry_pulse_ref")


@pytest.fixture(scope="session")
def stdio_spec():
    return SimSpec("parry_pulse_ref", "stdio", (sys.executable, str(TOOL / "arcade_harness.py"), "serve"))


@pytest.fixture(scope="session")
def default_capture(tmp_path_factory, spec):
    out = tmp_path_factory.mktemp("cap_default")
    capture(spec, 7, out)
    return out


@pytest.fixture(scope="session")
def capture_with(tmp_path_factory, spec):
    cache = {}

    def make(**view):
        key = json.dumps(view, sort_keys=True)
        if key not in cache:
            out = tmp_path_factory.mktemp("cap")
            capture(spec, 7, out, view=view)
            cache[key] = out
        return cache[key]
    return make


class FakeArcadeBridge:
    """Minimal AgentBridge (wbt-agent/1 shaped replies) exposing the arcade_* actions over the builtin sim."""

    def __init__(self):
        self.srv = socket.socket()
        self.srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen(4)
        self.port = self.srv.getsockname()[1]
        self.actions = []
        self.step = 0
        self._stop = False
        self.t = threading.Thread(target=self._serve, daemon=True)
        self.t.start()

    def _serve(self):
        while not self._stop:
            try:
                conn, _ = self.srv.accept()
            except OSError:
                return
            threading.Thread(target=self._client, args=(conn,), daemon=True).start()

    def _client(self, conn):
        buf = b""
        sim = None
        with conn:
            while True:
                try:
                    chunk = conn.recv(65536)
                except OSError:
                    return
                if not chunk:
                    return
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    req = json.loads(line)
                    self.actions.append(req["action"])
                    self.step += 1
                    rep = {"id": req.get("id"), "step": self.step, "ok": True, "result": {}, "obs": {}, "obs_hash": "x", "sim_s": 0}
                    a = req["action"]
                    if a == "arcade_list":
                        rep["result"] = {"cabinets": [{"id": c, "manifest": m.MANIFEST} for c, m in cabinets.CABINETS.items()]}
                    elif a == "arcade_start":
                        sim = cabinets.new_sim(req["cabinet"])
                        sim.reset(req["seed"], req.get("tuning") or {})
                        sim.events()
                        rep["obs"]["arcade"] = arcade_state(sim)
                    elif a == "arcade_step":
                        if sim is None:
                            rep = {"id": req.get("id"), "ok": False, "error": {"code": "no_cabinet", "message": "start first"}}
                        else:
                            evs = []
                            for _ in range(int(req.get("frames", 1))):
                                if sim.is_done():
                                    break
                                sim.step(req.get("inputs") or {})
                                evs += sim.events()
                            st = arcade_state(sim)
                            st["events"] = evs + st["events"]
                            rep["obs"]["arcade"] = st
                    elif a == "arcade_stop":
                        sim = None
                    else:
                        rep = {"id": req.get("id"), "ok": False, "error": {"code": "unknown_action", "message": a}}
                    conn.sendall((json.dumps(rep) + "\n").encode())

    def close(self):
        self._stop = True
        self.srv.close()


@pytest.fixture
def fake_bridge():
    b = FakeArcadeBridge()
    yield b
    b.close()
