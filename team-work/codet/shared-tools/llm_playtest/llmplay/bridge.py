"""Client for the game's AgentBridge (``wbt-agent/1``): newline-delimited JSON over TCP on 127.0.0.1, lock-step.

One request line -> exactly one reply line:
  {"action": NAME, ...args, "id": optional, "timeout_s": optional, "screenshot": optional bool, "views": optional [..]}
  {"id", "step", "ok": bool, "result": {...} | "error": {"code","message"}, "obs": {...}, "obs_hash", "reward_hints", "sim_s"}
A second client gets {"ok":false,"error":{"code":"busy"}} and is dropped.
"""
from __future__ import annotations

import json
import socket
import time
from typing import Any, Dict, Optional

from . import PROTOCOL

MAX_LINE = 16 * 1024 * 1024


class BridgeError(Exception):
    """Base class: anything that makes the bridge unusable."""


class BridgeDisconnected(BridgeError):
    pass


class BridgeTimeout(BridgeError):
    pass


class BridgeBusy(BridgeError):
    pass


class BridgeProtocolError(BridgeError):
    pass


class BridgeClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 8765, *, connect_timeout: float = 30.0, call_timeout: float = 120.0):
        if host not in ("127.0.0.1", "localhost", "::1"):
            raise BridgeError("the AgentBridge only listens on loopback; refusing to connect to %r" % host)
        self.host, self.port = host, int(port)
        self.connect_timeout, self.call_timeout = float(connect_timeout), float(call_timeout)
        self._sock: Optional[socket.socket] = None
        self._buf = b""
        self.calls = 0
        self.last_latency = 0.0

    def connect(self) -> "BridgeClient":
        deadline = time.monotonic() + self.connect_timeout
        last: Optional[Exception] = None
        while True:
            try:
                s = socket.create_connection((self.host, self.port), timeout=min(5.0, max(0.5, deadline - time.monotonic())))
                s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                self._sock, self._buf = s, b""
                return self
            except OSError as e:
                last = e
                if time.monotonic() >= deadline:
                    raise BridgeDisconnected(f"could not connect to {self.host}:{self.port} within {self.connect_timeout:g}s ({last})")
                time.sleep(0.25)

    def close(self) -> None:
        if self._sock is not None:
            try:
                self._sock.close()
            except OSError:
                pass
        self._sock = None

    def __enter__(self) -> "BridgeClient":
        return self.connect() if self._sock is None else self

    def __exit__(self, *a: Any) -> None:
        self.close()

    def _readline(self, timeout: float) -> bytes:
        assert self._sock is not None
        deadline = time.monotonic() + timeout
        while b"\n" not in self._buf:
            left = deadline - time.monotonic()
            if left <= 0:
                raise BridgeTimeout(f"no reply from the bridge within {timeout:g}s")
            self._sock.settimeout(left)
            try:
                chunk = self._sock.recv(65536)
            except socket.timeout:
                raise BridgeTimeout(f"no reply from the bridge within {timeout:g}s")
            except OSError as e:
                raise BridgeDisconnected(f"connection error: {e}")
            if not chunk:
                raise BridgeDisconnected("the bridge closed the connection")
            self._buf += chunk
            if len(self._buf) > MAX_LINE and b"\n" not in self._buf:
                raise BridgeProtocolError("reply line exceeds %d bytes" % MAX_LINE)
        line, _, self._buf = self._buf.partition(b"\n")
        return line

    def send_raw(self, text: str, timeout: Optional[float] = None) -> Dict[str, Any]:
        """Send one raw line, return the parsed reply object."""
        if self._sock is None:
            raise BridgeDisconnected("not connected")
        t0 = time.monotonic()
        try:
            self._sock.settimeout(10.0)
            self._sock.sendall(text.encode("utf-8") + b"\n")
        except OSError as e:
            raise BridgeDisconnected(f"send failed: {e}")
        raw = self._readline(self.call_timeout if timeout is None else timeout)
        self.last_latency = time.monotonic() - t0
        self.calls += 1
        try:
            reply = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            raise BridgeProtocolError(f"reply was not JSON: {e}")
        if not isinstance(reply, dict) or "ok" not in reply:
            raise BridgeProtocolError("reply was not an object with an 'ok' field")
        err = reply.get("error") or {}
        # connection-level refusal only: the game also uses code "busy" for ordinary action errors ("a menu is open: use choose")
        if reply.get("ok") is False and isinstance(err, dict) and err.get("code") == "busy" and "one client" in str(err.get("message", "")):
            raise BridgeBusy("another client is already connected to the bridge (one client at a time)")
        return reply

    def call(self, action: str, timeout: Optional[float] = None, **fields: Any) -> Dict[str, Any]:
        req = dict(fields)
        req["action"] = action
        return self.send_raw(json.dumps(req, separators=(",", ":")), timeout)

    def hello(self) -> Dict[str, Any]:
        r = self.call("hello")
        proto = (r.get("result") or {}).get("protocol")
        if proto != PROTOCOL:
            raise BridgeProtocolError(f"expected protocol {PROTOCOL}, bridge says {proto!r}")
        return r
