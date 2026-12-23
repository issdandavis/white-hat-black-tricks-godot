"""A fake in-game IDE API (same wire protocol as IdeApiServer) for tests. Python stdlib only."""
from __future__ import annotations

import json
import os
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class FakeIde:
    def __init__(self):
        self.files = {"/home/jules/hello.harbor": 'print("hi")\n'}
        self.active = ""
        self.buffers = {}
        self.output = []
        self.run_state = "idle"
        self.events = []
        self.subs = {}
        self.calls = []
        self.lock = threading.Lock()
        # embodied agents (mirrors IdePresence): sessions -> character -> station
        self.embodied = False
        self.stations = {"desk": "", "desk2": ""}
        self.sessions = {}
        self.characters = {}
        self.labs_started = []
        self._n = 0

    def ev(self, name, data):
        self.events.append({"seq": len(self.events) + 1, "name": name, "data": data})

    def presence(self, method, p, client):
        sid = p.get("session", "")
        if method == "spawn_character":
            self._n += 1
            cid, sid = "agent%d" % self._n, "sess%d" % self._n
            self.characters[cid] = {"station": "", "name": p.get("name", client)}
            self.sessions[sid] = cid
            return {"ok": True, "session": sid, "character": cid, "seated": False}
        if method == "list_stations":
            return {"ok": True, "stations": [{"id": k, "free": v == "", "occupant": v} for k, v in self.stations.items()]}
        if sid not in self.sessions:
            return {"ok": False, "error": "no_session", "detail": "call spawn_character first"}
        cid = self.sessions[sid]
        ch = self.characters[cid]
        if method == "sit":
            st = p.get("station") or next((k for k, v in self.stations.items() if v == ""), "")
            if not st:
                return {"ok": False, "error": "no_free_station"}
            if self.stations.get(st, None) is None:
                return {"ok": False, "error": "unknown_station"}
            if self.stations[st] not in ("", cid):
                return {"ok": False, "error": "station_occupied"}
            if ch["station"] and ch["station"] != st:
                self.stations[ch["station"]] = ""
            self.stations[st] = cid
            ch["station"] = st
            return {"ok": True, "station": st, "character": cid, "seated": True}
        if method == "stand":
            if ch["station"]:
                self.stations[ch["station"]] = ""
            ch["station"] = ""
            return {"ok": True, "seated": False}
        if method == "session_status":
            return {"ok": True, "session": sid, "character": cid, "station": ch["station"], "seated": bool(ch["station"])}
        if method == "leave_session":
            self.presence("stand", p, client)
            del self.sessions[sid]
            return {"ok": True, "left": sid}
        return None

    def dispatch(self, method, p, client):
        self.calls.append((method, p, client))
        if self.embodied:
            if method in ("spawn_character", "claim_character", "leave_session", "list_stations", "session_status", "sit", "stand"):
                return self.presence(method, p, client)
            sid = p.get("session", "")
            if sid not in self.sessions:
                return {"ok": False, "error": "no_session", "detail": "call spawn_character first"}
            if not self.characters[self.sessions[sid]]["station"]:
                return {"ok": False, "error": "not_seated", "detail": "sit at a PC first"}
            if method == "lab_list":
                return {"ok": True, "labs": [{"id": "last_bus"}, {"id": "intro_python_01"}, {"id": "harbornet_diag_00"}]}
            if method == "lab_start":
                self.labs_started.append(p.get("lab"))
                self.ev("lab_started", {"lab": p.get("lab")})
                return {"ok": True, "lab": p.get("lab")}
            if method == "lab_status":
                return {"ok": True, "active": self.labs_started[-1] if self.labs_started else ""}
            if method in ("lab_submit", "lab_hint", "lab_language", "lab_close", "terminal"):
                return {"ok": True, "method": method}
        if method == "get_state":
            return {"ok": True, "active": self.active, "run": {"state": self.run_state}, "event_seq": len(self.events)}
        if method == "list_files":
            return {"ok": True, "files": [{"path": k, "size": len(v)} for k, v in sorted(self.files.items())]}
        if method == "read_file":
            path = p.get("path", "")
            if ".." in path or ":" in path:
                return {"ok": False, "error": "bad_path", "detail": path}
            if path not in self.files:
                return {"ok": False, "error": "not_found", "detail": path}
            return {"ok": True, "path": path, "text": self.files[path]}
        if method == "write_file":
            self.files[p["path"]] = p["text"]
            self.ev("files_changed", {"path": p["path"]})
            return {"ok": True, "path": p["path"]}
        if method == "open_file":
            path = p["path"]
            if path not in self.files:
                if not p.get("create"):
                    return {"ok": False, "error": "not_found", "detail": path}
                self.files[path] = ""
            self.buffers.setdefault(path, self.files[path])
            self.active = path
            return {"ok": True, "path": path, "text": self.buffers[path]}
        if method in ("get_buffer", "set_buffer", "insert_text", "save_file", "get_cursor", "set_cursor", "undo", "redo"):
            if not self.active:
                return {"ok": False, "error": "no_buffer", "detail": "open a file first"}
            if method == "set_buffer":
                self.buffers[self.active] = p["text"]
            if method == "insert_text":
                self.buffers[self.active] += p["text"]
                self.ev("buffer_changed", {"path": self.active, "source": "api"})
            if method == "save_file":
                self.files[self.active] = self.buffers[self.active]
            return {"ok": True, "path": self.active, "text": self.buffers[self.active], "cursor": {"line": 0, "col": 0}}
        if method == "run":
            self.run_state = "running"
            src = self.buffers.get(self.active, "")
            self.output.append("> run " + self.active)
            self.output.append("ran %d chars" % len(src))

            def finish():
                time.sleep(0.2)
                self.run_state = "done"
                self.output.append("-- finished")
                self.ev("run_state", {"state": "done"})
            threading.Thread(target=finish, daemon=True).start()
            return {"ok": True, "state": "running"}
        if method == "stop":
            self.run_state = "stopped"
            return {"ok": True, "state": "stopped"}
        if method == "get_output":
            since = int(p.get("since", 0))
            return {"ok": True, "lines": self.output[since:], "next": len(self.output), "state": self.run_state}
        if method == "subscribe":
            sid = "sub%d" % (len(self.subs) + 1)
            self.subs[sid] = p.get("events", [])
            return {"ok": True, "subscription": sid, "seq": len(self.events)}
        if method == "poll_events":
            sid = p.get("subscription")
            if sid not in self.subs:
                return {"ok": False, "error": "no_subscription"}
            end = time.monotonic() + p.get("wait_ms", 0) / 1000.0
            while True:
                evs = [e for e in self.events if e["seq"] > p.get("since", 0) and (not self.subs[sid] or e["name"] in self.subs[sid])]
                if evs or time.monotonic() >= end:
                    return {"ok": True, "events": evs, "seq": len(self.events)}
                time.sleep(0.02)
        return {"ok": False, "error": "unknown_method", "detail": method}


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        srv = self.server
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n)
        if self.headers.get("Authorization", "") != "Bearer " + srv.token:
            srv.rejected += 1
            return self._send(401, {"jsonrpc": "2.0", "id": None, "error": {"code": -32001, "message": "unauthorized"}})
        if srv.limit is not None:
            srv.limit -= 1
            if srv.limit < 0:
                return self._send(429, {"jsonrpc": "2.0", "id": None, "error": {"code": -32029, "message": "rate limited"}})
        msg = json.loads(body)
        res = srv.ide.dispatch(msg["method"], msg.get("params", {}), self.headers.get("X-IDE-Client", ""))
        if res.get("ok"):
            return self._send(200, {"jsonrpc": "2.0", "id": msg.get("id"), "result": res})
        return self._send(200, {"jsonrpc": "2.0", "id": msg.get("id"), "error": {"code": -32000, "message": res["error"], "data": res}})


class FakeServer:
    """Context manager: starts the fake API on 127.0.0.1 and writes a session file in tmpdir."""

    def __init__(self, tmpdir):
        self.tmpdir = str(tmpdir)
        self.ide = FakeIde()

    def __enter__(self):
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        self.httpd.daemon_threads = True
        self.httpd.ide = self.ide
        self.httpd.token = secrets.token_hex(24)
        self.httpd.rejected = 0
        self.httpd.limit = None
        self.port = self.httpd.server_address[1]
        self.session = os.path.join(self.tmpdir, "api_session.json")
        self.write_session()
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()
        return self

    def write_session(self):
        with open(self.session, "w") as f:
            json.dump({"protocol": "ingame-ide/1", "url": "http://127.0.0.1:%d/rpc" % self.port, "port": self.port,
                       "token": self.httpd.token, "pid": os.getpid()}, f)

    @property
    def token(self):
        return self.httpd.token

    def rotate_token(self):
        self.httpd.token = secrets.token_hex(24)
        self.write_session()

    def __exit__(self, *a):
        self.httpd.shutdown()
        self.httpd.server_close()
