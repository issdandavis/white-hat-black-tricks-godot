"""Pure-Python mock of the game's LAN session (`whbt-lan/1`, godot_slice/scripts/lan_multiplayer.gd, documented in
godot_slice/docs/lan_multiplayer_status.md) plus a wbt-agent/1 AgentBridge per process, so the launcher, the harness
and CI run without Godot. Same CLI flags and same bridge shapes as the game:

  python3 -m lan_multiplayer.mock_lan -- --agent-bridge --agent-port=8765 --lan-host=7777 --bot-name=host
  python3 -m lan_multiplayer.mock_lan -- --agent-bridge --agent-port=8766 --lan-join=127.0.0.1:7777 --bot-name=codet
        [--lan-port=<p>] [--bot-color=#rrggbb]   (mock only: --session-dir=<dir> --lan-connect-timeout=<s>)

Bridge: hello, reset, observe, quit, low {move, look, frames}, lan_status {records?}, the 7 build_* actions
(place/remove/undo/save go to the host; host assigns p0001…, tags by = agent:<bot>, per-peer undo, any peer may
remove, build_save is written once by the host). obs.lan = {protocol, role, state, connected, peer_id, bot_name,
color, host, port, peer_count, peers:[{id, name, color, pos, yaw, anim, me, host}], avatars, build, last_error, stats}.
Mock-only extras (not in the game yet; spec.md "proposed"): peer_spawn / peer_cmd / peer_despawn on the host
(server-driven virtual bots).
Wire (mock stand-in for the ENet RPCs, JSON lines over TCP, field "t"): hello, roster, xf, req, result, op,
want_snapshot, snapshot — same payloads as the game's _rpc_* functions.
Exit: 0 quit/SIGTERM, 2 bad args, 3 cannot listen / cannot reach the host.
MIT License - original code for White Hat, Black Tricks.
"""
import colorsys
import json
import math
import os
import signal
import socket
import socketserver
import sys
import threading
import time

from . import proto as P

PROTOCOL = "whbt-lan/1"
DEFAULT_PORT = 7777
MAX_CLIENTS = 16
ANIMS = ("idle", "walk", "run", "jump", "skate", "build")
RESULT_TIMEOUT_S = 5.0
HEARTBEAT_S = 1.0
SPEED = 3.3


def arg(args, name, default=None):
    for i, a in enumerate(args):
        if a == name:
            if i + 1 < len(args) and not args[i + 1].startswith("--"):
                return args[i + 1]
            return ""
        if a.startswith(name + "="):
            return a[len(name) + 1:]
    return default


def slug(s):
    out = "".join(ch if ("a" <= ch <= "z") or ("0" <= ch <= "9") or ch in "_-" else "_" for ch in s.strip().lower())
    return out[:24]


def color_for(name):
    """FNV-1a of the slug -> HSV(h, 0.62, 0.95), like LanMultiplayer.color_for (deterministic, no RNG)."""
    h = 2166136261
    for b in name.encode():
        h = ((h ^ b) * 16777619) & 0xFFFFFFFF
    r, g, b = colorsys.hsv_to_rgb((h % 360) / 360.0, 0.62, 0.95)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def valid_color(c):
    return isinstance(c, str) and len(c) == 7 and c[0] == "#" and all(x in "0123456789abcdefABCDEF" for x in c[1:])


def send_line(sock, lock, msg):
    data = (json.dumps(msg, separators=(",", ":")) + "\n").encode()
    with lock:
        sock.sendall(data)


def read_lines(sock):
    buf = b""
    while True:
        try:
            chunk = sock.recv(65536)
        except OSError:
            return
        if not chunk:
            return
        buf += chunk
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            if line.strip():
                try:
                    yield json.loads(line)
                except ValueError:
                    continue


def ok(result):
    return {"ok": True, "result": result}


def err(code, message):
    return {"ok": False, "error": {"code": code, "message": message}}


def piece_def(key):
    """'wall' / 'structures/wall' / 'crate' / 'props/crate' -> (category, id, def) or None."""
    cat, _, pid = key.rpartition("/")
    for c, table in (("structures", P.STRUCTURES), ("props", P.PROPS)):
        if (not cat or cat == c) and pid in table:
            return c, pid, table[pid]
    return None


def make_record(pid, category, piece, d, pos, rot, by):
    rec = {"id": pid, "category": category, "piece": piece, "pos": [round(float(v), 4) for v in pos],
           "rot_y": round(float(rot) % 360.0, 3), "footprint": list(d["footprint"]), "height": d["height"],
           "solid": True, "by": by, "t_ms": int(time.monotonic() * 1000)}
    if category == "structures":
        rec["wb_asset"] = d["wb_asset"]
    else:
        rec.update(catalog_id=piece, glb_path="", wb_builtin=d["wb_builtin"], source="primitive")
    return rec


class Avatar:
    def __init__(self, name, color, peer_id=0):
        self.name, self.color, self.peer_id = name, color, peer_id
        self.pos, self.yaw, self.anim, self.build_mode = [0.0, 0.0, 0.0], 0.0, "idle", False

    def entry(self):
        return {"id": self.peer_id, "name": self.name, "color": self.color, "pos": list(self.pos), "yaw": self.yaw,
                "anim": self.anim}


class Session:
    """One process's LanSession (host or client) + its bridge dispatch."""

    def __init__(self, role, name, color, port, host_addr, session_dir):
        self.role = role
        self.host_addr, self.port = host_addr, port
        self.me = Avatar(name, color)
        self.color_given = color is not None
        self.session_dir = session_dir
        self.lock = threading.RLock()
        self.state, self.connected, self.last_error = "idle", False, ""
        self.peers = {}                     # id -> entry
        self.pieces, self.order = {}, []    # replicated build (host: authoritative)
        self.stats = {"ops_applied": 0, "ops_requested": 0, "snapshots_in": 0, "snapshots_out": 0, "xf_in": 0,
                      "xf_out": 0}
        self.stop = threading.Event()
        # host
        self.next_n, self.undo, self.conns, self.virtuals, self.next_pid = 1, {}, {}, {}, 2
        # client
        self.sock, self.slock, self.seq, self.results, self.welcomed = None, threading.Lock(), 0, {}, threading.Event()

    def is_host(self):
        return self.role == "host"

    # ------------------------------------------------------------ build state (both sides)
    def _apply_op(self, op):
        self.stats["ops_applied"] += 1
        if op["op"] == "place":
            rec = op["rec"]
            self.pieces[rec["id"]] = rec
            if rec["id"] not in self.order:
                self.order.append(rec["id"])
        elif op["op"] == "remove":
            self.pieces.pop(op["id"], None)
            if op["id"] in self.order:
                self.order.remove(op["id"])

    def snapshot(self):
        return {"schema": P.LIVE_SCHEMA, "build_id": f"lan-{self.me.name}", "slot": "playtest", "author": "player",
                "count": len(self.order), "pieces": [self.pieces[i] for i in self.order], "next_n": self.next_n,
                "grid": {"cell": 4.0, "level": 4.0, "thickness": 0.2, "origin": [0.0, 0.0, 0.0]}}

    def _apply_snapshot(self, snap):
        self.stats["snapshots_in"] += 1
        self.pieces = {p["id"]: p for p in snap.get("pieces", [])}
        self.order = [p["id"] for p in snap.get("pieces", [])]

    # ------------------------------------------------------------ host authority
    def _tag(self, pid, by):
        n = self.peers.get(pid, {}).get("name", f"peer_{pid}")
        if by.startswith("agent"):
            return "agent:" + n
        return "undo" if by == "undo" else "player:" + n

    def host_apply(self, pid, req):
        with self.lock:
            stack = self.undo.setdefault(pid, [])
            op = req.get("op", "")
            if op == "place":
                found = piece_def(str(req.get("key", "")))
                if not found:
                    return {"ok": False, "error": "unknown_piece", "reason": f"no piece '{req.get('key', '')}'"}
                cat, piece, d = found
                try:
                    pos = P.vec3("pos", req.get("pos"))
                except P.LanError as e:
                    return {"ok": False, "error": "bad_request", "reason": e.message}
                rot = float(req.get("rot", 0.0)) % 360.0
                for o in self.pieces.values():
                    if o["piece"] == piece and abs(o["rot_y"] - rot) < 1e-3 and \
                            all(abs(a - b) < 0.01 for a, b in zip(o["pos"], pos)):
                        return {"ok": False, "error": "blocked", "reason": f"overlaps {o['id']}"}
                rid = "p%04d" % self.next_n
                self.next_n += 1
                rec = make_record(rid, cat, piece, d, pos, rot, self._tag(pid, str(req.get("by", "player"))))
                self._apply_op({"op": "place", "rec": rec})
                stack.append({"op": "place", "id": rid})
                self._broadcast({"op": "place", "rec": rec})
                return {"ok": True, "id": rid, "record": rec}
            if op == "remove":
                rid = str(req.get("id", ""))
                if rid not in self.pieces:
                    return {"ok": False, "error": "unknown_id", "reason": f"no piece '{rid}'"}
                tag = self._tag(pid, str(req.get("by", "player")))
                rec = dict(self.pieces[rid])
                self._apply_op({"op": "remove", "id": rid})
                stack.append({"op": "remove", "rec": rec})
                self._broadcast({"op": "remove", "id": rid, "by": tag})
                return {"ok": True, "id": rid, "record": rec, "by": tag}
            if op == "undo":
                while stack:
                    e = stack.pop()
                    if e["op"] == "place":
                        if e["id"] not in self.pieces:
                            continue
                        rec = dict(self.pieces[e["id"]])
                        self._apply_op({"op": "remove", "id": e["id"]})
                        self._broadcast({"op": "remove", "id": e["id"], "by": "undo"})
                        return {"ok": True, "id": e["id"], "record": rec, "undid": "place"}
                    rec = e["rec"]
                    if rec["id"] in self.pieces:
                        continue
                    self._apply_op({"op": "place", "rec": rec})
                    self._broadcast({"op": "place", "rec": rec})
                    return {"ok": True, "id": rec["id"], "record": rec, "undid": "remove"}
                return {"ok": False, "error": "nothing_to_undo", "reason": "nothing of yours to undo"}
            if op == "save":
                path = str(req.get("path") or os.path.join(self.session_dir, "live_builds", "playtest.json"))
                snap = self.snapshot()
                snap.pop("next_n", None)
                snap["saved"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
                P.save_json(path, snap)
                return {"ok": True, "path": path, "abs_path": os.path.abspath(path), "count": snap["count"],
                        "saved_by": "host", "host": self.peers.get(1, {}).get("name", "host")}
            return {"ok": False, "error": "bad_request", "reason": f"unknown op '{op}'"}

    def _broadcast(self, op):
        self._send_all({"t": "op", "op": op})

    def _send_all(self, msg, skip=None):
        with self.lock:
            targets = [(pid, c) for pid, c in self.conns.items() if pid != skip]
        for _, (sock, lk) in targets:
            try:
                send_line(sock, lk, msg)
            except OSError:
                pass

    def _roster(self):
        self._send_all({"t": "roster", "table": {str(k): v for k, v in self.peers.items()}})

    def serve_lan(self, srv):
        srv.settimeout(0.5)
        while not self.stop.is_set():
            try:
                sock, _ = srv.accept()
            except socket.timeout:
                continue
            except OSError:
                return
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            threading.Thread(target=self.client_loop, args=(sock,), daemon=True).start()

    def client_loop(self, sock):
        lk = threading.Lock()
        with self.lock:
            if len(self.conns) >= MAX_CLIENTS:
                sock.close()
                return
            sid = self.next_pid
            self.next_pid += 1
            self.conns[sid] = (sock, lk)
        try:
            for msg in read_lines(sock):
                t = msg.get("t")
                if t == "hello":
                    with self.lock:
                        nm = slug(str(msg.get("name", ""))) or f"peer_{sid}"
                        used = {e["name"] for i, e in self.peers.items() if i != sid}
                        base, k = nm, 2
                        while nm in used:
                            nm, k = f"{base}_{k}", k + 1
                        col = msg.get("color") if valid_color(msg.get("color")) else color_for(nm)
                        self.peers[sid] = {"id": sid, "name": nm, "color": col, "pos": [0.0, 0.0, 0.0], "yaw": 0.0,
                                           "anim": "idle"}
                        self.undo.setdefault(sid, [])
                        snap = self.snapshot()
                    print(f"LAN_HELLO id={sid} name={nm}", flush=True)
                    send_line(sock, lk, {"t": "welcome", "peer_id": sid})
                    self._roster()
                    self.stats["snapshots_out"] += 1
                    send_line(sock, lk, {"t": "snapshot", "snap": snap})
                elif t == "xf":
                    with self.lock:
                        if sid not in self.peers:
                            continue
                        self.stats["xf_in"] += 1
                        e = self.peers[sid]
                        e["pos"] = [round(float(v), 3) for v in msg["pos"]]
                        e["yaw"] = round(float(msg["yaw"]), 3)
                        e["anim"] = msg.get("anim") if msg.get("anim") in ANIMS else "idle"
                    self._send_all({"t": "xf", "id": sid, "pos": e["pos"], "yaw": e["yaw"], "anim": e["anim"]},
                                   skip=sid)
                elif t == "req":
                    res = self.host_apply(sid, msg.get("req") or {})
                    send_line(sock, lk, {"t": "result", "seq": msg.get("seq"), "res": res})
                elif t == "want_snapshot":
                    with self.lock:
                        snap = self.snapshot()
                    send_line(sock, lk, {"t": "snapshot", "snap": snap})
        finally:
            with self.lock:
                self.conns.pop(sid, None)
                self.peers.pop(sid, None)
            print(f"LAN_PEER_LEFT id={sid}", flush=True)
            self._roster()
            try:
                sock.close()
            except OSError:
                pass

    # ------------------------------------------------------------ client side
    def join(self, timeout=10.0):
        deadline = time.time() + timeout
        print(f"LAN_JOINING {self.host_addr}:{self.port}", flush=True)
        while True:
            try:
                self.sock = socket.create_connection((self.host_addr, self.port), timeout=2.0)
                break
            except OSError:
                if time.time() > deadline:
                    self.state, self.last_error = "failed", f"could not reach {self.host_addr}:{self.port}"
                    return False
                time.sleep(0.2)
        self.sock.settimeout(None)
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        threading.Thread(target=self.reader, daemon=True).start()
        send_line(self.sock, self.slock, {"t": "hello", "proto": PROTOCOL, "name": self.me.name,
                                          "color": self.me.color if self.color_given else ""})
        return self.welcomed.wait(timeout)

    def reader(self):
        for msg in read_lines(self.sock):
            t = msg.get("t")
            with self.lock:
                if t == "welcome":
                    self.me.peer_id = msg["peer_id"]
                    self.connected, self.state = True, "connected"
                elif t == "roster":
                    keep = {}
                    for k, e in msg["table"].items():
                        k = int(k)
                        if k in self.peers and k != 1:
                            e = dict(e, pos=self.peers[k]["pos"], yaw=self.peers[k]["yaw"], anim=self.peers[k]["anim"])
                        keep[k] = e
                    if self.me.peer_id in keep:
                        self.me.name = keep[self.me.peer_id]["name"]
                        self.me.color = keep[self.me.peer_id]["color"]
                    self.peers = keep
                elif t == "xf":
                    if msg["id"] in self.peers:
                        self.stats["xf_in"] += 1
                        self.peers[msg["id"]].update(pos=msg["pos"], yaw=msg["yaw"], anim=msg["anim"])
                elif t == "op":
                    self._apply_op(msg["op"])
                elif t == "snapshot":
                    self._apply_snapshot(msg["snap"])
                elif t == "result":
                    self.results[msg["seq"]] = msg["res"]
            if t == "welcome":
                print(f"LAN_CONNECTED id={self.me.peer_id} name={self.me.name}", flush=True)
                self.send_xf()
            elif t == "snapshot":
                print(f"LAN_SNAPSHOT pieces={len(self.order)}", flush=True)
                self.welcomed.set()
        with self.lock:
            self.connected, self.state, self.last_error = False, "disconnected", "host closed the session"
            for k in [k for k in self.peers if k != self.me.peer_id]:
                self.peers.pop(k)
        print("LAN_HOST_GONE", flush=True)

    def send_xf(self, av=None):
        av = av or self.me
        with self.lock:
            e = {"pos": [round(v, 3) for v in av.pos], "yaw": round(av.yaw, 3), "anim": av.anim}
            if av.peer_id in self.peers:
                self.peers[av.peer_id].update(e)
        self.stats["xf_out"] += 1
        if self.is_host():
            self._send_all(dict(e, t="xf", id=av.peer_id))
        elif self.sock is not None:
            try:
                send_line(self.sock, self.slock, dict(e, t="xf"))
            except OSError:
                pass

    def request(self, req, pid=None):
        """place/remove/undo/save: host applies directly, a client asks the host and waits for the result."""
        self.stats["ops_requested"] += 1
        if self.is_host():
            return self.host_apply(pid or 1, req), None
        if not self.connected:
            return {"ok": False, "error": "lan_timeout", "reason": "not connected to the host"}, None
        with self.lock:
            self.seq += 1
            seq = self.seq
        send_line(self.sock, self.slock, {"t": "req", "seq": seq, "req": req})
        t0 = time.time()
        while time.time() - t0 < RESULT_TIMEOUT_S:
            with self.lock:
                if seq in self.results:
                    return self.results.pop(seq), seq
            time.sleep(0.005)
        return {"ok": False, "error": "lan_timeout", "reason": f"no answer from the host in {RESULT_TIMEOUT_S} s"}, seq

    def heartbeat(self):
        while not self.stop.wait(HEARTBEAT_S):
            if self.connected:
                self.send_xf()
                for v in list(self.virtuals.values()):
                    self.send_xf(v)

    # ------------------------------------------------------------ observation (obs.lan / lan_status)
    def lan_obs(self, me=None, records=False):
        me = me or self.me
        with self.lock:
            ids = sorted(self.peers)
            peers = [dict(self.peers[i], me=i == me.peer_id, host=i == 1) for i in ids]
            out = {"protocol": PROTOCOL, "role": self.role if me is self.me else "server-bot", "state": self.state,
                   "connected": self.connected, "peer_id": me.peer_id, "bot_name": me.name, "color": me.color,
                   "host": self.host_addr, "port": self.port, "peer_count": len(peers), "peers": peers,
                   "avatars": max(0, len(peers) - 1),
                   "build": {"pieces": len(self.order), "ids": list(self.order), "authority": "host"},
                   "last_error": self.last_error, "stats": dict(self.stats)}
            if records:
                out["build"]["records"] = [dict(self.pieces[i]) for i in self.order]
        return out

    def obs(self, me=None):
        me = me or self.me
        return {"jules": {"pos": [round(v, 3) for v in me.pos], "yaw": round(me.yaw, 3), "gait": me.anim},
                "lan": self.lan_obs(me)}

    # ------------------------------------------------------------ bridge
    def dispatch(self, req, me=None):
        me = me or self.me
        act = str(req.get("action", ""))
        by = "agent:" + str(req.get("by", me.name))
        pid = me.peer_id
        if act == "hello":
            return ok({"protocol": "wbt-agent/1", "game": "White Hat, Black Tricks (whbt-lan/1 mock)", "mock": True})
        if act in ("observe", "reset"):
            return ok({})
        if act == "lan_status":
            return ok(self.lan_obs(me, bool(req.get("records", False))))
        if act == "low":
            mv, lk = req.get("move") or [0.0, 0.0], req.get("look") or [0.0, 0.0]
            frames = req.get("frames", 1)
            if not (isinstance(mv, list) and len(mv) == 2 and isinstance(lk, list) and len(lk) == 2) or \
                    isinstance(frames, bool) or not isinstance(frames, int) or not 1 <= frames <= 6000:
                return err("bad_request", "low wants move [x, y], look [x, y], frames 1..6000")
            dt = frames / 60.0
            with self.lock:
                me.yaw = round((me.yaw - float(lk[0]) * 2.0 * dt + math.pi) % (2 * math.pi) - math.pi, 3)
                fx, fz = math.sin(me.yaw), math.cos(me.yaw)
                d = SPEED * dt
                me.pos = [round(me.pos[0] + (-fx * -float(mv[1]) + fz * float(mv[0])) * d, 3), me.pos[1],
                          round(me.pos[2] + (-fz * -float(mv[1]) - fx * float(mv[0])) * d, 3)]
                me.anim = "build" if me.build_mode else ("run" if mv != [0.0, 0.0] else "idle")
            self.send_xf(me)
            with self.lock:
                me.anim = "build" if me.build_mode else "idle"
            return ok({"frames": frames})
        if act == "wait":
            time.sleep(min(5.0, float(req.get("seconds", 0.1) or 0.1)))
            return ok({})
        if act == "build_mode":
            with self.lock:
                me.build_mode = bool(req.get("on", not me.build_mode))
                me.anim = "build" if me.build_mode else "idle"
            self.send_xf(me)
            return ok({"active": me.build_mode})
        if act == "build_list_pieces":
            return ok({"structures": [dict(v, id=k) for k, v in P.STRUCTURES.items()],
                       "props": [dict(v, id=k) for k, v in P.PROPS.items()],
                       "grid": {"cell": 4.0, "level": 4.0, "thickness": 0.2}, "reach": [2.5, 18.0]})
        if act == "build_status":
            with self.lock:
                return ok({"active": me.build_mode, "count": len(self.order), "lan_pieces": len(self.order)})
        if act in ("build_place", "build_remove", "build_undo", "build_save"):
            if act == "build_place":
                piece = str(req.get("piece", ""))
                if not piece:
                    return err("bad_request", "build_place needs \"piece\" (see build_list_pieces).")
                if "cell" in req:
                    c = req["cell"]
                    if not isinstance(c, list) or len(c) != 2:
                        return err("bad_request", "cell must be [i, k].")
                    pos = [int(c[0]) * 4.0 + 2.0, float(req.get("level", 0)) * 4.0, int(c[1]) * 4.0 + 2.0]
                elif "pos" in req:
                    pos = req["pos"]
                    if not isinstance(pos, list) or len(pos) != 3:
                        return err("bad_request", "pos must be [x, y, z].")
                else:
                    return err("bad_request", "build_place needs \"pos\": [x, y, z] or \"cell\": [i, k].")
                body = {"op": "place", "key": piece, "pos": pos, "rot": float(req.get("rot", 0.0)), "by": by}
            elif act == "build_remove":
                if req.get("aim"):
                    return err("bad_request", "aim removal needs a camera in the mock; send {\"id\": \"p0001\"}")
                body = {"op": "remove", "id": str(req.get("id", "")), "by": by}
            elif act == "build_undo":
                body = {"op": "undo"}
            else:
                path = req.get("path") or (os.path.join(self.session_dir, "live_builds", f"{req['slot']}.json")
                                           if req.get("slot") else "")
                body = {"op": "save", "path": path}
            res, seq = self.request(body, pid)
            if not res.get("ok"):
                out = err(res.get("error", "failed"), res.get("reason", res.get("error", "failed")))
                if seq is not None:
                    out["error"]["lan"] = {"authority": "host", "req": seq}
                return out
            r = {k: v for k, v in res.items() if k != "ok"}
            if seq is not None:
                r["lan"] = {"authority": "host", "req": seq}
                time.sleep(0.01)  # let the broadcast op land locally too (the game waits one frame)
            r["lan_pieces"] = len(self.order)
            return ok(r)
        if act in ("peer_spawn", "peer_cmd", "peer_despawn"):
            return self.virtual(act, req)
        if act == "quit":
            self.stop.set()
            return ok({"bye": True})
        return err("unknown_action", f"Unknown action '{act}'.")

    def virtual(self, act, req):
        """Mock-only extension (spec.md 'proposed'): server-driven virtual bots inside the host."""
        if not self.is_host():
            return err("not_host", "peer_spawn/peer_cmd/peer_despawn run on the host")
        name = slug(str(req.get("bot_name", "")))
        if not name:
            return err("bad_request", "bot_name required")
        if act == "peer_spawn":
            with self.lock:
                if name in {e["name"] for e in self.peers.values()}:
                    return err("name_taken", f"{name} is already in the session")
                av = Avatar(name, color_for(name), self.next_pid)
                self.next_pid += 1
                self.virtuals[name] = av
                self.peers[av.peer_id] = av.entry()
                self.undo.setdefault(av.peer_id, [])
            self._roster()
            return ok({"peer_id": av.peer_id, "bot_name": name})
        av = self.virtuals.get(name)
        if av is None:
            return err("no_such_peer", f"no virtual peer {name!r}; peer_spawn it first")
        if act == "peer_despawn":
            with self.lock:
                self.virtuals.pop(name, None)
                self.peers.pop(av.peer_id, None)
            self._roster()
            return ok({"bot_name": name})
        inner = req.get("req")
        if not isinstance(inner, dict) or inner.get("action") in (None, "peer_spawn", "peer_cmd", "peer_despawn",
                                                                  "quit"):
            return err("bad_request", "peer_cmd needs \"req\": {\"action\": …} (not peer_* / quit)")
        r = self.dispatch(inner, me=av)
        r["obs"] = self.obs(av)
        return r


class BridgeServer(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


def make_handler(node):
    class H(socketserver.StreamRequestHandler):
        def handle(self):
            for raw in self.rfile:
                line = raw.decode("utf-8", "replace").strip()
                if not line:
                    continue
                try:
                    req = json.loads(line)
                    if not isinstance(req, dict) or "action" not in req:
                        raise ValueError
                except ValueError:
                    res, req = err("bad_request", "Send one JSON object per line with an 'action' field."), {}
                else:
                    try:
                        res = node.dispatch(req)
                    except (ValueError, TypeError, KeyError) as e:
                        res = err("bad_request", str(e))
                out = dict(res)
                if "id" in req:
                    out["id"] = req["id"]
                out.setdefault("obs", node.obs())
                self.wfile.write((json.dumps(out) + "\n").encode())
                self.wfile.flush()
                if node.stop.is_set():
                    return
    return H


def parse(args):
    """Same rules as LanMultiplayer.parse_args (+ validation the game does by falling back to defaults)."""
    h, j = arg(args, "--lan-host"), arg(args, "--lan-join")
    if (h is None) == (j is None):
        raise ValueError("give exactly one of --lan-host[=<port>] / --lan-join=<host>:<port>")
    port = DEFAULT_PORT
    host = "127.0.0.1"
    if h is not None and h != "":
        port = int(h)
    lp = arg(args, "--lan-port")
    if lp:
        port = int(lp)
    if j is not None:
        if ":" in j:
            host, _, p = j.partition(":")
            host = host or "127.0.0.1"
            if p:
                port = int(p)
        elif j:
            host = j
        if host not in ("127.0.0.1", "localhost"):
            raise ValueError("the mock only joins 127.0.0.1")
        host = "127.0.0.1"
    if not 0 <= port <= 65535:
        raise ValueError(f"bad port {port}")
    bn = arg(args, "--bot-name")
    name = slug(bn) if bn else ""
    bc = arg(args, "--bot-color")
    color = bc if valid_color(bc) else None
    ap = arg(args, "--agent-port")
    aport = int(ap if ap not in (None, "") else (arg(args, "--port", "8765") or 8765))
    return {"role": "host" if h is not None else "client", "host": host, "port": port, "name": name,
            "color": color, "agent_port": aport}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    args = argv[argv.index("--") + 1:] if "--" in argv else argv
    try:
        cfg = parse(args)
    except ValueError as e:
        print(f"LAN_FAILED reason=bad_args {e}", flush=True)
        return 2
    sdir = arg(args, "--session-dir", "") or os.path.join("/tmp/hbt-lan", "mock")
    os.makedirs(sdir, exist_ok=True)
    name = cfg["name"] or ("host" if cfg["role"] == "host" else "")
    node = Session(cfg["role"], name, cfg["color"] or (color_for(name) if name else "#5ce1e6"), cfg["port"],
                   cfg["host"], sdir)
    if node.is_host():
        lsrv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        lsrv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            lsrv.bind(("127.0.0.1", cfg["port"]))
            lsrv.listen(16)
        except OSError as e:
            print(f"LAN_HOST_FAILED port={cfg['port']} err={e}", flush=True)
            return 3
        node.port = lsrv.getsockname()[1]
        node.me.peer_id = 1
        node.connected, node.state = True, "listening"
        node.peers[1] = node.me.entry()
        threading.Thread(target=node.serve_lan, args=(lsrv,), daemon=True).start()
    try:
        bsrv = BridgeServer(("127.0.0.1", cfg["agent_port"]), make_handler(node))
    except OSError as e:
        print(f"AGENT_BRIDGE_LISTEN_FAILED port={cfg['agent_port']} err={e}", flush=True)
        return 3
    aport = bsrv.server_address[1]
    threading.Thread(target=bsrv.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()
    print(f"AGENT_BRIDGE_READY port={aport} fast=true headless=true mock=true", flush=True)
    if node.is_host():
        print(f"LAN_HOST_READY port={node.port} name={node.me.name}", flush=True)
    elif not node.join(float(arg(args, "--lan-connect-timeout", "10") or 10)):
        print(f"LAN_CONNECT_FAILED {cfg['host']}:{cfg['port']}", flush=True)
        bsrv.shutdown()
        return 3

    def on_term(*_):
        node.stop.set()
    signal.signal(signal.SIGTERM, on_term)
    signal.signal(signal.SIGINT, on_term)
    threading.Thread(target=node.heartbeat, daemon=True).start()
    while not node.stop.wait(0.2):
        pass
    time.sleep(0.05)
    bsrv.shutdown()
    bsrv.server_close()
    print("LAN_STOPPED", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
