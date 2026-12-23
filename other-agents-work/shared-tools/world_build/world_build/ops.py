"""Op schema (normalisation + input validation) and the pure state machine that applies ops.

Region state = {"entities": {id: ent}, "paths": {id: path}, "npcs": {id: npc}, "zones": [zone, ...]}
Zones are painted in order; the last paint covering a point wins.
"""
import copy
import posixpath

from . import model as M
from .errors import BadInput, OpRejected

OP_TYPES = ("place", "move", "remove", "paint_zone", "remove_zone", "add_path", "remove_path",
            "spawn_npc", "remove_npc", "rollback")
ID_PREFIX = {"place": "e", "paint_zone": "z", "add_path": "p", "spawn_npc": "n"}
COLLECTION = {"entities": "entities", "paths": "paths", "npcs": "npcs"}


def empty_state():
    return {"entities": {}, "paths": {}, "npcs": {}, "zones": []}


def _pos(name, v):
    if isinstance(v, (list, tuple)) and len(v) == 2:
        v = [v[0], 0.0, v[1]]
    return M.vec(name, v, 3)


def check_asset_path(cfg, asset):
    if not isinstance(asset, str) or not asset.strip():
        raise BadInput("asset must be a non-empty path relative to the world's asset_root")
    a = asset.strip().replace("\\", "/")
    if a.startswith("builtin:"):
        if a not in M.BUILTIN_ASSETS:
            raise BadInput(f"unknown builtin asset {a!r}; known: {', '.join(sorted(M.BUILTIN_ASSETS))}")
        return a
    if a.startswith("/") or a.startswith("res://") or ":" in a.split("/")[0]:
        raise BadInput(f"asset {asset!r} must be relative to asset_root ({cfg.asset_root}), not absolute")
    norm = posixpath.normpath(a)
    if norm.startswith("..") or "/../" in f"/{norm}/":
        raise BadInput(f"asset {asset!r} may not contain '..'")
    ext = posixpath.splitext(norm)[1].lower()
    if ext not in cfg.asset_exts:
        raise BadInput(f"asset {asset!r} has extension {ext or '(none)'}; allowed: {', '.join(cfg.asset_exts)}")
    return norm


def normalize_op(cfg, op):
    """Validate one op dict {"type": ..., ...args}. Returns (type, args, op_id)."""
    if not isinstance(op, dict):
        raise BadInput(f"op must be a JSON object, got {type(op).__name__}")
    op = dict(op)
    t = op.pop("type", None)
    if t not in OP_TYPES:
        raise BadInput(f"unknown op type {t!r}; expected one of: {', '.join(OP_TYPES)}")
    op_id = op.pop("op_id", None)
    if op_id is not None:
        M.check_id("op_id", op_id)
    op.pop("region", None)
    a = {}

    def take(key, default=None):
        return op.pop(key, default)

    if t == "place":
        a["id"] = op_id_field(op, take)
        a["asset"] = check_asset_path(cfg, take("asset"))
        a["pos"] = _pos("pos", take("pos"))
        a["rot_y"] = M.num("rot_y", take("rot_y", 0.0)) % 360.0
        a["scale"] = M.num("scale", take("scale", 1.0), lo=0.01, hi=100.0)
        info = cfg.asset_info(a["asset"])
        fp = take("footprint")
        a["footprint"] = M.vec("footprint", fp, 2) if fp is not None else info["footprint"]
        if a["footprint"][0] <= 0 or a["footprint"][1] <= 0:
            raise BadInput("footprint sizes must be > 0")
        a["height"] = M.num("height", take("height", info["height"]), lo=0.0)
        a["tags"] = M.tags(take("tags"))
        solid = take("solid", True)
        if not isinstance(solid, bool):
            raise BadInput(f"solid must be true/false, got {solid!r}")
        a["solid"] = solid
    elif t == "move":
        a["id"] = M.check_id("entity id", take("id"))
        p, r = take("pos"), take("rot_y")
        if p is None and r is None:
            raise BadInput("move needs pos and/or rot_y")
        if p is not None:
            a["pos"] = _pos("pos", p)
        if r is not None:
            a["rot_y"] = M.num("rot_y", r) % 360.0
    elif t in ("remove", "remove_path", "remove_npc", "remove_zone"):
        a["id"] = M.check_id("id", take("id"))
    elif t == "paint_zone":
        a["id"] = op_id_field(op, take)
        z = take("zone")
        if z not in cfg.zone_types:
            raise BadInput(f"unknown zone {z!r}; known: {', '.join(sorted(cfg.zone_types))}")
        a["zone"] = z
        x0, z0, x1, z1 = M.vec("rect", take("rect"), 4)
        if not (x1 > x0 and z1 > z0):
            raise BadInput(f"rect must be [x0, z0, x1, z1] with x1 > x0 and z1 > z0, got {[x0, z0, x1, z1]}")
        a["rect"] = [x0, z0, x1, z1]
    elif t == "add_path":
        a["id"] = op_id_field(op, take)
        k = take("kind", "footpath")
        if k not in cfg.path_kinds:
            raise BadInput(f"unknown path kind {k!r}; known: {', '.join(cfg.path_kinds)}")
        a["kind"] = k
        a["width"] = M.num("width", take("width", 3.0), lo=0.1, hi=100.0)
        pts = take("points")
        if not isinstance(pts, list) or len(pts) < 2:
            raise BadInput("points must be a list of at least 2 [x, z] pairs")
        if len(pts) > 512:
            raise BadInput("a path may have at most 512 points")
        out = [M.vec(f"points[{i}]", p, 2) for i, p in enumerate(pts)]
        for i in range(len(out) - 1):
            if abs(out[i][0] - out[i + 1][0]) < 1e-9 and abs(out[i][1] - out[i + 1][1]) < 1e-9:
                raise BadInput(f"points[{i}] and points[{i+1}] are the same point")
        a["points"] = out
        a["tags"] = M.tags(take("tags"))
    elif t == "spawn_npc":
        a["id"] = op_id_field(op, take)
        arch = take("archetype")
        if not isinstance(arch, str) or not M.ARCHETYPE_RE.match(arch):
            raise BadInput(f"bad archetype id {arch!r}: an opaque id like 'student.skater' (letters, digits, _ . : / -)")
        a["archetype"] = arch
        a["pos"] = _pos("pos", take("pos"))
        cnt = take("count", 1)
        if isinstance(cnt, bool) or not isinstance(cnt, int) or not 1 <= cnt <= 50:
            raise BadInput(f"count must be an integer 1..50, got {cnt!r}")
        a["count"] = cnt
        a["rot_y"] = M.num("rot_y", take("rot_y", 0.0)) % 360.0
        a["tags"] = M.tags(take("tags"))
    elif t == "rollback":
        s = take("to_seq")
        if isinstance(s, bool) or not isinstance(s, int) or s < 0:
            raise BadInput(f"to_seq must be an integer >= 0, got {s!r}")
        a["to_seq"] = s
    if op:
        raise BadInput(f"unknown field(s) for {t}: {', '.join(sorted(op))}")
    return t, a, op_id


def op_id_field(op, take):
    v = take("id")
    return M.check_id("id", v) if v is not None else None


def anchor_point(t, a):
    """A point that tells which region an op belongs to (None if the op is addressed by id only)."""
    if t in ("place", "spawn_npc"):
        return a["pos"][0], a["pos"][2]
    if t == "move" and "pos" in a:
        return a["pos"][0], a["pos"][2]
    if t == "paint_zone":
        x0, z0, x1, z1 = a["rect"]
        return (x0 + x1) / 2, (z0 + z1) / 2
    if t == "add_path":
        p = a["points"][0]
        return p[0], p[1]
    return None


def apply_op(state, t, a, seq, agent):
    """Apply a normalised op in place. Raises OpRejected on semantic problems."""
    E, P, N, Z = state["entities"], state["paths"], state["npcs"], state["zones"]
    if t == "place":
        if a["id"] in E:
            raise OpRejected(f"entity id {a['id']!r} already exists in this region", id=a["id"])
        ent = {k: copy.deepcopy(v) for k, v in a.items()}
        ent.update(seq=seq, by=agent)
        E[a["id"]] = ent
    elif t == "move":
        if a["id"] not in E:
            raise OpRejected(f"no entity {a['id']!r} in this region", id=a["id"])
        e = E[a["id"]]
        if "pos" in a:
            e["pos"] = list(a["pos"])
        if "rot_y" in a:
            e["rot_y"] = a["rot_y"]
        e.update(seq=seq, by=agent)
    elif t == "remove":
        if E.pop(a["id"], None) is None:
            raise OpRejected(f"no entity {a['id']!r} in this region", id=a["id"])
    elif t == "paint_zone":
        if any(z["id"] == a["id"] for z in Z):
            raise OpRejected(f"zone paint id {a['id']!r} already exists", id=a["id"])
        Z.append({"id": a["id"], "zone": a["zone"], "rect": list(a["rect"]), "seq": seq, "by": agent})
    elif t == "remove_zone":
        n = len(Z)
        Z[:] = [z for z in Z if z["id"] != a["id"]]
        if len(Z) == n:
            raise OpRejected(f"no zone paint {a['id']!r} in this region", id=a["id"])
    elif t == "add_path":
        if a["id"] in P:
            raise OpRejected(f"path id {a['id']!r} already exists in this region", id=a["id"])
        p = copy.deepcopy(a)
        p.update(seq=seq, by=agent)
        P[a["id"]] = p
    elif t == "remove_path":
        if P.pop(a["id"], None) is None:
            raise OpRejected(f"no path {a['id']!r} in this region", id=a["id"])
    elif t == "spawn_npc":
        if a["id"] in N:
            raise OpRejected(f"npc spawn id {a['id']!r} already exists in this region", id=a["id"])
        n = copy.deepcopy(a)
        n.update(seq=seq, by=agent)
        N[a["id"]] = n
    elif t == "remove_npc":
        if N.pop(a["id"], None) is None:
            raise OpRejected(f"no npc spawn {a['id']!r} in this region", id=a["id"])
    elif t == "rollback":
        raise AssertionError("rollback is handled by replay()")
    return state


def replay(records, upto=None):
    """Rebuild region state from log records (dicts with seq/type/args/agent). Handles rollback ops.

    upto: stop after this seq (inclusive). Rollback ops restore the effective state as it was right after
    `to_seq`, so history is never rewritten: the log stays append-only.
    """
    targets = {r["args"]["to_seq"] for r in records if r["type"] == "rollback"}
    saved = {0: empty_state()} if 0 in targets else {}
    state = empty_state()
    for r in records:
        if upto is not None and r["seq"] > upto:
            break
        if r["type"] == "rollback":
            to = r["args"]["to_seq"]
            if to not in saved:
                raise OpRejected(f"rollback at seq {r['seq']} targets unknown seq {to}")
            state = copy.deepcopy(saved[to])
        else:
            apply_op(state, r["type"], r["args"], r["seq"], r["agent"])
        if r["seq"] in targets:
            saved[r["seq"]] = copy.deepcopy(state)
    return state


def changed_items(before, after):
    """[(kind, id, old_or_None, new_or_None)] for everything that differs between two region states."""
    out = []
    for kind in ("entities", "paths", "npcs"):
        b, a = before[kind], after[kind]
        for k in set(b) | set(a):
            if b.get(k) != a.get(k):
                out.append((kind, k, b.get(k), a.get(k)))
    bz = {z["id"]: z for z in before["zones"]}
    az = {z["id"]: z for z in after["zones"]}
    order_changed = [z["id"] for z in before["zones"] if z["id"] in az] != [z["id"] for z in after["zones"] if z["id"] in bz]
    for k in set(bz) | set(az):
        if bz.get(k) != az.get(k) or order_changed:
            out.append(("zones", k, bz.get(k), az.get(k)))
    return out
