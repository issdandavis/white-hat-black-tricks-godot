"""Adapters that make an *external* cabinet look like an ArcadeSim.

StdioSim  - arcade_lab (or any process) speaking ``arcade-sim/1`` NDJSON over stdin/stdout. Lines on stdout that do
            not start with '{' (Godot's banner, prints) are skipped. One request line -> one reply line.
BridgeSim - the game's AgentBridge (wbt-agent/1, 127.0.0.1 TCP, lock-step) using the spec's arcade actions:
            arcade_start {cabinet, seed, tuning}, arcade_step {inputs, frames}, arcade_stop; state in obs.arcade.
Both expect the reply "arcade state" shape: {obs, events, done, score, state_hash, outcome?}.
"""
from __future__ import annotations

import base64
import io
import json
import os
import selectors
import socket
import subprocess
import time
from typing import Any, Dict, List, Optional

from . import SIM_PROTOCOL
from .sim import ArcadeSim, SimError


class _StateMixin(ArcadeSim):
    def _init_state(self) -> None:
        self._st: Dict[str, Any] = {"obs": {}, "events": [], "done": False, "score": 0, "state_hash": "", "outcome": None}
        self._pending: List[Dict[str, Any]] = []

    def _take(self, st: Any) -> None:
        if not isinstance(st, dict) or "obs" not in st or "state_hash" not in st:
            raise SimError(f"arcade state missing obs/state_hash: {str(st)[:200]}")
        self._st = st
        self._pending.extend(st.get("events") or [])

    def observe(self) -> Dict[str, Any]:
        return self._st.get("obs") or {}

    def events(self) -> List[Dict[str, Any]]:
        out, self._pending = self._pending, []
        return out

    def is_done(self) -> bool:
        return bool(self._st.get("done"))

    def score(self) -> int:
        return int(self._st.get("score") or 0)

    def state_hash(self) -> str:
        return str(self._st.get("state_hash") or "")

    def outcome(self) -> Optional[Dict[str, Any]]:
        return self._st.get("outcome") if self.is_done() else None


class StdioSim(_StateMixin):
    def __init__(self, cmd: List[str], cabinet: str, timeout_s: float = 30.0, env: Optional[Dict[str, str]] = None) -> None:
        if not cmd:
            raise SimError("empty stdio command")
        self.cabinet_id = cabinet
        self.timeout_s = timeout_s
        self._init_state()
        try:
            self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                         env={**os.environ, **(env or {})}, bufsize=0)
        except OSError as e:
            raise SimError(f"could not start {cmd[0]!r}: {e}")
        self._buf = b""
        self._sel = selectors.DefaultSelector()
        self._sel.register(self.proc.stdout, selectors.EVENT_READ)  # type: ignore[arg-type]
        hello = self.call({"op": "hello"})
        if hello.get("protocol") != SIM_PROTOCOL:
            raise SimError(f"peer speaks {hello.get('protocol')!r}, expected {SIM_PROTOCOL}")
        cabs = hello.get("cabinets")
        if isinstance(cabs, list) and cabinet not in cabs:
            raise SimError(f"peer has no cabinet {cabinet!r} (has {cabs})")

    def _readline(self) -> bytes:
        deadline = time.monotonic() + self.timeout_s
        while b"\n" not in self._buf:
            left = deadline - time.monotonic()
            if left <= 0:
                raise SimError(f"stdio sim timed out after {self.timeout_s:g}s")
            if not self._sel.select(timeout=left):
                continue
            chunk = os.read(self.proc.stdout.fileno(), 65536)  # type: ignore[union-attr]
            if not chunk:
                raise SimError(f"stdio sim exited (code {self.proc.poll()})")
            self._buf += chunk
        line, self._buf = self._buf.split(b"\n", 1)
        return line

    def call(self, req: Dict[str, Any]) -> Dict[str, Any]:
        if self.proc.poll() is not None:
            raise SimError(f"stdio sim is not running (code {self.proc.returncode})")
        try:
            self.proc.stdin.write((json.dumps(req, separators=(",", ":")) + "\n").encode())  # type: ignore[union-attr]
            self.proc.stdin.flush()  # type: ignore[union-attr]
        except (BrokenPipeError, OSError) as e:
            raise SimError(f"stdio sim pipe closed: {e}")
        while True:
            line = self._readline().strip()
            if not line.startswith(b"{"):
                continue                           # engine banner / stray prints
            try:
                rep = json.loads(line)
            except ValueError:
                continue
            if not rep.get("ok", False):
                err = rep.get("error") or {}
                raise SimError(f"{req.get('op')}: {err.get('code', 'error')}: {err.get('message', '')}".strip())
            return rep

    def manifest(self) -> Dict[str, Any]:
        return self.call({"op": "manifest", "cabinet": self.cabinet_id})["manifest"]

    def reset(self, seed: int, tuning: Optional[Dict[str, Any]] = None) -> None:
        self._pending = []
        try:
            self._take(self.call({"op": "reset", "cabinet": self.cabinet_id, "seed": int(seed), "tuning": tuning or {}}))
        except SimError as e:
            if "unknown tunable" in str(e) or "bad_tuning" in str(e):
                raise ValueError(str(e))
            raise

    def step(self, inputs: Dict[str, Any], dt: float = 1 / 60, frames: int = 1) -> None:
        self._take(self.call({"op": "step", "inputs": inputs, "frames": int(frames)}))

    def frame(self, variant: str = "A"):
        from PIL import Image
        rep = self.call({"op": "frame", "variant": variant})
        return Image.open(io.BytesIO(base64.b64decode(rep["png_b64"]))).convert("RGB")

    def snapshot(self) -> Dict[str, Any]:
        rep = self.call({"op": "snapshot"})
        return rep["snapshot"]

    def close(self) -> None:
        if getattr(self, "proc", None) is None:
            return
        try:
            if self.proc.poll() is None:
                try:
                    self.proc.stdin.write(b'{"op":"bye"}\n')  # type: ignore[union-attr]
                    self.proc.stdin.flush()  # type: ignore[union-attr]
                except OSError:
                    pass
                try:
                    self.proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                    self.proc.wait(timeout=3)
        finally:
            for f in (self.proc.stdin, self.proc.stdout):
                try:
                    f.close()  # type: ignore[union-attr]
                except Exception:
                    pass
            self._sel.close()
            self.proc = None  # type: ignore[assignment]


class BridgeSim(_StateMixin):
    """Drives a cabinet through a lock-step NDJSON bridge (arcade_lab's --arcade-bridge or the game's AgentBridge).

    Loopback only. Accepts both arcade-state shapes:
      harness shape  obs.arcade = {obs, events, done, score, state_hash, outcome}
      arcade_lab     obs.arcade = {active, cabinet, tick, done, score, tier, state_hash, sim: observe(), events, result}
    For the arcade_lab shape the outcome is read from arcade_stop's result when the run is done.
    `launch` (argv) starts the bridge process first (fresh engine per sim) and stops it on close().
    """

    def __init__(self, cabinet: str, host: str = "127.0.0.1", port: int = 8765, timeout_s: float = 30.0,
                 launch: Optional[List[str]] = None, ready_timeout_s: float = 60.0) -> None:
        if host not in ("127.0.0.1", "localhost", "::1"):
            raise SimError("AgentBridge only listens on loopback")
        self.cabinet_id = cabinet
        self.timeout_s = timeout_s
        self._init_state()
        self.proc: Optional[subprocess.Popen] = None
        self.sock: Optional[socket.socket] = None
        if launch:
            try:
                self.proc = subprocess.Popen(launch, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                             start_new_session=True)
            except OSError as e:
                raise SimError(f"could not launch bridge {launch[0]!r}: {e}")
        deadline = time.monotonic() + (ready_timeout_s if launch else timeout_s)
        last: Optional[Exception] = None
        while True:
            try:
                self.sock = socket.create_connection((host, int(port)), timeout=timeout_s)
                break
            except OSError as e:
                last = e
                if not launch or time.monotonic() > deadline or (self.proc and self.proc.poll() is not None):
                    self._kill()
                    raise SimError(f"could not connect to AgentBridge at {host}:{port}: {last}")
                time.sleep(0.25)
        self._buf = b""
        self._id = 0
        self._manifest: Optional[Dict[str, Any]] = None
        self._lab_shape = False
        self._result: Optional[Dict[str, Any]] = None

    def _kill(self) -> None:
        """Stop the launched bridge and everything it started (e.g. xvfb-run -> Xvfb + Godot): it runs in its own session."""
        if self.proc is not None:
            import signal
            for sig in (signal.SIGTERM, signal.SIGKILL):
                try:
                    os.killpg(self.proc.pid, sig)
                except (ProcessLookupError, PermissionError):
                    break
                try:
                    self.proc.wait(timeout=5)
                    time.sleep(0.2)
                except subprocess.TimeoutExpired:
                    continue
                try:                                   # wrapper gone; make sure the rest of the group is too
                    os.killpg(self.proc.pid, 0)
                except (ProcessLookupError, PermissionError):
                    break
        self.proc = None

    def call(self, action: str, **fields: Any) -> Dict[str, Any]:
        self._id += 1
        msg = {"action": action, "id": f"ah{self._id}", **fields}
        try:
            self.sock.sendall((json.dumps(msg, separators=(",", ":")) + "\n").encode())  # type: ignore[union-attr]
            while b"\n" not in self._buf:
                chunk = self.sock.recv(1 << 16)  # type: ignore[union-attr]
                if not chunk:
                    raise SimError("AgentBridge closed the connection")
                self._buf += chunk
        except socket.timeout:
            raise SimError(f"AgentBridge timed out on {action}")
        except OSError as e:
            raise SimError(f"AgentBridge socket error: {e}")
        line, self._buf = self._buf.split(b"\n", 1)
        try:
            rep = json.loads(line)
        except ValueError:
            raise SimError(f"AgentBridge sent non-JSON: {line[:120]!r}")
        if not rep.get("ok"):
            err = rep.get("error") or {}
            raise SimError(f"{action}: {err.get('code', 'error')}: {err.get('message', '')}")
        return rep

    _call = call

    def _arcade(self, rep: Dict[str, Any]) -> Dict[str, Any]:
        st = (rep.get("obs") or {}).get("arcade")
        if st is None:
            st = (rep.get("result") or {}).get("arcade")
        if st is None:
            raise SimError("AgentBridge reply has no obs.arcade")
        if "obs" not in st and "sim" in st:                     # arcade_lab / godot_slice ArcadeSession shape
            self._lab_shape = True
            res = rep.get("result") or {}
            evs = res.get("events") if isinstance(res.get("events"), list) else st.get("events") or []
            st = {"obs": st.get("sim") or {}, "events": evs, "done": bool(st.get("done")), "score": st.get("score", 0),
                  "state_hash": st.get("state_hash", ""), "outcome": None, "tier": st.get("tier")}
        return st

    def manifest(self) -> Dict[str, Any]:
        if self._manifest is None:
            rep = self.call("arcade_list")
            cabs = (rep.get("result") or {}).get("cabinets") or []
            for c in cabs:
                if isinstance(c, dict) and c.get("id") == self.cabinet_id:
                    self._manifest = dict(c.get("manifest") or c)
                    break
            else:
                ids = [c.get("id") for c in cabs if isinstance(c, dict)]
                raise SimError(f"cabinet {self.cabinet_id!r} not offered by arcade_list (has {ids})")
        return self._manifest

    def reset(self, seed: int, tuning: Optional[Dict[str, Any]] = None) -> None:
        self._pending = []
        self._result = None
        rep = self.call("arcade_start", cabinet=self.cabinet_id, seed=int(seed), tuning=tuning or {})
        ign = (rep.get("result") or {}).get("ignored_keys")
        if ign:
            raise ValueError(f"unknown tunable(s) for {self.cabinet_id}: {', '.join(map(str, ign))}")
        self._take(self._arcade(rep))
        self._pending = []

    def step(self, inputs: Dict[str, Any], dt: float = 1 / 60, frames: int = 1, screenshot: bool = False) -> Dict[str, Any]:
        extra = {"screenshot": True} if screenshot else {}
        rep = self.call("arcade_step", inputs=inputs, frames=int(frames), **extra)
        self._take(self._arcade(rep))
        return rep

    def step_frames(self, inputs: Dict[str, Any], frames: int) -> None:
        self.step(inputs, frames=frames)

    def outcome(self) -> Optional[Dict[str, Any]]:
        if not self.is_done():
            return None
        if self._st.get("outcome"):
            return self._st["outcome"]
        if self._lab_shape:
            if self._result is None:
                rep = self.call("arcade_stop")
                self._result = rep.get("result") or {}
            from . import policies
            mod = policies.get(self.cabinet_id)
            if mod is not None and hasattr(mod, "outcome"):
                return mod.outcome(self._result, self.observe())
            return {"win": bool(self._result.get("won", self._result.get("win"))), "survival": 0.0, "fail_reasons": {}}
        return None

    def close(self) -> None:
        if self.sock is not None:
            try:
                if not self._result:
                    self.call("arcade_stop")
            except SimError:
                pass
            try:
                self.sock.close()
            finally:
                self.sock = None
        self._kill()
