"""hbt-lan/1 wire shapes: names, ops, deterministic replay, undo resolution, session export -> player_build/live/1.

Pure functions, no I/O except `save_json`. The mock LAN host, the harness and `lan-bots export-world` all use these,
and they mirror spec.md §2-§4 exactly. MIT License - original code for White Hat, Black Tricks.
"""
import json
import math
import os
import re
import tempfile
import time

PROTO = "hbt-lan/1"
SESSION_SCHEMA = "hbt-lan/session/1"
LIVE_SCHEMA = "player_build/live/1"
BOT_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,23}$")
SESSION_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,15}$")
ZONE_RE = re.compile(r"^r(\d{1,4})_(\d{1,4})$")
OP_ID_RE = re.compile(r"^([a-z0-9][a-z0-9-]{0,23}):([1-9][0-9]{0,8})$")
ACTIONS = ("place", "remove", "undo")
ANIM_STATES = ("idle", "walk", "run", "jump", "fall", "skate", "sit", "build")
MODES = ("full", "headless-peer", "server-bot")
REJECT_CODES = ("bad_request", "unknown_piece", "blocked", "no_such_piece", "not_owner", "zone_violation",
                "nothing_to_undo", "lan_timeout")
DEFAULT_GRID = {"region_size": 32.0, "origin": [0.0, 0.0], "cell": 4.0, "level": 4.0, "thickness": 0.2}

# Mirror of shared-tools/world_build/world_build/model.py STRUCTURE_PIECES (footprint, height) and of the game's
# pieces.json; tests/test_proto.py fails if they drift.
STRUCTURES = {
    "wall": {"footprint": [3.6, 0.2], "height": 3.8, "wb_asset": "builtin:build_wall"},
    "floor": {"footprint": [4.0, 4.0], "height": 0.2, "wb_asset": "builtin:build_floor"},
    "ramp": {"footprint": [3.6, 3.6], "height": 3.8, "wb_asset": "builtin:build_ramp"},
    "roof": {"footprint": [4.0, 4.0], "height": 1.8, "wb_asset": "builtin:build_roof"},
    "platform": {"footprint": [3.6, 8.0], "height": 1.25, "wb_asset": "builtin:build_platform"},
    "doorway": {"footprint": [3.6, 0.2], "height": 3.8, "wb_asset": "builtin:build_doorway"},
}
# Placeholder props (no .glb): exported through world_build's builtin placeholders.
PROPS = {
    "crate": {"footprint": [1.0, 1.0], "height": 1.0, "wb_builtin": "builtin:crate"},
    "bench": {"footprint": [1.8, 0.6], "height": 0.8, "wb_builtin": "builtin:bench"},
    "planter": {"footprint": [1.2, 1.2], "height": 0.7, "wb_builtin": "builtin:planter"},
    "lamp": {"footprint": [0.4, 0.4], "height": 4.5, "wb_builtin": "builtin:lamp"},
    "tree": {"footprint": [1.6, 1.6], "height": 5.0, "wb_builtin": "builtin:tree"},
}


class LanError(Exception):
    """A build op the host refuses (code is one of REJECT_CODES)."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message

    def as_dict(self):
        return {"code": self.code, "message": self.message}


def check_bot(name):
    if not isinstance(name, str) or not BOT_RE.match(name):
        raise ValueError(f"bad bot name {name!r}: 1-24 chars, lowercase letters/digits/-, start with a letter/digit")
    return name


def check_session(sid):
    if not isinstance(sid, str) or not SESSION_RE.match(sid):
        raise ValueError(f"bad session id {sid!r}: 1-16 chars, lowercase letters/digits/-")
    return sid


def check_zone(zone):
    if zone in (None, ""):
        return ""
    if not isinstance(zone, str) or not ZONE_RE.match(zone):
        raise ValueError(f"bad zone {zone!r}: expected a world_build region id like r1_0")
    return zone


def parse_hostport(s):
    """'127.0.0.1:7777' -> ('127.0.0.1', 7777). Only loopback in v1."""
    if not isinstance(s, str) or s.count(":") != 1:
        raise ValueError(f"bad --lan-join {s!r}: expected <host>:<port>, e.g. 127.0.0.1:7777")
    h, p = s.split(":")
    if h not in ("127.0.0.1", "localhost"):
        raise ValueError(f"--lan-join host must be 127.0.0.1 in v1 (got {h!r})")
    if not p.isdigit() or not 1 <= int(p) <= 65535:
        raise ValueError(f"bad port {p!r}")
    return "127.0.0.1", int(p)


def op_id(bot, seq):
    return f"{bot}:{int(seq)}"


def piece_id_for(bot, seq):
    return f"{bot}-{int(seq):04d}"


def entity_to_op_id(entity_id):
    """world_build entity id 'lb.lan-<sid>.<bot>-<seq4>' (or bare piece id '<bot>-<seq4>') -> '<bot>:<seq>'."""
    pid = entity_id.rsplit(".", 1)[-1]
    m = re.match(r"^([a-z0-9][a-z0-9-]*)-(\d{4,})$", pid)
    if not m:
        raise ValueError(f"{entity_id!r} is not a LAN piece id")
    return f"{m.group(1)}:{int(m.group(2))}"


def r2(v):
    return round(float(v) + 0.0, 2)


def vec3(name, v):
    if not isinstance(v, (list, tuple)) or len(v) != 3:
        raise LanError("bad_request", f"{name} must be [x, y, z]")
    out = []
    for x in v:
        if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
            raise LanError("bad_request", f"{name} must hold finite numbers")
        out.append(float(x))
    return out


def zone_of(pos, grid=None):
    g = grid or DEFAULT_GRID
    rs = float(g.get("region_size", 32.0))
    ox, oz = (g.get("origin") or [0.0, 0.0])[:2]
    c, r = math.floor((pos[0] - ox) / rs), math.floor((pos[2] - oz) / rs)
    return f"r{c}_{r}" if c >= 0 and r >= 0 else ""


def now_ms():
    return int(time.time() * 1000)


def peer_state(peer_id, bot_name, pos=(0.0, 0.0, 0.0), rot_y=0.0, anim_state="idle", build_mode=False,
               held_piece="", zone="", seq=0, mode="full"):
    if anim_state not in ANIM_STATES:
        raise ValueError(f"anim_state must be one of {ANIM_STATES}")
    return {"peer_id": int(peer_id), "bot_name": bot_name, "pos": [r2(x) for x in pos], "rot_y": r2(rot_y % 360.0),
            "anim_state": anim_state, "build_mode": bool(build_mode), "held_piece": held_piece, "zone": zone,
            "seq": int(seq), "mode": mode}


def make_record(op, piece_def, category):
    rec = {"id": op["piece_id"], "category": category, "piece": op["piece"], "pos": list(op["pos"]),
           "rot_y": op["rot_y"], "footprint": list(piece_def["footprint"]), "height": piece_def["height"],
           "solid": True, "by": op["author"]}
    if category == "structures":
        rec["wb_asset"] = piece_def["wb_asset"]
    else:
        rec.update(catalog_id=op["piece"], glb_path="", wb_builtin=piece_def["wb_builtin"], source="primitive")
    rec.update(op_id=op["op_id"], author=op["author"], zone=op["zone"], server_seq=op["server_seq"])
    return rec


def piece_def(category, piece):
    table = STRUCTURES if category == "structures" else PROPS if category == "props" else None
    if table is None:
        raise LanError("bad_request", "category must be 'structures' or 'props'")
    if piece not in table:
        raise LanError("unknown_piece", f"unknown {category} piece {piece!r}; known: {', '.join(sorted(table))}")
    return table[piece]


def category_of(piece, category=None):
    if category:
        return category
    return "structures" if piece in STRUCTURES else "props" if piece in PROPS else "structures"


def _same_pose(a, b):
    return a["piece"] == b["piece"] and abs((a["rot_y"] - b["rot_y"]) % 360.0) < 1e-3 and \
        all(abs(x - y) < 0.01 for x, y in zip(a["pos"], b["pos"]))


class BuildState:
    """Replicated build state. The host calls `accept(req)`; everybody (host, peers, export) applies `apply(op)`."""

    def __init__(self, session_id="lan", grid=None, enforce_zones=False, open_build=False):
        self.session_id = session_id
        self.grid = dict(grid or DEFAULT_GRID)
        self.enforce_zones = enforce_zones
        self.open_build = open_build
        self.ops = []            # accepted ops, server_seq order
        self.by_op = {}          # op_id -> op
        self.pieces = {}         # piece_id -> record (insertion = server_seq order of (re)creation)
        self.server_seq = 0
        self.undo = {}           # bot -> [op_id, ...] (host only)

    # ------------------------------------------------------------------ replay side (every peer)
    def apply(self, op):
        """Apply an accepted op. Idempotent: an op_id seen before is ignored. Returns True if it changed state."""
        if op["op_id"] in self.by_op:
            return False
        self.by_op[op["op_id"]] = op
        self.ops.append(op)
        self.server_seq = max(self.server_seq, int(op["server_seq"]))
        a = op["action"]
        if a == "place" or (a == "undo" and op.get("effect") == "restore"):
            self.pieces[op["piece_id"]] = dict(op["record"])
        elif a == "remove" or (a == "undo" and op.get("effect") == "remove"):
            self.pieces.pop(op["piece_id"], None)
        return True

    @classmethod
    def replay(cls, ops, session_id="lan", grid=None):
        st = cls(session_id, grid)
        for op in sorted(ops, key=lambda o: int(o["server_seq"])):
            st.apply(op)
        return st

    def piece_list(self):
        return sorted(self.pieces.values(), key=lambda r: (int(r["server_seq"]), r["id"]))

    # ------------------------------------------------------------------ authority side (host only)
    def accept(self, req, author, peer_zone=""):
        """Validate a build request from `author` and return the accepted op (already applied).

        req: {"op_id", "seq", "action", ...} as sent by the peer (spec §3). Raises LanError on refusal.
        Duplicate op_id -> returns the original op (idempotent)."""
        if not isinstance(req, dict):
            raise LanError("bad_request", "op must be an object")
        oid = req.get("op_id")
        m = OP_ID_RE.match(oid) if isinstance(oid, str) else None
        if not m or m.group(1) != author:
            raise LanError("bad_request", f"op_id must be '{author}:<seq>' (got {oid!r})")
        if oid in self.by_op:
            return self.by_op[oid]
        seq = int(m.group(2))
        action = req.get("action")
        if action not in ACTIONS:
            raise LanError("bad_request", f"action must be one of {ACTIONS}")
        scale = req.get("scale", 1.0)
        if scale != 1.0 and scale != 1:
            raise LanError("bad_request", "scale must be 1.0 in hbt-lan/1")
        op = {"op_id": oid, "seq": seq, "action": action, "author": author, "scale": 1.0,
              "ts": int(req.get("ts") or now_ms()), "session_id": self.session_id}
        if action == "place":
            piece = req.get("piece")
            if not isinstance(piece, str) or not piece:
                raise LanError("bad_request", "place needs 'piece'")
            cat = category_of(piece, req.get("category"))
            pdef = piece_def(cat, piece)
            pos = vec3("pos", req.get("pos"))
            rot = req.get("rot_y", 0.0)
            if isinstance(rot, bool) or not isinstance(rot, (int, float)) or not math.isfinite(rot):
                raise LanError("bad_request", "rot_y must be a finite number (degrees)")
            pid = piece_id_for(author, seq)
            if req.get("piece_id") not in (None, pid):
                raise LanError("bad_request", f"piece_id must be {pid!r} for op {oid}")
            op.update(piece_id=pid, category=cat, piece=piece, pos=[r2(x) for x in pos], rot_y=r2(float(rot) % 360.0))
            op["zone"] = zone_of(op["pos"], self.grid)
            self._zone_ok(op["zone"], peer_zone)
            if pid in self.pieces:
                raise LanError("blocked", f"piece id {pid} already exists")
            for other in self.pieces.values():
                if other.get("solid", True) and _same_pose(other, op):
                    raise LanError("blocked", f"overlaps {other['id']} ({other['piece']} by {other['by']})")
            self._commit(op)
            op["record"] = make_record(op, pdef, cat)
            self.undo.setdefault(author, []).append(oid)
        elif action == "remove":
            pid = req.get("piece_id")
            rec = self.pieces.get(pid) if isinstance(pid, str) else None
            if rec is None:
                raise LanError("no_such_piece", f"no piece {pid!r}")
            if rec["author"] != author and not self.open_build:
                raise LanError("not_owner", f"{pid} was built by {rec['author']}; only its author may remove it")
            self._zone_ok(rec["zone"], peer_zone)
            op.update(piece_id=pid, piece=rec["piece"], category=rec["category"], pos=list(rec["pos"]),
                      rot_y=rec["rot_y"], zone=rec["zone"], removed=dict(rec))
            self._commit(op)
            self.undo.setdefault(author, []).append(oid)
        else:  # undo
            stack = self.undo.get(author, [])
            target = None
            while stack:
                cand = self.by_op[stack.pop()]
                if cand["action"] == "place" and cand["piece_id"] in self.pieces:
                    target, effect, rec = cand, "remove", self.pieces[cand["piece_id"]]
                    break
                if cand["action"] == "remove" and cand["piece_id"] not in self.pieces:
                    target, effect, rec = cand, "restore", cand["removed"]
                    break
            if target is None:
                raise LanError("nothing_to_undo", f"{author} has nothing to undo")
            op.update(undoes=target["op_id"], effect=effect, piece_id=target["piece_id"], piece=rec["piece"],
                      category=rec["category"], pos=list(rec["pos"]), rot_y=rec["rot_y"], zone=rec["zone"])
            self._commit(op)
            if effect == "restore":
                op["record"] = dict(rec)
        self.apply(op)
        return op

    def _zone_ok(self, zone, peer_zone):
        if self.enforce_zones and peer_zone and zone != peer_zone:
            raise LanError("zone_violation", f"zone {zone or '(outside grid)'} is outside your build zone {peer_zone}")

    def _commit(self, op):
        self.server_seq += 1
        op["server_seq"] = self.server_seq

    # ------------------------------------------------------------------ export
    def to_session(self, host="host", peers=()):
        return {"schema": SESSION_SCHEMA, "session_id": self.session_id, "host": host, "server_seq": self.server_seq,
                "grid": dict(self.grid), "peers": sorted(set(peers)),
                "saved": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "ops": list(self.ops), "pieces": self.piece_list()}


def ops_digest(ops):
    """Order-sensitive fingerprint of an op log (to prove every peer holds the same log)."""
    import hashlib
    h = hashlib.sha256()
    for op in sorted(ops, key=lambda o: int(o["server_seq"])):
        h.update(f"{op['server_seq']}|{op['op_id']}|{op['action']}|{op.get('piece_id')}|{op.get('effect', '')}\n"
                 .encode())
    return h.hexdigest()[:16]


def load_session(path_or_dict):
    if isinstance(path_or_dict, dict):
        d = path_or_dict
    else:
        with open(path_or_dict, encoding="utf-8") as f:
            d = json.load(f)
    if d.get("schema") != SESSION_SCHEMA:
        raise ValueError(f"not a {SESSION_SCHEMA} file (schema {d.get('schema')!r})")
    check_session(d.get("session_id"))
    if not isinstance(d.get("ops"), list):
        raise ValueError("session file has no ops list")
    return d


def session_to_live(session):
    """hbt-lan/session/1 -> player_build/live/1 (what `wb import-live` reads). Pieces are rebuilt from the op log
    (the authoritative source) and must equal the file's `pieces` when present."""
    s = load_session(session)
    st = BuildState.replay(s["ops"], s["session_id"], s.get("grid"))
    pieces = st.piece_list()
    if "pieces" in s:
        got = sorted(p["id"] for p in s["pieces"])
        want = sorted(p["id"] for p in pieces)
        if got != want:
            raise ValueError(f"session pieces {got} disagree with its op log {want}")
    g = s.get("grid") or DEFAULT_GRID
    return {"schema": LIVE_SCHEMA, "build_id": f"lan-{s['session_id']}", "slot": f"lan-{s['session_id']}",
            "author": f"lan:{s.get('host', 'host')}", "created": s.get("saved", ""), "saved": s.get("saved", ""),
            "engine": "hbt-lan/1 export", "count": len(pieces),
            "grid": {"cell": g.get("cell", 4.0), "level": g.get("level", 4.0), "thickness": g.get("thickness", 0.2),
                     "origin": [0.0, 0.0, 0.0]},
            "pieces": pieces, "lan": {"session_id": s["session_id"], "server_seq": st.server_seq,
                                      "ops": len(s["ops"]), "ops_digest": ops_digest(s["ops"])}}


def save_json(path, data):
    """Atomic write (tmp + rename)."""
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, sort_keys=False)
            f.write("\n")
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise
    return path


def tag_safe_build(session_id):
    """build_tag world_build derives from build_id 'lan-<session_id>' (live_import.tag_safe, 24 chars)."""
    t = re.sub(r"[^a-z0-9_\-]+", "-", f"lan-{session_id}".lower()).strip("-_")
    return (t or "x")[:24].rstrip("-_") or "x"
