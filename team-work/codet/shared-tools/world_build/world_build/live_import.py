"""Import a player live build (White Hat, Black Tricks in-game Build Mode) into a world_build world.

The game's PlayerBuildController saves `user://live_builds/<slot>.json` (schema `player_build/live/1`, written by
tools/player_build_godot/addon/player_build/pb_build_log.gd). This module turns that file into ordinary world_build
ops (place / remove), so the build lands in the hash-chained op logs and exports as official `.tscn` chunks.

Re-importing is a sync, not a blind append:
  * every imported entity gets id `lb.<build_id>.<piece_id>` and tags `live_build`, `live:<build_id>`,
    `joint:<build_id>`, `abs_y`, `piece:<piece>`;
  * a piece already in the world at the same pose is left alone (so re-running the import adds nothing);
  * a piece whose pose/asset changed is removed and placed again; with sync on (default) world entities of this
    build that are no longer in the file are removed (the player deleted them in game).
  * `joint:<build_id>` lets pieces of the same build touch across a region border (they still may not overlap).
  * `abs_y`: live builds store world-space y, so a heightmap export keeps them exactly where the player built them.

Leases: every region the import writes to is claimed for `agent` (default `player`) unless the agent already holds
it, and released again afterwards. If another agent holds one, nothing is written (exit 3).
Backups: before the first write each touched region's ops.jsonl is copied to `ops.jsonl.bak-<date>-live-<time>`.
"""
import datetime
import hashlib
import json
import math
import os
import re
import shutil

from . import model as M
from .errors import BadInput, LeaseConflict, WBError

SCHEMA = "player_build/live/1"
PROP_MODES = ("auto", "asset", "builtin")
PIECE_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]{0,39}$")
STRUCTURE_BY_PIECE = {k.split(":", 1)[1].replace("build_", ""): k for k in M.STRUCTURE_PIECES}
LIVE_TAG = "live_build"


def _num(name, v):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
        raise BadInput(f"{name} must be a finite number, got {v!r}")
    return float(v)


def _vec(name, v, n):
    if not isinstance(v, list) or len(v) != n:
        raise BadInput(f"{name} must be a list of {n} numbers, got {v!r}")
    return [_num(f"{name}[{i}]", x) for i, x in enumerate(v)]


def tag_safe(s, limit=24):
    """Lowercase, tag-safe slug (world_build tags: [a-z0-9_-:], max 48 chars)."""
    t = re.sub(r"[^a-z0-9_\-]+", "-", str(s).lower()).strip("-_")
    return (t or "x")[:limit].rstrip("-_") or "x"


def load_live(path):
    """Read and validate a live build file. Returns the parsed dict (pieces normalised)."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        raise BadInput(f"live build file {path} not found")
    except json.JSONDecodeError as e:
        raise BadInput(f"{path} is not valid JSON: {e}")
    return parse_live(data, where=path)


def parse_live(data, where="live build"):
    if not isinstance(data, dict):
        raise BadInput(f"{where}: top level must be a JSON object")
    if data.get("schema") != SCHEMA:
        raise BadInput(f"{where}: schema must be {SCHEMA!r}, got {data.get('schema')!r}")
    bid = data.get("build_id")
    if not isinstance(bid, str) or not bid.strip():
        raise BadInput(f"{where}: build_id must be a non-empty string")
    pieces = data.get("pieces")
    if not isinstance(pieces, list):
        raise BadInput(f"{where}: pieces must be a list")
    seen, out = set(), []
    for i, p in enumerate(pieces):
        w = f"{where}: pieces[{i}]"
        if not isinstance(p, dict):
            raise BadInput(f"{w} must be an object")
        pid = p.get("id")
        if not isinstance(pid, str) or not PIECE_ID_RE.match(pid):
            raise BadInput(f"{w}: id must be 1-40 chars of letters, digits, _ - (got {pid!r})")
        if pid in seen:
            raise BadInput(f"{w}: duplicate piece id {pid!r}")
        seen.add(pid)
        cat = p.get("category")
        if cat not in ("structures", "props"):
            raise BadInput(f"{w}: category must be 'structures' or 'props', got {cat!r}")
        q = {"id": pid, "category": cat, "piece": str(p.get("piece") or ""),
             "pos": _vec(f"{w}.pos", p.get("pos"), 3), "rot_y": _num(f"{w}.rot_y", p.get("rot_y", 0.0)) % 360.0,
             "by": str(p.get("by") or "player")}
        if cat == "structures":
            asset = p.get("wb_asset") or STRUCTURE_BY_PIECE.get(q["piece"])
            if asset not in M.STRUCTURE_PIECES:
                raise BadInput(f"{w}: unknown structure {q['piece']!r} / {asset!r}; known: "
                               f"{', '.join(sorted(STRUCTURE_BY_PIECE))}")
            spec = M.STRUCTURE_PIECES[asset]
            for key in ("footprint", "height"):
                if key in p:
                    got = p[key]
                    want = spec[key]
                    same = (all(abs(float(a) - float(b)) < 1e-3 for a, b in zip(got, want)) and len(got) == len(want)) \
                        if isinstance(want, list) and isinstance(got, list) else \
                        (not isinstance(want, list) and isinstance(got, (int, float)) and abs(float(got) - float(want)) < 1e-3)
                    if not same:
                        raise BadInput(f"{w}: {key} {got!r} does not match world_build's {asset} ({want!r}); "
                                       "the game's pieces.json and world_build/model.py have drifted")
            q.update(asset=asset, solid=True)
        else:
            gp = p.get("glb_path") or ""
            if not isinstance(gp, str):
                raise BadInput(f"{w}: glb_path must be a string")
            wbb = p.get("wb_builtin") or "builtin:crate"
            if wbb not in M.BUILTIN_ASSETS or wbb in M.STRUCTURE_PIECES:
                raise BadInput(f"{w}: wb_builtin {wbb!r} is not a placeholder builtin")
            solid = p.get("solid", True)
            if not isinstance(solid, bool):
                raise BadInput(f"{w}: solid must be true/false")
            q.update(catalog_id=str(p.get("catalog_id") or q["piece"]), glb_path=gp.replace("\\", "/"),
                     wb_builtin=wbb, solid=solid,
                     footprint=_vec(f"{w}.footprint", p["footprint"], 2) if "footprint" in p else None,
                     height=_num(f"{w}.height", p["height"]) if "height" in p else None)
        out.append(q)
    d = dict(data)
    d["pieces"] = out
    d["build_tag"] = tag_safe(bid)
    return d


def _pose_key(asset, pos, rot):
    return f"{asset}|{pos[0]:.4f},{pos[1]:.4f},{pos[2]:.4f}|{rot % 360.0:.3f}"


def _h8(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:8]


def _prop_asset(cfg, q, prop_mode):
    """(asset, footprint|None, height|None) for a prop under the chosen mode."""
    gp = q["glb_path"]
    if prop_mode == "asset" or (prop_mode == "auto" and gp and cfg.asset_root
                                and os.path.isfile(os.path.join(cfg.asset_root, gp))):
        if not gp:
            raise BadInput(f"prop {q['id']} has no glb_path; use --prop-mode builtin")
        return gp, q.get("footprint"), q.get("height")
    return q["wb_builtin"], None, None  # builtin: keep the placeholder's own size


def desired_entities(world, live, prop_mode="auto"):
    """{entity_id: {"region", "op", "pose"}} plus a list of pieces that don't fit the world grid."""
    if prop_mode not in PROP_MODES:
        raise BadInput(f"prop mode must be one of {', '.join(PROP_MODES)}")
    cfg = world.cfg
    bt = live["build_tag"]
    wb0 = cfg.world_bounds()
    want, unfit = {}, []
    for q in live["pieces"]:
        eid = f"lb.{bt}.{q['id']}"
        if q["category"] == "structures":
            asset, fp, h = q["asset"], None, None
        else:
            asset, fp, h = _prop_asset(cfg, q, prop_mode)
        x, y, z = q["pos"]
        info = cfg.asset_info(asset) if fp is None else {"footprint": fp, "height": h if h is not None else 1.0}
        ent = {"pos": [x, y, z], "footprint": info["footprint"], "rot_y": q["rot_y"], "scale": 1.0}
        from .checks import inside, item_box
        box = item_box("entities", ent)
        if not inside(box, wb0):
            unfit.append({"id": q["id"], "reason": f"outside the world {tuple(round(v, 2) for v in wb0)}"})
            continue
        rid = cfg.region_at(x, z)
        if not inside(box, cfg.bounds(rid)):
            unfit.append({"id": q["id"], "reason": f"crosses the border of region {rid} (box "
                          f"{tuple(round(v, 2) for v in box)}); world_build pieces must sit inside one region"})
            continue
        tags = [LIVE_TAG, f"live:{bt}", f"joint:{bt}", M.tags([f"piece:{tag_safe(q['piece'] or q.get('catalog_id', 'prop'))}"])[0],
                "abs_y", f"by:{tag_safe(q['by'], 20)}"]
        op = {"type": "place", "id": eid, "asset": asset, "pos": [x, y, z], "rot_y": q["rot_y"], "tags": tags,
              "solid": bool(q["solid"])}
        if fp is not None:
            op["footprint"] = fp
            if h is not None:
                op["height"] = h
        want[eid] = {"region": rid, "op": op, "pose": _pose_key(asset, [x, y, z], q["rot_y"])}
    return want, unfit


def existing_entities(world, build_tag):
    """{entity_id: {"region", "pose"}} for entities of this build already in the world."""
    out = {}
    tag = f"live:{build_tag}"
    for rid in world.cfg.region_ids():
        st = world.region_state(rid)
        for e in st["entities"].values():
            if tag in (e.get("tags") or []):
                out[e["id"]] = {"region": rid, "pose": _pose_key(e["asset"], e["pos"], e["rot_y"])}
    return out


def plan(world, live, prop_mode="auto", sync=True, skip_outside=False):
    want, unfit = desired_entities(world, live, prop_mode)
    if unfit and not skip_outside:
        raise BadInput("live build has pieces that don't fit the world grid (pass --skip-outside to leave them out): "
                       + "; ".join(f"{u['id']}: {u['reason']}" for u in unfit), unfit=unfit)
    have = existing_entities(world, live["build_tag"])
    heads = {rid: (world.records(rid)[-1]["seq"] if world.records(rid) else 0) for rid in world.cfg.region_ids()}
    removes, places, unchanged = {}, {}, []
    for eid, cur in sorted(have.items()):
        w = want.get(eid)
        if w is not None and w["pose"] == cur["pose"]:
            unchanged.append(eid)
            continue
        if w is None and not sync:
            continue
        removes.setdefault(cur["region"], []).append(
            {"type": "remove", "id": eid, "op_id": f"lbr.{eid[3:]}.{_h8(cur['pose'])}.{heads[cur['region']]}"[:96]})
    for eid, w in sorted(want.items(), key=lambda kv: kv[0]):
        if eid in unchanged:
            continue
        op = dict(w["op"])
        op["op_id"] = f"lbp.{eid[3:]}.{_h8(w['pose'])}.{heads[w['region']]}"[:96]
        places.setdefault(w["region"], []).append(op)
    return {"removes": removes, "places": places, "unchanged": unchanged, "unfit": unfit}


def _backup(world, rid, stamp):
    src = world.log_path(rid)
    if not os.path.isfile(src) or os.path.getsize(src) == 0:
        return None
    dst = f"{src}.bak-{stamp}"
    n = 1
    while os.path.exists(dst):
        n += 1
        dst = f"{src}.bak-{stamp}-{n}"
    shutil.copy2(src, dst)
    return dst


def import_live(world, live_path, agent="player", prop_mode="auto", sync=True, dry_run=False, backup=True,
                skip_outside=False, ttl=None, now=None):
    """Sync a live build file into the world. Returns a report dict (raises WBError subclasses on failure)."""
    M.check_agent(agent)
    live = load_live(live_path) if isinstance(live_path, str) else parse_live(live_path)
    p = plan(world, live, prop_mode, sync, skip_outside)
    regions = sorted(set(p["removes"]) | set(p["places"]))
    rep = {"ok": True, "build_id": live["build_id"], "build_tag": live["build_tag"], "agent": agent,
           "pieces": len(live["pieces"]), "unchanged": len(p["unchanged"]),
           "to_remove": sum(len(v) for v in p["removes"].values()),
           "to_place": sum(len(v) for v in p["places"].values()),
           "skipped": p["unfit"], "regions": {rid: {"removed": 0, "placed": 0} for rid in regions},
           "dry_run": bool(dry_run), "backups": [], "claimed": [], "released": []}
    if dry_run:
        rep["plan"] = {"removes": p["removes"], "places": p["places"]}
        return rep
    if not regions:
        return rep
    held_before = {lz["key"] for lz in world.leases.list() if lz["agent"] == agent and lz.get("live")}
    claimed = []
    try:
        for rid in regions:
            if f"region:{rid}" not in held_before:
                world.claim(agent, rid, ttl)
                claimed.append(rid)
    except WBError:
        for rid in claimed:
            world.release(agent, rid)
        raise
    rep["claimed"] = claimed
    stamp = (now or datetime.datetime.now()).strftime("%Y-%m-%d-live-%H%M%S")
    try:
        if backup:
            rep["backups"] = [b for b in (_backup(world, rid, stamp) for rid in regions) if b]
        for phase, key in ((p["removes"], "removed"), (p["places"], "placed")):
            for rid in regions:
                ops = phase.get(rid) or []
                for i in range(0, len(ops), 400):
                    r = world.submit(agent, ops[i:i + 400], region=rid)
                    rep["regions"][rid][key] += sum(1 for x in r["results"] if not x.get("duplicate"))
                    rep["regions"][rid]["head_seq"] = r["head_seq"]
    finally:
        for rid in regions:  # regions we claimed go back; for ones held before, only the seams this import took
            rep["released"] += world.release(agent, rid, seams_only=rid not in claimed)
    rep["removed"] = sum(r["removed"] for r in rep["regions"].values())
    rep["placed"] = sum(r["placed"] for r in rep["regions"].values())
    return rep


__all__ = ["SCHEMA", "load_live", "parse_live", "plan", "import_live", "tag_safe", "LeaseConflict"]
