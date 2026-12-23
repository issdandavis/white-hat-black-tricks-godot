"""AgentBridge test adapter.

The game's real AgentBridge (godot_slice/scripts/agent_bridge.gd, protocol ``wbt-agent/1``, docs/design/agent_bridge.md) is a
lock-step TCP/JSON-lines interface that lets an AI play Jules. It does NOT move or report NPC brains (and no agentic
NPC is wired into godot_slice yet), so this module provides:

* ``SimAgentBridge``: a stand-in that speaks the same request/reply protocol (hello, reset, observe, places, wait, go_to,
  talk/interact, quit; everything else answers ``not_available``) on top of the headless Python simulation of ONE character
  package. Jules is a passive visitor: the NPC reads nothing about him (HARD RULE: NPCs never follow Jules).
  The observation has the real schema's fields (``nearby`` etc.); NPC internals are only in the adapter-only ``x_npcs``.
* ``BridgeClient``: newline-JSON client with in-process and TCP transports. The SAME client and probes work against the real
  bridge (``TcpTransport("127.0.0.1", 8765)``) once the character is wired into the game.
* ``serve_tcp``: run the adapter as a 127.0.0.1 server (what ``chartest bridge-serve`` does).
"""
from __future__ import annotations

import json
import math
import socket
import socketserver
import threading
from typing import Any, Dict, List, Optional

from agentic_npc import catalog, timeutil
from agentic_npc.brain import NpcBrain
from agentic_npc.dialogue import LineRequest, TemplateBackend, reset_backend
from agentic_npc.rng import XorShift32

from .runner import Context

PROTOCOL = "wbt-agent/1"
SCHEMA_VERSION = 1
GAITS = {"walk": 1.8, "jog": 3.2, "sprint": 5.5}      # m/s, adapter assumptions (documented in the README)
NEAR_M = 15.0
TALK_M = 4.0
SUPPORTED = ["hello", "reset", "observe", "places", "wait", "go_to", "talk", "interact", "quit"]
STUBS = ["choose", "board_on", "board_off", "skate_trick", "attack", "parry", "dodge", "sleep", "low", "profile"]


class BridgeError(Exception):
    def __init__(self, reply: Dict[str, Any]):
        self.reply = reply
        e = reply.get("error", {})
        super().__init__(f"{e.get('code')}: {e.get('message')}")


def _err(rid: Any, step: int, code: str, message: str, obs: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    return {"id": rid, "step": step, "ok": False, "error": {"code": code, "message": message}, "obs": obs or {}, "sim_s": 0.0}


class SimAgentBridge:
    def __init__(self, ctx: Context, seed: int = 0, mode: str = "core", start: str = "D1 07:30", jules_start: Optional[str] = None,
                 introspect: bool = True):
        self.ctx = ctx
        self.mode = mode
        self.introspect = introspect
        self.world = ctx.new_world()
        self.tm = int(catalog.core()["tick_minutes"])
        self.default_seed = seed
        self.default_start = start
        self.jules_start = jules_start or self.world.place_ids[0]
        self.closed = False
        self.reset(seed, start)

    # ------------------------------------------------------------ session
    def reset(self, seed: Optional[int] = None, start: Optional[str] = None) -> None:
        seed = self.default_seed if seed is None else int(seed)
        start = start or self.default_start
        day, minute = timeutil.parse_dtime(start)
        if minute % self.tm:
            raise ValueError(f"start minute must be a multiple of {self.tm}")
        self.seed = seed
        self.world.reset_runtime()
        self.backend = TemplateBackend()
        reset_backend(self.backend)
        self.abs_min = (day - 1) * 1440 + minute
        self.tick = 0
        self.brains = {d["id"]: NpcBrain(d, self.world, seed=seed, mode=self.mode, tick_minutes=self.tm, dialogue=self.backend,
                                         start_day=day, start_minute=minute) for d in self.ctx.defs}
        names = {d["id"]: d["identity"]["display_name"] for d in self.ctx.defs}
        for b in self.brains.values():
            b.names = names
            if self.mode == "core":
                b.rel = {}
        self.talk_rng = XorShift32.for_stream(seed, "bridge", "talk")   # separate stream: talking never touches NPC state
        self.jules_place = self.jules_start
        self.gait = "jog"
        self.step_n = 0
        self.sim_s = 0.0
        self.events: List[List[Any]] = []
        self.dialogue: Optional[Dict[str, str]] = None
        self._brain_tick()          # state at the start time, like row 0 of an offline run

    def _day_minute(self):
        return self.abs_min // 1440 + 1, self.abs_min % 1440

    def _brain_tick(self) -> None:
        day, minute = self._day_minute()
        order = sorted(self.brains)
        presence: Dict[str, List[str]] = {}
        for i in order:
            if self.brains[i].travel_left == 0:
                presence.setdefault(self.brains[i].location, []).append(i)
        active = self.world.active_events(day, minute) if self.mode == "full" else []
        for i in order:
            self.brains[i].tick(self.tick, day, minute, presence, active)
        if self.mode == "full":
            for i in order:
                for m in self.brains[i].outbox:
                    if m["to"] in self.brains:
                        self.brains[m["to"]].inbox.append(m)
                self.brains[i].outbox = []
        self.tick += 1

    def _advance(self, minutes: int) -> None:
        target = self.abs_min + int(minutes)
        while self.abs_min < target:
            self.abs_min += min(self.tm - self.abs_min % self.tm, target - self.abs_min)
            if self.abs_min % self.tm == 0:
                self._brain_tick()
        self.sim_s += minutes * 60.0 / 2.0     # DayNight min_per_sec = 2.0

    # ------------------------------------------------------------ geometry
    def _npc_pos(self, b: NpcBrain) -> List[float]:
        pa = self.world.places[b.location]["pos"]
        if b.travel_left > 0 or b.moved:
            pb = self.world.places[b.current_place()]["pos"]
            return [round((pa[0] + pb[0]) / 2, 2), 0.0, round((pa[1] + pb[1]) / 2, 2)]
        return [float(pa[0]), 0.0, float(pa[1])]

    def _jules_pos(self) -> List[float]:
        p = self.world.places[self.jules_place]["pos"]
        return [float(p[0]), 0.0, float(p[1])]

    @staticmethod
    def _dist(a: List[float], b: List[float]) -> float:
        return math.hypot(a[0] - b[0], a[2] - b[2])

    def _nearby(self) -> List[Dict[str, Any]]:
        jp = self._jules_pos()
        out = []
        for i in sorted(self.brains):
            b = self.brains[i]
            p = self._npc_pos(b)
            d = self._dist(jp, p)
            if d <= NEAR_M:
                out.append({"id": b.d["identity"].get("engine_name") or i, "name": b.d["identity"]["display_name"], "kind": "person",
                            "distance": round(d, 2), "bearing_deg": 0.0, "pos": p, "verbs": ["talk"]})
        for o in self.world.objects.values():
            pp = self.world.places[o["place"]]["pos"]
            p = [float(pp[0]), 0.0, float(pp[1])]
            d = self._dist(jp, p)
            if d <= NEAR_M:
                out.append({"id": o.get("engine_object") or o["id"], "name": o.get("label", o["id"]), "kind": "object",
                            "distance": round(d, 2), "bearing_deg": 0.0, "pos": p, "verbs": sorted({a["affordance"] for a in o["advertises"]})})
        out.sort(key=lambda e: (e["distance"], e["id"]))
        return out[:24]

    def obs(self) -> Dict[str, Any]:
        day, minute = self._day_minute()
        pl = self.world.places[self.jules_place]
        o = {"schema_version": SCHEMA_VERSION, "step": self.step_n, "sim_s": round(self.sim_s, 2), "day": day,
             "clock": timeutil.fmt_hhmm(minute), "minute": minute, "clock_on": True, "place": self.jules_place, "area": pl.get("area"),
             "jules": {"pos": self._jules_pos(), "yaw": 0.0, "gait": self.gait, "board": False, "seated": False, "holding": None},
             "needs": None, "meters": {}, "money": 0, "credits": 0, "license": None, "objective": None, "focus": None,
             "nearby": self._nearby(), "dialogue": self.dialogue, "menu": None, "toast": "", "events": self.events,
             "done": False, "view": "zero_person"}
        if self.introspect:       # adapter-only (the real bridge does not expose NPC brains)
            o["x_npcs"] = [{"id": i, "engine_name": self.brains[i].d["identity"].get("engine_name"), "place": self.brains[i].location,
                            "moving": bool(self.brains[i].travel_left > 0 or self.brains[i].moved), "goal": self.brains[i].goal,
                            "doing": self.brains[i].doing or "", "object": self.brains[i].obj["id"] if self.brains[i].obj else "",
                            "intent": self.brains[i].intent([]), "needs": {k: round(v, 4) for k, v in sorted(self.brains[i].needs.items())}}
                           for i in sorted(self.brains)]
        return o

    # ------------------------------------------------------------ protocol
    def handle_line(self, line: str) -> str:
        try:
            req = json.loads(line)
        except json.JSONDecodeError as e:
            return json.dumps(_err(None, self.step_n, "bad_json", f"malformed JSON: {e.msg}"))
        return json.dumps(self.handle(req), separators=(",", ":"))

    def handle(self, req: Any) -> Dict[str, Any]:
        if not isinstance(req, dict) or not isinstance(req.get("action"), str):
            return _err(None, self.step_n, "bad_request", "request must be an object with a string 'action'")
        rid, act = req.get("id"), req["action"]
        self.events = []
        if act not in SUPPORTED and act not in STUBS:
            return _err(rid, self.step_n, "unknown_action", f"unknown action {act!r}", self.obs())
        if act in STUBS:
            return _err(rid, self.step_n, "not_available", f"{act!r} is not simulated by the character adapter", self.obs())
        t0 = self.sim_s
        try:
            res = getattr(self, "a_" + act)(req)
        except _BadArgs as e:
            return _err(rid, self.step_n, e.code, str(e), self.obs())
        self.step_n += 1
        return {"id": rid, "step": self.step_n, "ok": True, "result": res, "obs": self.obs(), "sim_s": round(self.sim_s - t0, 2)}

    def a_hello(self, req) -> Dict[str, Any]:
        return {"protocol": PROTOCOL, "schema_version": SCHEMA_VERSION, "actions": SUPPORTED, "adapter": "character_harness.SimAgentBridge",
                "npcs": sorted(self.brains)}

    def a_reset(self, req) -> Dict[str, Any]:
        seed = req.get("seed", self.default_seed)
        if not isinstance(seed, int) or isinstance(seed, bool):
            raise _BadArgs("seed must be an integer")
        try:
            self.reset(seed, req.get("start") if isinstance(req.get("start"), str) and " " in req.get("start", "") else None)
        except ValueError as e:
            raise _BadArgs(str(e))
        return {"seed": seed, "start": timeutil.fmt(*self._day_minute())}

    def a_observe(self, req) -> Dict[str, Any]:
        return {}

    def a_places(self, req) -> Dict[str, Any]:
        return {"places": [{"id": p, "name": self.world.places[p].get("label", p), "pos": self.world.places[p]["pos"],
                            "area": self.world.places[p].get("area"), "engine_spot": self.world.engine_spot(p)} for p in self.world.place_ids],
                "objects": [{"id": o["id"], "place": o["place"], "engine_object": o.get("engine_object"), "kind": o.get("kind"),
                             "advertises": [a["affordance"] for a in o["advertises"]]} for o in self.world.objects.values()]}

    def a_wait(self, req) -> Dict[str, Any]:
        if "minutes" in req:
            m = req["minutes"]
        elif "seconds" in req:
            m = math.ceil(float(req["seconds"]) * 2.0 / 60.0) if isinstance(req["seconds"], (int, float)) else None
        else:
            raise _BadArgs("wait needs 'minutes' or 'seconds'")
        if not isinstance(m, (int, float)) or isinstance(m, bool) or m <= 0 or m > 3 * 1440:
            raise _BadArgs("wait duration must be > 0 and at most 3 days")
        self._advance(int(math.ceil(m)))
        return {"clock": timeutil.fmt(*self._day_minute())}

    def _resolve(self, target: str) -> str:
        w = self.world
        if target in w.places:
            return target
        for pid in w.place_ids:
            if w.engine_spot(pid) == target:
                return pid
        for o in w.objects.values():
            if target in (o["id"], o.get("engine_object")):
                return o["place"]
        for i, b in self.brains.items():
            if target in (i, b.d["identity"].get("engine_name"), b.d["identity"]["display_name"]):
                return b.current_place()     # Jules may walk to an NPC; the NPC never walks to Jules
        raise _BadArgs(f"unknown target {target!r}", "unknown_target")

    def a_go_to(self, req) -> Dict[str, Any]:
        t = req.get("target")
        if not isinstance(t, str) or not t:
            raise _BadArgs("go_to needs a string 'target'")
        gait = req.get("gait", "jog")
        if gait not in GAITS:
            raise _BadArgs(f"gait must be one of {sorted(GAITS)}")
        pid = self._resolve(t)
        a, b = self.world.places[self.jules_place]["pos"], self.world.places[pid]["pos"]
        dist = math.hypot(a[0] - b[0], a[1] - b[1])
        minutes = max(1, int(math.ceil(dist / GAITS[gait] / 60.0))) if pid != self.jules_place else 0
        self.gait = gait
        if minutes:
            self._advance(minutes)
        self.jules_place = pid
        return {"arrived": pid, "distance_m": round(dist, 1), "minutes": minutes}

    def a_talk(self, req) -> Dict[str, Any]:
        i = req.get("id")
        if not isinstance(i, str) or not i:
            raise _BadArgs("talk needs a person 'id'")
        near = {e["id"]: e for e in self._nearby() if e["kind"] == "person"}
        key = next((k for k in near if i == k or i == near[k]["name"]), None)
        if key is None:
            raise _BadArgs(f"{i!r} is not nearby", "not_nearby")
        if near[key]["distance"] > TALK_M:
            raise _BadArgs(f"{i!r} is {near[key]['distance']} m away (talk range {TALK_M} m)", "too_far")
        nid = next(n for n, b in self.brains.items() if (b.d["identity"].get("engine_name") or n) == key)
        b = self.brains[nid]
        ctx = {"name": b.d["identity"]["display_name"], "place": self.world.places[b.location].get("label", b.location), "time": timeutil.fmt_hhmm(self._day_minute()[1])}
        res = self.backend.line(LineRequest(b.d, "player_present", ctx, [], None), self.talk_rng)
        text = res.text if res else "..."
        self.dialogue = {"speaker": key, "line": text}
        self.events.append(["say", text])
        return {"talked_to": key, "line": text}

    a_interact = a_talk

    def a_quit(self, req) -> Dict[str, Any]:
        self.closed = True
        return {}


class _BadArgs(Exception):
    def __init__(self, msg: str, code: str = "bad_args"):
        super().__init__(msg)
        self.code = code


# ---------------------------------------------------------------- transports + client
class InProcessTransport:
    def __init__(self, adapter: SimAgentBridge):
        self.adapter = adapter

    def send(self, line: str) -> str:
        return self.adapter.handle_line(line)

    def close(self) -> None:
        pass


class TcpTransport:
    """Newline-delimited JSON over TCP, exactly like the real bridge (127.0.0.1 only)."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8765, timeout: float = 120.0):
        self.sock = socket.create_connection((host, port), timeout=timeout)
        self.buf = b""

    def send(self, line: str) -> str:
        self.sock.sendall(line.encode("utf-8") + b"\n")
        while b"\n" not in self.buf:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("bridge closed the connection")
            self.buf += chunk
        out, self.buf = self.buf.split(b"\n", 1)
        return out.decode("utf-8")

    def close(self) -> None:
        try:
            self.sock.close()
        except OSError:
            pass


class BridgeClient:
    def __init__(self, transport):
        self.t = transport
        self._id = 0

    def request(self, action: str, strict: bool = True, **args) -> Dict[str, Any]:
        self._id += 1
        reply = json.loads(self.t.send(json.dumps({"action": action, "id": self._id, **args})))
        if strict and not reply.get("ok"):
            raise BridgeError(reply)
        return reply

    def raw(self, line: str) -> Dict[str, Any]:
        return json.loads(self.t.send(line))

    def hello(self): return self.request("hello")
    def reset(self, seed: int = 0, **kw): return self.request("reset", seed=seed, **kw)
    def observe(self): return self.request("observe")
    def places(self): return self.request("places")
    def wait(self, minutes: float): return self.request("wait", minutes=minutes)
    def go_to(self, target: str, gait: str = "jog"): return self.request("go_to", target=target, gait=gait)
    def talk(self, id: str): return self.request("talk", id=id)

    def wait_until(self, dtime: str) -> Dict[str, Any]:
        """Wait (game clock) until 'D<day> HH:MM'; error if that time already passed."""
        d, m = timeutil.parse_dtime(dtime)
        cur = self.observe()["obs"]
        now = (cur["day"] - 1) * 1440 + cur["minute"]
        want = (d - 1) * 1440 + m
        if want < now:
            raise ValueError(f"{dtime} is in the past (clock is D{cur['day']} {cur['clock']})")
        return self.wait(want - now) if want > now else self.observe()

    def close(self): self.t.close()


class _Handler(socketserver.StreamRequestHandler):
    def handle(self):
        adapter: SimAgentBridge = self.server.adapter      # type: ignore[attr-defined]
        for raw in self.rfile:
            line = raw.decode("utf-8").strip()
            if not line:
                continue
            self.wfile.write((adapter.handle_line(line) + "\n").encode("utf-8"))
            self.wfile.flush()
            if adapter.closed:
                break


class _Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def serve_tcp(adapter: SimAgentBridge, port: int = 0, host: str = "127.0.0.1"):
    """Start the adapter on 127.0.0.1:port in a background thread. Returns (server, port); call server.shutdown()."""
    if host != "127.0.0.1":
        raise ValueError("the bridge only listens on 127.0.0.1")
    srv = _Server((host, port), _Handler)
    srv.adapter = adapter          # type: ignore[attr-defined]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]
