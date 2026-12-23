"""A tiny stand-in for the game's AgentBridge that speaks ``wbt-agent/1`` over a real TCP socket (127.0.0.1).

Used by the pytest suite (framing, disconnects, busy, garbage replies, frames) and by ``playtest run --fake-bridge`` for
CI and for trying the tool with no Godot installed. It is NOT the game: positions are simplistic and instant.
Fault injection: ``drop_after`` (close after N requests without replying), ``garbage_at`` (non-JSON reply at request N),
``hang_at`` (never reply to request N), ``error_at`` (ok:false internal at request N).
"""
from __future__ import annotations

import json
import math
import socketserver
import struct
import tempfile
import threading
import time
import zlib
from pathlib import Path
from typing import Any, Dict, List, Optional

PROTOCOL = "wbt-agent/1"
PLACES = {"apt": ("Apartment", 0.0, 0.0), "cafe_row": ("Cafe Row", 20.0, 5.0), "quad": ("The Quad", 35.0, -15.0), "lab": ("Dive Lab", -25.0, 18.0)}
OBJECTS = {
    "pc_1": {"name": "Desk PC", "kind": "object", "pos": (3.0, -2.0), "verbs": ["use", "interact"]},
    "bench_1": {"name": "Bench", "kind": "object", "pos": (21.0, 7.0), "verbs": ["sit", "interact"]},
    "npc_dez": {"name": "Dez", "kind": "person", "pos": (22.0, 4.0), "verbs": ["talk"]},
    "npc_mara": {"name": "Mara", "kind": "person", "pos": (34.0, -14.0), "verbs": ["talk"]},
}
HIGH = ["go_to", "interact", "talk", "choose", "board_on", "board_off", "skate_trick", "attack", "parry", "dodge", "wait", "sleep"]


def tiny_png(w: int = 8, h: int = 8, rgb=(40, 90, 160)) -> bytes:
    def chunk(t: bytes, d: bytes) -> bytes:
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(rgb) * w for _ in range(h))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")


class FakeTown:
    def __init__(self, bounds=(-60.0, -60.0, 60.0, 60.0), start=(0.0, 0.0), png_dir: Optional[str] = None, **faults: int):
        self.bounds, self.start = tuple(bounds), tuple(start)
        self.png_dir = png_dir
        self.faults = faults
        self.requests: List[Dict[str, Any]] = []
        self.n = 0
        self.closed = False
        self.reset(0)

    def reset(self, seed: int) -> None:
        self.seed = seed
        self.x, self.z = self.start
        self.yaw = 0.0
        self.minute = 7 * 60 + 30
        self.menu: Optional[Dict[str, Any]] = None
        self.dialogue: Optional[Dict[str, str]] = None
        self.done_set: set = set()
        self.events: List[Any] = []
        self.step = 0

    # ------------------------------------------------------------------ geometry / obs
    def _place_at(self) -> str:
        best, bd = "apt", 1e9
        for k, (_, px, pz) in PLACES.items():
            d = math.hypot(self.x - px, self.z - pz)
            if d < bd:
                best, bd = k, d
        return best

    def _target_xz(self, tid: str):
        if tid == "objective":
            tid = self._objective()["target_id"]
            if not tid:
                return None
        if tid in PLACES:
            return PLACES[tid][1], PLACES[tid][2]
        if tid in OBJECTS:
            return OBJECTS[tid]["pos"]
        return None

    def _objective(self) -> Dict[str, Any]:
        if "pc_1" not in self.done_set:
            tid, title = "pc_1", "Check your mail on the desk PC"
        elif "npc_dez" not in self.done_set:
            tid, title = "npc_dez", "Say hi to Dez at Cafe Row"
        else:
            return {"title": "All done", "step": "done", "target_id": None}
        t = self._target_xz(tid)
        return {"title": title, "step": tid, "target_id": tid, "target_dist": round(math.hypot(self.x - t[0], self.z - t[1]), 2)}

    def obs(self) -> Dict[str, Any]:
        near = []
        for oid, o in OBJECTS.items():
            d = math.hypot(self.x - o["pos"][0], self.z - o["pos"][1])
            if d <= 15:
                near.append({"id": oid, "name": o["name"], "kind": o["kind"], "distance": round(d, 2), "bearing_deg": 0.0,
                             "pos": [o["pos"][0], 0.0, o["pos"][1]], "verbs": o["verbs"]})
        near.sort(key=lambda e: e["distance"])
        focus = {"id": near[0]["id"], "hint": "[E]"} if near and near[0]["distance"] <= 2.5 else None
        pl = self._place_at()
        return {"schema_version": 1, "step": self.step, "sim_s": 0.0, "day": 1, "clock": "%02d:%02d" % divmod(int(self.minute) % 1440, 60),
                "minute": self.minute, "clock_on": True, "place": pl, "area": PLACES[pl][0],
                "jules": {"pos": [round(self.x, 2), 0.0, round(self.z, 2)], "yaw": round(self.yaw, 3), "gait": "jog", "board": False, "seated": False, "holding": None},
                "needs": None, "meters": {}, "money": 20, "credits": 0, "license": None, "objective": self._objective(), "focus": focus,
                "nearby": near[:24], "dialogue": self.dialogue, "menu": self.menu, "toast": "", "events": self.events,
                "done": len(self.done_set) >= 2, "view": "zero_person", "perceived": []}

    # ------------------------------------------------------------------ protocol
    def _err(self, rid, code: str, msg: str) -> Dict[str, Any]:
        return {"id": rid, "step": self.step, "ok": False, "error": {"code": code, "message": msg}, "obs": self.obs(), "sim_s": 0.0}

    def _move(self, nx: float, nz: float) -> None:
        b = self.bounds
        self.x, self.z = min(max(nx, b[0]), b[2]), min(max(nz, b[1]), b[3])

    def handle(self, req: Any) -> Dict[str, Any]:
        self.n += 1
        self.requests.append(req if isinstance(req, dict) else {"raw": str(req)[:100]})
        if not isinstance(req, dict) or "action" not in req:
            return self._err(None, "bad_request", "Send one JSON object per line with an 'action' field.")
        rid, act = req.get("id"), str(req["action"])
        self.events = []
        prev_dialogue = self.dialogue
        if act != "observe":
            self.dialogue = None
        if self.faults.get("error_at") == self.n:
            return self._err(rid, "internal", "injected fault")
        res: Dict[str, Any] = {}
        if act == "hello":
            res = {"protocol": PROTOCOL, "schema_version": 1, "port": 0, "fast": True, "headless": True, "log": "",
                   "session": ["hello", "reset", "observe", "places", "char", "quit"], "high": HIGH, "low": ["low"]}
        elif act == "reset":
            self.reset(int(req.get("seed", 0)))
            res = {"seed": self.seed, "start": req.get("start", "day1"), "protocol": PROTOCOL}
        elif act == "observe":
            pass
        elif act == "places":
            res = {"places": [{"id": k, "name": v[0], "pos": [v[1], 0.0, v[2]]} for k, v in PLACES.items()]}
        elif act == "quit":
            self.closed = True
            res = {"bye": True}
        elif act == "go_to":
            if self.menu:
                return self._err(rid, "busy", "a menu is open: use choose {index}")
            t = self._target_xz(str(req.get("target", "")))
            if t is None:
                return self._err(rid, "unknown_target", "No object or place '%s'." % req.get("target"))
            d = math.hypot(t[0] - self.x, t[1] - self.z)
            if d > 1.5:
                k = (d - 1.2) / d
                self._move(self.x + (t[0] - self.x) * k, self.z + (t[1] - self.z) * k)
            self.minute += d / 3.2 / 60 * 2
            res = {"arrived": True, "distance": round(d, 2)}
        elif act in ("interact", "talk"):
            oid = str(req.get("id", ""))
            if oid not in OBJECTS:
                return self._err(rid, "unknown_id", "No object '%s' here." % oid)
            o = OBJECTS[oid]
            d = math.hypot(self.x - o["pos"][0], self.z - o["pos"][1])
            if d > 2.5:
                return self._err(rid, "too_far", "'%s' is %.1f m away: go_to it first." % (oid, d))
            if act == "talk" and o["kind"] != "person":
                return self._err(rid, "not_a_person", "'%s' isn't someone to talk to; use interact." % oid)
            self.done_set.add(oid)
            if o["kind"] == "person" and prev_dialogue and prev_dialogue["speaker"] == o["name"].upper():
                pass                                   # pressing [E] on a line advances/closes it
            elif o["kind"] == "person":
                self.dialogue = {"speaker": o["name"].upper(), "line": "Hey Jules, nice to see you."}
                self.events.append(["say", "%s: Hey Jules, nice to see you." % o["name"].upper()])
            else:
                self.menu = {"title": o["name"], "choices": [{"index": 0, "text": "Check mail"}, {"index": 1, "text": "Close"}]}
            res = {"used": oid}
        elif act == "choose":
            if not self.menu:
                return self._err(rid, "no_menu", "No menu is open.")
            i = req.get("index")
            if not isinstance(i, int) or not 0 <= i < len(self.menu["choices"]):
                return self._err(rid, "bad_index", "index out of range")
            self.menu = None
            res = {"chose": i}
        elif act == "wait":
            m = float(req.get("minutes", req.get("seconds", 0) / 2.0))
            self.minute += m
            res = {"waited_min": m}
        elif act == "low":
            mv = req.get("move") or [0, 0]
            lk = req.get("look") or [0, 0]
            self.yaw += float(lk[0])
            fr = int(req.get("frames", 6))
            sp = 5.5 if (req.get("buttons") or {}).get("sprint") else 3.2
            dist = -float(mv[1]) * sp * fr / 60.0
            self._move(self.x + math.sin(self.yaw) * dist, self.z - math.cos(self.yaw) * dist)
            res = {"frames": fr}
        elif act in ("board_on", "board_off", "skate_trick"):
            return self._err(rid, "no_board", "Jules isn't carrying the board.")
        elif act in ("attack", "parry", "dodge"):
            return self._err(rid, "not_available", "%s works inside Lampwell Threshold." % act)
        elif act == "sleep":
            return self._err(rid, "not_at_bed", "Jules has to be at the bed.")
        elif act in ("profile", "char"):
            return self._err(rid, "not_ready" if act == "profile" else "no_character", "not available in the fake bridge")
        else:
            return self._err(rid, "unknown_action", "Unknown action '%s'." % act)
        out = {"id": rid, "step": self.step, "ok": True, "result": res, "obs": self.obs(), "sim_s": 0.0}
        if req.get("screenshot") or req.get("views"):
            self._frames(req, out)
        if rid is None:
            out.pop("id")
        out["obs_hash"] = "%08x" % (zlib.crc32(json.dumps(out["obs"], sort_keys=True).encode()) & 0xFFFFFFFF)
        out["reward_hints"] = {}
        self.step += 1
        return out

    def _frames(self, req: Dict[str, Any], out: Dict[str, Any]) -> None:
        if not self.png_dir:
            out["obs"]["screenshot_path"] = ""
            if req.get("views"):
                out["obs"]["views"] = {**{v: None for v in req["views"]}, "_unavailable": "headless (--agent-fast): no renderer, views are off"}
            return
        d = Path(self.png_dir)
        d.mkdir(parents=True, exist_ok=True)
        p = d / ("s%05d.png" % self.step)
        p.write_bytes(tiny_png(rgb=(30 + self.step * 9 % 200, 90, 160)))
        if req.get("screenshot"):
            out["obs"]["screenshot_path"] = str(p)
        if req.get("views"):
            out["obs"]["views"] = {}
            for v in req["views"]:
                q = d / ("s%05d_%s.png" % (self.step, v))
                q.write_bytes(tiny_png(rgb=(200, 60 + self.step * 7 % 150, 80)))
                out["obs"]["views"][v] = str(q)


class _Handler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        srv: "FakeBridgeServer" = self.server        # type: ignore[assignment]
        with srv.lock:
            if srv.active:
                self.wfile.write(b'{"ok":false,"error":{"code":"busy","message":"one client at a time"}}\n')
                return
            srv.active = True
        try:
            town = srv.town
            while True:
                line = self.rfile.readline()
                if not line:
                    return
                text = line.decode("utf-8", "replace").strip()
                if not text:
                    continue
                n_next = town.n + 1
                f = town.faults
                if f.get("drop_after") is not None and n_next > f["drop_after"]:
                    return
                if f.get("hang_at") == n_next:
                    town.n += 1
                    time.sleep(srv.hang_s)
                    return
                if f.get("garbage_at") == n_next:
                    town.n += 1
                    self.wfile.write(b"this is not json\n")
                    continue
                try:
                    req = json.loads(text)
                except ValueError:
                    town.n += 1
                    self.wfile.write(json.dumps(town._err(None, "bad_request", "Send one JSON object per line with an 'action' field.")).encode() + b"\n")
                    continue
                rep = town.handle(req)
                self.wfile.write(json.dumps(rep, separators=(",", ":")).encode() + b"\n")
                self.wfile.flush()
                if town.closed:
                    return
        finally:
            with srv.lock:
                srv.active = False


class FakeBridgeServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, town: Optional[FakeTown] = None, port: int = 0, hang_s: float = 5.0):
        super().__init__(("127.0.0.1", port), _Handler)
        self.town = town or FakeTown()
        self.lock = threading.Lock()
        self.active = False
        self.hang_s = hang_s

    @property
    def port(self) -> int:
        return self.server_address[1]

    def start(self) -> "FakeBridgeServer":
        threading.Thread(target=self.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        return self

    def stop(self) -> None:
        self.shutdown()
        self.server_close()


def main() -> int:
    import argparse
    ap = argparse.ArgumentParser(description="serve the fake wbt-agent/1 bridge on 127.0.0.1")
    ap.add_argument("--port", type=int, default=0)
    a = ap.parse_args()
    s = FakeBridgeServer(FakeTown(png_dir=tempfile.mkdtemp(prefix="fakebridge_")), a.port).start()
    print("AGENT_BRIDGE_READY port=%d (fake)" % s.port, flush=True)
    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        s.stop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
