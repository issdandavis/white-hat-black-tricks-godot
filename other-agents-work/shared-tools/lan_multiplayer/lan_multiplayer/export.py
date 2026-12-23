"""Shared-session export: hbt-lan/session/1 -> player_build/live/1 -> `wb import-live` -> validate -> Godot chunks.

Runs the real world_build CLI (`$WB` or /workspace/shared-tools/world_build/wb) as subprocesses, then reads the world
back to prove every piece landed with its author (`by:<bot>` tag) and that its entity id maps back to its op_id.
MIT License - original code for White Hat, Black Tricks.
"""
import json
import math
import os
import re
import subprocess
import sys

from . import proto as P

WB_DEFAULT = "/workspace/shared-tools/world_build/wb"


class ExportError(Exception):
    def __init__(self, msg, code=1, report=None):
        super().__init__(msg)
        self.code = code
        self.report = report or {}


def wb_path():
    return os.environ.get("WB") or WB_DEFAULT


def run_wb(args, timeout=300):
    wb = wb_path()
    if not os.path.exists(wb):
        raise ExportError(f"world_build CLI not found at {wb} (set $WB)", code=3)
    p = subprocess.run([wb] + args + ["--json"], capture_output=True, text=True, timeout=timeout)
    try:
        data = json.loads(p.stdout) if p.stdout.strip() else {}
    except ValueError:
        data = {"raw": p.stdout[-2000:]}
    return p.returncode, data, p.stderr[-2000:]


def piece_box(p):
    """Axis-aligned (x0, z0, x1, z1) of a piece's footprint at its rot_y (same idea as world_build's item_box)."""
    w, d = (list(p.get("footprint") or [1.0, 1.0]) + [1.0, 1.0])[:2]
    a = math.radians(float(p.get("rot_y", 0.0)))
    c, s_ = abs(math.cos(a)), abs(math.sin(a))
    hx, hz = (c * w + s_ * d) / 2.0, (s_ * w + c * d) / 2.0
    x, z = p["pos"][0], p["pos"][2]
    return x - hx, z - hz, x + hx, z + hz


def _fits(boxes, ox, oz, rs, eps=0.02):
    for x0, z0, x1, z1 in boxes:
        if math.floor((x0 - eps - ox) / rs) != math.floor((x1 + eps - ox) / rs) or \
                math.floor((z0 - eps - oz) / rs) != math.floor((z1 + eps - oz) / rs):
            return False
    return True


def grid_for(pieces, region_size=32.0):
    """origin + cols/rows for a fresh world that holds every piece with no piece straddling a region border.
    Prefers the session's own 32 m grid (origin multiple of 32); otherwise shifts the origin in 1 m steps."""
    if not pieces:
        return (0.0, 0.0), 1, 1
    rs = float(region_size)
    boxes = [piece_box(p) for p in pieces]
    mx, mz = min(b[0] for b in boxes), min(b[1] for b in boxes)
    Mx, Mz = max(b[2] for b in boxes), max(b[3] for b in boxes)
    base_x, base_z = math.floor(mx / rs) * rs, math.floor(mz / rs) * rs
    ox, oz = base_x, base_z
    if not _fits(boxes, ox, oz, rs):
        found = None
        for dx in range(int(rs)):
            for dz in range(int(rs)):
                if _fits(boxes, base_x - dx, base_z - dz, rs):
                    found = (base_x - dx, base_z - dz)
                    break
            if found:
                break
        if found:
            ox, oz = found
    cols = max(1, math.ceil((Mx - ox) / rs))
    rows = max(1, math.ceil((Mz - oz) / rs))
    return (float(ox), float(oz)), cols, rows


def load_input(src):
    """hbt-lan/session/1 (spec §4) or player_build/live/1 (what the game's build_save writes) -> (live, meta)."""
    if isinstance(src, dict):
        d = src
    else:
        with open(src, encoding="utf-8") as f:
            d = json.load(f)
    if d.get("schema") == P.SESSION_SCHEMA:
        live = P.session_to_live(d)
        return live, {"kind": "session", "session_id": d["session_id"], "ops": len(d["ops"]),
                      "grid": d.get("grid") or P.DEFAULT_GRID}
    if d.get("schema") == P.LIVE_SCHEMA:
        return d, {"kind": "live", "session_id": None, "ops": None, "grid": P.DEFAULT_GRID}
    raise ValueError(f"not a {P.SESSION_SCHEMA} or {P.LIVE_SCHEMA} file (schema {d.get('schema')!r})")


def author_of(p):
    return p.get("author") or str(p.get("by", "player")).split(":", 1)[-1]


def world_entities(world_dir, build_tag):
    """{entity_id: entity} for this build, read through the world_build package."""
    wb_root = os.path.dirname(os.path.realpath(wb_path()))
    if wb_root not in sys.path:
        sys.path.insert(0, wb_root)
    from world_build import World  # noqa: WPS433
    w = World(world_dir)
    out = {}
    for rid in w.cfg.region_ids():
        for e in w.region_state(rid)["entities"].values():
            if f"live:{build_tag}" in (e.get("tags") or []):
                out[e["id"]] = dict(e, region=rid)
    return out


def export_world(session, out_dir, world_dir=None, agent="lan-import", godot_export=True):
    """Returns a report dict; raises ExportError on failure (report attached)."""
    os.makedirs(out_dir, exist_ok=True)
    try:
        live, meta = load_input(session)
    except (OSError, ValueError) as ex:
        raise ExportError(f"cannot read the shared build: {ex}", code=2)
    build_tag = re.sub(r"[^a-z0-9_\-]+", "-", str(live["build_id"]).lower()).strip("-_")[:24].rstrip("-_") or "x"
    live_path = os.path.join(out_dir, f"live_{build_tag}.json")
    P.save_json(live_path, live)
    pcs = live.get("pieces") or []
    rep = {"ok": False, "source": meta["kind"], "session_id": meta["session_id"], "build_id": live["build_id"],
           "live": live_path, "pieces": len(pcs), "ops": meta["ops"],
           "authors": sorted({author_of(p) for p in pcs}), "steps": {}}
    world_dir = world_dir or os.path.join(out_dir, "world")
    if not os.path.exists(os.path.join(world_dir, "world.json")):
        (ox, oz), cols, rows = grid_for(pcs, float(meta["grid"].get("region_size", 32.0)))
        rc, d, e = run_wb(["init", "--world", world_dir, "--name", build_tag, "--cols", str(cols), "--rows",
                           str(rows), "--region-size", "32", f"--origin={ox:g},{oz:g}"])
        rep["steps"]["init"] = {"rc": rc, "regions": d.get("regions"), "origin": [ox, oz]}
        if rc != 0:
            raise ExportError(f"wb init failed: {d or e}", report=rep)
    rep["world"] = world_dir
    rc, d, e = run_wb(["import-live", live_path, "--world", world_dir, "--agent", agent])
    rep["steps"]["import_live"] = {"rc": rc, "placed": d.get("placed"), "removed": d.get("removed"),
                                   "unchanged": d.get("unchanged"), "skipped": d.get("skipped"),
                                   "error": d.get("message") if rc else None}
    if rc != 0:
        raise ExportError(f"wb import-live failed: {d.get('message') or e}", report=rep)
    rc, d, e = run_wb(["import-live", live_path, "--world", world_dir, "--agent", agent, "--dry-run"])
    rep["steps"]["reimport_dry_run"] = {"rc": rc, "to_place": d.get("to_place"), "to_remove": d.get("to_remove"),
                                        "unchanged": d.get("unchanged")}
    rc, d, e = run_wb(["validate", "--world", world_dir])
    rep["steps"]["validate"] = {"rc": rc, "errors": d.get("errors"), "warnings": d.get("warnings"),
                                "issues": (d.get("issues") or [])[:20]}
    if godot_export:
        gout = os.path.join(out_dir, "godot")
        rc2, d2, e2 = run_wb(["export", "--world", world_dir, "--out", gout])
        chunks = [c["scene"] for c in d2.get("chunks", [])]
        rep["steps"]["export"] = {"rc": rc2, "out": gout, "chunks": chunks,
                                  "chunk_files_ok": all(os.path.isfile(os.path.join(gout, c)) for c in chunks)}
    # read back: every piece present with its author, entity id <-> op_id
    ents = world_entities(world_dir, build_tag)
    mism = []
    for p in pcs:
        eid = f"lb.{build_tag}.{p['id']}"
        e = ents.get(eid)
        by_tag = "by:" + (re.sub(r"[^a-z0-9_\-]+", "-", str(p.get("by") or "player").lower()).strip("-_")[:20]
                          .rstrip("-_") or "x")
        if e is None:
            mism.append(f"{p['id']}: missing")
        elif by_tag not in e.get("tags", []):
            mism.append(f"{p['id']}: author tag {by_tag} missing ({e.get('tags')})")
        elif p.get("op_id") and P.entity_to_op_id(eid) != p["op_id"]:
            mism.append(f"{p['id']}: op_id {P.entity_to_op_id(eid)} != {p['op_id']}")
    op_ids = []
    for k in ents:
        try:
            op_ids.append(P.entity_to_op_id(k))
        except ValueError:
            pass
    rep["readback"] = {"entities": len(ents), "mismatches": mism, "op_ids": sorted(op_ids),
                       "authors": sorted({t[3:] for e in ents.values() for t in e.get("tags", []) if t.startswith("by:")})}
    s = rep["steps"]
    rep["ok"] = (s["import_live"]["rc"] == 0 and not s["import_live"]["skipped"]
                 and s["reimport_dry_run"]["to_place"] == 0 and s["reimport_dry_run"]["to_remove"] == 0
                 and s["validate"]["rc"] == 0 and s["validate"]["errors"] == 0
                 and len(ents) == len(pcs) and not mism
                 and (not godot_export or (s["export"]["rc"] == 0 and s["export"]["chunks"]
                                           and s["export"]["chunk_files_ok"])))
    P.save_json(os.path.join(out_dir, "export_report.json"), rep)
    if not rep["ok"]:
        raise ExportError("shared-session export did not round-trip cleanly (see export_report.json)", report=rep)
    return rep
