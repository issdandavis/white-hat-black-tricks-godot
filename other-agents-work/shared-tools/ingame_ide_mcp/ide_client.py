"""Client for the in-game IDE local API (White Hat, Black Tricks) - MIT, original.

The game writes user://ingame_ide/api_session.json ({"url", "port", "token", "pid", ...}) when its API starts.
This module finds that file, calls POST /rpc with "Authorization: Bearer <token>" and never logs the token.
"""
from __future__ import annotations

import glob
import json
import os
import time
import urllib.error
import urllib.request

SESSION_REL = os.path.join("ingame_ide", "api_session.json")
USERDATA_ROOTS = [
    os.path.expanduser("~/.local/share/godot/app_userdata"),
    "/workspace/gamedev/tools/godot/editor_data/app_userdata",   # self-contained Godot 4.7.2 on the shared box
]


class IdeApiError(Exception):
    """An API call failed. code is a short machine string (unauthorized, rate_limited, unreachable, ...)."""

    def __init__(self, code: str, message: str, data=None):
        super().__init__(message)
        self.code = code
        self.data = data


def find_session(explicit: str | None = None) -> str | None:
    """Path of the session file: explicit arg, $INGAME_IDE_SESSION, else the newest one under known Godot user dirs."""
    for p in (explicit, os.environ.get("INGAME_IDE_SESSION")):
        if p:
            return p
    found = []
    for root in USERDATA_ROOTS:
        found += glob.glob(os.path.join(root, "*", SESSION_REL))
    return max(found, key=os.path.getmtime) if found else None


def load_session(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        s = json.load(f)
    if not isinstance(s, dict) or "token" not in s or ("url" not in s and "port" not in s):
        raise IdeApiError("bad_session", "session file is missing url/port/token")
    url = s.get("url") or "http://127.0.0.1:%d/rpc" % int(s["port"])
    host = url.split("//", 1)[-1].split(":", 1)[0]
    if host not in ("127.0.0.1", "localhost") and not os.environ.get("INGAME_IDE_ALLOW_LAN"):
        raise IdeApiError("lan_refused", "session points at %s; set INGAME_IDE_ALLOW_LAN=1 to use a LAN IDE" % host)
    return {"url": url, "token": str(s["token"])}


class IdeClient:
    """Small JSON-RPC client. Re-reads the session file when the game restarts (new port/token)."""

    def __init__(self, session_path: str | None = None, client_name: str | None = None, timeout: float = 10.0):
        self.session_path = session_path
        self.client_name = (client_name or os.environ.get("INGAME_IDE_CLIENT") or "mcp-agent")[:32]
        self.timeout = timeout
        self._session: dict | None = None
        self._id = 0

    def __repr__(self) -> str:          # never show the token
        return "IdeClient(session=%r, client=%r)" % (self.session_path, self.client_name)

    def _ensure(self, reload: bool = False) -> dict:
        if self._session is None or reload:
            path = find_session(self.session_path)
            if not path or not os.path.exists(path):
                raise IdeApiError("unreachable", "no in-game IDE session found (is the game running with the IDE API on?)")
            self._session = load_session(path)
        return self._session

    def call(self, method: str, params: dict | None = None, timeout: float | None = None, _retry: bool = True):
        s = self._ensure()
        self._id += 1
        body = json.dumps({"jsonrpc": "2.0", "id": self._id, "method": method, "params": params or {}}).encode()
        req = urllib.request.Request(s["url"], data=body, method="POST", headers={
            "Content-Type": "application/json", "Authorization": "Bearer " + s["token"], "X-IDE-Client": self.client_name})
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.timeout) as r:
                reply = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                reply = json.loads(e.read().decode("utf-8"))
            except ValueError:
                reply = {}
            if e.code == 401 and _retry:          # game restarted: new token
                self._ensure(reload=True)
                return self.call(method, params, timeout, _retry=False)
            err = reply.get("error", {}) if isinstance(reply, dict) else {}
            code = {401: "unauthorized", 429: "rate_limited", 403: "forbidden", 413: "too_large"}.get(e.code, "http_%d" % e.code)
            raise IdeApiError(code, err.get("message", code), err.get("data")) from None
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as e:
            if _retry:
                try:
                    self._ensure(reload=True)
                    return self.call(method, params, timeout, _retry=False)
                except IdeApiError:
                    pass
            raise IdeApiError("unreachable", "in-game IDE API not reachable: %s" % type(e).__name__) from None
        if "error" in reply:
            err = reply["error"] or {}
            data = err.get("data") or {}
            raise IdeApiError(str(data.get("error") or err.get("message") or "error"),
                              str(data.get("detail") or err.get("message") or "error"), data)
        return reply.get("result", {})

    def wait_until_idle(self, timeout_s: float = 15.0, poll_s: float = 0.1, session: str | None = None) -> dict:
        """Poll get_state until the run is no longer 'running'."""
        end = time.monotonic() + timeout_s
        q = {"session": session} if session else {}
        st = self.call("get_state", q)
        while st.get("run", {}).get("state") == "running" and time.monotonic() < end:
            time.sleep(poll_s)
            st = self.call("get_state", q)
        return st
