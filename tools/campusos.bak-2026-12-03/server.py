"""Newline-delimited JSON over TCP, bound to 127.0.0.1 only.

Request : {"id": <any>, "cmd": "<name>", "args": {...}}\\n
Response: {"id": <same>, "ok": true,  "result": {...}, "events": [...]}\\n
          {"id": <same>, "ok": false, "error": "message"}\\n
Commands: hello exec_shell run_lab snapshot_save snapshot_load record_action
          reputation npc_interact npc_position defender_ingest defender_train
"""
from __future__ import annotations

import json
import socketserver
import threading
from typing import Optional, Tuple

from .session import CommandError, Session

MAX_LINE_BYTES = 1_048_576
LOOPBACK = "127.0.0.1"


class _Handler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        srv: "CampusOSServer" = self.server  # type: ignore[assignment]
        self.request.settimeout(srv.idle_timeout)
        while True:
            try:
                line = self.rfile.readline(MAX_LINE_BYTES + 1)
            except (OSError, ValueError):
                return
            if not line:
                return
            if len(line) > MAX_LINE_BYTES:
                self._send({"id": None, "ok": False, "error": "line too long"})
                return
            self._send(srv.dispatch(line))

    def _send(self, obj: dict) -> None:
        try:
            self.wfile.write((json.dumps(obj, separators=(",", ":")) + "\n").encode("utf-8"))
            self.wfile.flush()
        except OSError:
            pass


class CampusOSServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, port: int = 0, session: Optional[Session] = None, idle_timeout: float = 300.0,
                 host: str = LOOPBACK):
        if host != LOOPBACK:
            raise ValueError("CampusOS only binds to 127.0.0.1")
        super().__init__((LOOPBACK, port), _Handler)
        self.session = session or Session()
        self.idle_timeout = idle_timeout
        self._lock = threading.Lock()
        self._thread: Optional[threading.Thread] = None

    @property
    def address(self) -> Tuple[str, int]:
        return self.server_address[:2]

    def dispatch(self, raw: bytes) -> dict:
        try:
            req = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return {"id": None, "ok": False, "error": "invalid JSON"}
        if not isinstance(req, dict):
            return {"id": None, "ok": False, "error": "request must be an object"}
        rid = req.get("id")
        try:
            with self._lock:
                out = self.session.handle(req.get("cmd"), req.get("args"))
            return {"id": rid, "ok": True, "result": out["result"], "events": out["events"]}
        except CommandError as e:
            return {"id": rid, "ok": False, "error": str(e)}
        except Exception:  # never leak internals or die on a bad request
            return {"id": rid, "ok": False, "error": "internal error"}

    def start_background(self) -> None:
        self._thread = threading.Thread(target=self.serve_forever, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self.shutdown()
        self.server_close()
