"""Tiny local JSON/HTTP bridge so UE5 can talk to CampusOS out-of-process.

POST /inspect {"hex": "48 4e ..."}      -> frame views + anomaly tags
POST /byte    {"value": 72}             -> byte views
POST /run     {"code": "...", "entry": "f", "args": [..]} -> sandbox result
POST /tool/transit {"profile": optional, "seed": optional, "night": optional} -> summary (locked until lab passed)
POST /lab/submit {"code": "...", "profile": "path"}       -> graded lab + receipt
GET  /health
Binds to 127.0.0.1 only.
"""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import inspector, sandbox


def handle(method: str, path: str, body: dict) -> tuple[int, dict]:
    if method == "GET" and path == "/health":
        return 200, {"ok": True, "service": "campusos"}
    if method != "POST":
        return 404, {"error": "not found"}
    try:
        if path == "/inspect":
            frame = bytes.fromhex(body["hex"])
            return 200, inspector.inspect_frame(frame)
        if path == "/byte":
            return 200, inspector.byte_views(int(body["value"]))
        if path == "/run":
            return 200, sandbox.run_code(body["code"], body.get("entry"), body.get("args"),
                                         min(float(body.get("timeout", 5)), 10))
        if path == "/tool/transit":
            from . import transit
            return 200, transit.run_tool(body.get("profile"), int(body.get("seed", 2026)), body.get("night"))
        if path == "/lab/submit":
            from labs import last_bus_lab
            return 200, last_bus_lab.submit(body["code"], body.get("profile"))
    except (KeyError, ValueError, TypeError) as e:
        return 400, {"error": "bad request", "detail": str(e)}
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        data = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(*handle("GET", self.path, {}))

    def do_POST(self):
        n = min(int(self.headers.get("Content-Length", 0)), 200_000)
        try:
            body = json.loads(self.rfile.read(n) or b"{}")
        except json.JSONDecodeError:
            return self._send(400, {"error": "bad json"})
        self._send(*handle("POST", self.path, body))

    def log_message(self, *a):
        pass


def make_server(port: int = 8765) -> ThreadingHTTPServer:
    return ThreadingHTTPServer(("127.0.0.1", port), Handler)
