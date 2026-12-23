"""`wb`: agent-facing CLI for world_build. Run `wb -h` or `wb <command> -h`.

Global options (anywhere on the line): --world DIR (or $WB_WORLD), --agent ID (or $WB_AGENT), --json.
Exit codes: 0 ok | 1 validation errors | 2 bad input / op rejected | 3 someone else holds the lease/seam
            4 log integrity problem | 5 lock timeout
"""
import argparse
import json
import os
import sys

from . import assets as A
from . import catalog as CAT
from . import diff as D
from . import export_godot as X
from . import preview as P
from . import terrain as T
from . import validate as V
from .errors import BadInput, WBError
from .world import World, init_world


def _floats(s, n=None, name="value"):
    try:
        v = [float(x) for x in str(s).replace(" ", "").split(",") if x != ""]
    except ValueError:
        raise BadInput(f"{name} must be comma-separated numbers, got {s!r}")
    if n is not None and len(v) not in (n if isinstance(n, tuple) else (n,)):
        raise BadInput(f"{name} needs {n} numbers, got {s!r}")
    return v


def _points(s):
    pts = []
    for tok in str(s).replace(";", " ").split():
        pts.append(_floats(tok, 2, "each path point"))
    return pts


def _common(p, top=False):
    d = None if top else argparse.SUPPRESS
    p.add_argument("--world", default=d, help="world directory (default $WB_WORLD)")
    p.add_argument("--agent", default=d, help="your agent id (default $WB_AGENT)")
    p.add_argument("--json", action="store_true", default=False if top else argparse.SUPPRESS,
                   help="machine-readable JSON output")


def build_parser():
    ap = argparse.ArgumentParser(prog="wb", description="Build one game world with several agents in parallel.")
    _common(ap, top=True)
    sp = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, help_):
        p = sp.add_parser(name, help=help_, description=help_)
        _common(p)
        return p

    p = cmd("init", "create a new world (grid of regions)")
    p.add_argument("--name", default="world")
    p.add_argument("--cols", type=int, default=3)
    p.add_argument("--rows", type=int, default=2)
    p.add_argument("--region-size", type=float, default=32.0, help="metres per region side")
    p.add_argument("--origin", default="0,0", help="world x,z of region r0_0's north-west corner")
    p.add_argument("--seam-width", type=float, default=4.0, help="metres from a shared border that count as seam")
    p.add_argument("--min-clearance", type=float, default=0.25, help="min gap between solid props across borders")
    p.add_argument("--port-tolerance", type=float, default=0.5, help="max gap between path ends across a border")
    p.add_argument("--npc-per-region", type=int, default=8)
    p.add_argument("--npc-total", type=int, default=64)
    p.add_argument("--ttl", type=float, default=300, help="default lease seconds")
    p.add_argument("--seam-ttl", type=float, default=60, help="seconds an auto-taken seam lease lasts after its last op")
    p.add_argument("--asset-root", default="", help="folder that asset paths are relative to")
    p.add_argument("--scan-assets", action="store_true", help="measure every .glb under asset-root into the catalog")

    p = cmd("claim", "lease a region (and optionally a seam with a neighbour)")
    p.add_argument("region")
    p.add_argument("--ttl", type=float)
    p.add_argument("--seam-with", help="also lease the seam between REGION and this neighbour")

    p = cmd("heartbeat", "extend your region leases (and seams with --seams)")
    p.add_argument("--ttl", type=float)
    p.add_argument("--seams", action="store_true", help="also extend seam leases you hold")

    p = cmd("release", "give back a region (and your seams touching it), only seams, or everything")
    p.add_argument("region", nargs="?")
    p.add_argument("--seams-only", action="store_true")

    p = cmd("op", "submit ops to a region you hold (one op via flags, or a JSON op/batch)")
    p.add_argument("--region", help="target region (inferred from position if omitted)")
    p.add_argument("--op-id", help="idempotency key: re-sending the same op-id never duplicates")
    p.add_argument("--batch", help="file with a JSON list of ops ('-' = stdin); all-or-nothing")
    p.add_argument("--op-json", help="one op as inline JSON, e.g. '{\"type\":\"remove\",\"id\":\"e-r0_0-3\"}'")
    osp = p.add_subparsers(dest="op_type")

    def opcmd(name, help_):
        q = osp.add_parser(name, help=help_)
        _common(q)
        return q
    q = opcmd("place", "place a prop")
    q.add_argument("--asset", required=True, help="path under asset_root, or builtin:<piece>")
    q.add_argument("--pos", required=True, help="x,y,z or x,z (metres, world coords)")
    q.add_argument("--rot", type=float, default=0.0, help="rotation about Y in degrees")
    q.add_argument("--scale", type=float, default=1.0)
    q.add_argument("--footprint", help="w,d metres (default: measured from the asset)")
    q.add_argument("--height", type=float)
    q.add_argument("--tags", default="")
    q.add_argument("--not-solid", action="store_true", help="ignore for collisions (decals, small stacked props)")
    q.add_argument("--id")
    q = opcmd("move", "move/rotate an entity in the same region")
    q.add_argument("--id", required=True)
    q.add_argument("--pos")
    q.add_argument("--rot", type=float)
    for nm in ("remove", "remove_zone", "remove_path", "remove_npc"):
        q = opcmd(nm, f"{nm.replace('_', ' ')} by id")
        q.add_argument("--id", required=True)
    q = opcmd("paint_zone", "paint a rectangle of a zone/terrain type")
    q.add_argument("--zone", required=True)
    q.add_argument("--rect", required=True, help="x0,z0,x1,z1")
    q.add_argument("--id")
    q = opcmd("add_path", "add a road/footpath/rail polyline")
    q.add_argument("--points", required=True, help="'x,z x,z ...' (end exactly on a border to connect regions)")
    q.add_argument("--kind", default="footpath")
    q.add_argument("--width", type=float, default=3.0)
    q.add_argument("--tags", default="")
    q.add_argument("--id")
    q = opcmd("spawn_npc", "add an NPC spawn point (archetype is an opaque id)")
    q.add_argument("--archetype", required=True)
    q.add_argument("--pos", required=True)
    q.add_argument("--count", type=int, default=1)
    q.add_argument("--rot", type=float, default=0.0)
    q.add_argument("--tags", default="")
    q.add_argument("--id")

    p = cmd("rollback", "roll a region you hold back to an earlier seq (appends a rollback op)")
    p.add_argument("--region", required=True)
    p.add_argument("--to-seq", type=int, required=True)

    p = cmd("log", "show a region's op log")
    p.add_argument("--region", required=True)
    p.add_argument("--limit", type=int, default=50)

    p = cmd("validate", "check the whole world (bounds, collisions, assets, paths, NPC budget, style rules)")
    p.add_argument("--snapshot", help="validate a saved snapshot instead of the live world")
    p.add_argument("--rules-module", action="append", default=[], help="extra Python style-rule module")
    p.add_argument("--strict", action="store_true", help="warnings also fail (exit 1)")
    p.add_argument("--no-assets", action="store_true", help="skip asset-exists checks")
    p.add_argument("--catalog", help="external prop catalog (prop_catalog.json) whose glbs count as licensed")

    cmd("status", "who holds what, plus per-region counts")
    cmd("verify", "check every region log's hash chain")
    p = cmd("repair", "drop a torn (half-written) last line from a region log, after a backup")
    p.add_argument("--region", required=True)

    p = cmd("snapshot", "save a consistent snapshot of the whole world")
    p.add_argument("--name")
    p.add_argument("--force", action="store_true")

    p = cmd("diff", "diff two snapshots (names or paths; use 'live' for the current world)")
    p.add_argument("a")
    p.add_argument("b")

    p = cmd("preview", "render a top-down PNG")
    p.add_argument("--snapshot")
    p.add_argument("--out", help="PNG path (default <world>/preview.png)")
    p.add_argument("--px-per-m", type=float)

    p = cmd("export", "export for Godot (default: one .tscn + license manifest per region)")
    p.add_argument("--out", required=True, help="output folder (a world_build/ folder is created inside)")
    p.add_argument("--snapshot")
    p.add_argument("--format", choices=["chunks", "loader", "combined", "all", "both", "tscn", "json"],
                   default="chunks",
                   help="chunks (default): one .tscn + sidecar manifest per region; loader: JSON+GDScript; combined: one world .tscn; all: everything. Legacy aliases: tscn=combined, json=loader, both=combined+loader")
    p.add_argument("--with-loader", action="store_true", help="also write the JSON + GDScript loader")
    p.add_argument("--multimesh-threshold", type=int,
                   help="same asset this many times in a region becomes a MultiMesh (default 6, or world.json)")
    p.add_argument("--force-licenses", action="store_true",
                   help="write the export even if an asset has unknown or disallowed licensing (still reported)")
    p.add_argument("--no-copy-assets", action="store_true")
    p.add_argument("--catalog", help="external prop catalog (Graphy 2 kit prop_catalog.json): licence-checked props, "
                   "builtin:* replacement, per-prop visibility_range/multimesh; props are referenced under the "
                   "catalog's install_path (res://world_kit/), not copied. Also read from world.json `catalog`")
    p.add_argument("--no-lamp-lights", action="store_true", help="don't add SpotLight3D nodes for catalog props with a light_anchor")
    p.add_argument("--heightmap", help="16-bit little-endian .r16 terrain: entity/NPC/path y = ground + placed y. "
                   "Also read from world.json `heightmap` {r16, meta}")
    p.add_argument("--heightmap-meta", help="meta JSON for --heightmap (default: heightmap_meta.json beside the .r16)")
    p.add_argument("--heightmap-strict", action="store_true", help="fail if a point is outside the heightmap (default: clamp to the edge)")

    p = cmd("import-live", "import a player live build (in-game Build Mode JSON) as ops; re-running syncs, never duplicates")
    p.add_argument("live", help="live build JSON (schema player_build/live/1, from user://live_builds/<slot>.json)")
    p.add_argument("--prop-mode", choices=["auto", "asset", "builtin"], default="auto",
                   help="props: asset = keep the kit .glb (needs it under asset_root); builtin = placeholder "
                        "(builtin:tree/lamp/..); auto (default) = asset when the .glb is under asset_root, else builtin")
    p.add_argument("--no-sync", action="store_true", help="don't remove world entities of this build missing from the file")
    p.add_argument("--dry-run", action="store_true", help="show what would change; write nothing")
    p.add_argument("--no-backup", action="store_true", help="skip the ops.jsonl.bak-<date>-live-<time> copies")
    p.add_argument("--skip-outside", action="store_true",
                   help="leave out pieces outside the world or straddling a region border (default: refuse)")
    p.add_argument("--ttl", type=float, help="lease seconds for the regions claimed during the import")

    p = cmd("assets", "list the asset catalogue (or measure .glb files)")
    p.add_argument("--scan", action="store_true", help="measure .glb files under asset_root now")
    return ap


def _op_from_args(a):
    t = a.op_type
    op = {"type": t}
    if getattr(a, "id", None):
        op["id"] = a.id
    if t == "place":
        op.update(asset=a.asset, pos=_floats(a.pos, (2, 3), "pos"), rot_y=a.rot, scale=a.scale,
                  tags=[x for x in a.tags.split(",") if x], solid=not a.not_solid)
        if a.footprint:
            op["footprint"] = _floats(a.footprint, 2, "footprint")
        if a.height is not None:
            op["height"] = a.height
    elif t == "move":
        if a.pos:
            op["pos"] = _floats(a.pos, (2, 3), "pos")
        if a.rot is not None:
            op["rot_y"] = a.rot
    elif t == "paint_zone":
        op.update(zone=a.zone, rect=_floats(a.rect, 4, "rect"))
    elif t == "add_path":
        op.update(points=_points(a.points), kind=a.kind, width=a.width, tags=[x for x in a.tags.split(",") if x])
    elif t == "spawn_npc":
        op.update(archetype=a.archetype, pos=_floats(a.pos, (2, 3), "pos"), count=a.count, rot_y=a.rot,
                  tags=[x for x in a.tags.split(",") if x])
    if a.op_id:
        op["op_id"] = a.op_id
    return op


def _need_agent(a):
    ag = a.agent or os.environ.get("WB_AGENT")
    if not ag:
        raise BadInput("say who you are: --agent ID or export WB_AGENT=ID")
    return ag


def _rel(w, p):
    return p if os.path.isabs(p) else os.path.join(w.dir, p)


def _catalog(a, w):
    path = getattr(a, "catalog", None) or w.cfg.raw.get("catalog")
    return CAT.Catalog.load(_rel(w, path)) if path else None


def _heightmap(a, w):
    r16, meta = getattr(a, "heightmap", None), getattr(a, "heightmap_meta", None)
    if not r16:
        blk = w.cfg.raw.get("heightmap")
        if not blk:
            if meta:
                raise BadInput("--heightmap-meta needs --heightmap")
            return None
        r16, meta = blk.get("r16"), meta or blk.get("meta")
        if not r16:
            raise BadInput("world.json heightmap block needs an `r16` path")
    return T.Heightmap.load(_rel(w, r16), _rel(w, meta) if meta else None)


def _snap(w, ref):
    if ref in (None, "live"):
        return w.snapshot(write=False)
    return w.load_snapshot(ref)


def _out(a, obj, text):
    if a.json:
        print(json.dumps(obj, indent=2, sort_keys=True, default=str))
    else:
        print(text)


def _status_text(s):
    lines = [f"world {s['world']}  ({s['grid'][0]}x{s['grid'][1]} regions of {s['region_size']:g} m)  {s['dir']}",
             f"{'region':8} {'holder':20} {'expires':>8} {'seq':>5} {'ents':>5} {'paths':>5} {'npcs':>5} {'zones':>5}"]
    for rid, r in s["regions"].items():
        lines.append(f"{rid:8} {(r['holder'] or '-'):20} {(str(int(r['expires_in'])) + 's') if r['holder'] else '':>8} "
                     f"{r['head_seq']:>5} {r['entities']:>5} {r['paths']:>5} {r['npcs']:>5} {r['zones']:>5}")
    if s["seams"]:
        lines.append("seams: " + ", ".join(f"{x['seam']} ({x['holder']}, {int(x['expires_in'])}s)" for x in s["seams"]))
    else:
        lines.append("seams: none held")
    return "\n".join(lines)


def run(argv=None):
    a = build_parser().parse_args(argv)
    world_dir = a.world or os.environ.get("WB_WORLD")
    if not world_dir:
        raise BadInput("which world? pass --world DIR or export WB_WORLD=DIR")
    if a.cmd == "init":
        catalog = {}
        if a.scan_assets:
            if not a.asset_root:
                raise BadInput("--scan-assets needs --asset-root")
            catalog = {k: v for k, v in A.scan(a.asset_root).items() if v}
        w = init_world(world_dir, name=a.name, cols=a.cols, rows=a.rows, region_size=a.region_size,
                       origin=_floats(a.origin, 2, "origin"), seam_width=a.seam_width, min_clearance=a.min_clearance,
                       port_tolerance=a.port_tolerance, npc_per_region=a.npc_per_region, npc_total=a.npc_total,
                       default_ttl=a.ttl, seam_ttl=a.seam_ttl, asset_root=a.asset_root, assets=catalog)
        _out(a, {"ok": True, "dir": w.dir, "regions": w.cfg.region_ids(), "assets": len(catalog)},
             f"created world {w.cfg.name} at {w.dir}: regions {', '.join(w.cfg.region_ids())}; {len(catalog)} assets catalogued")
        return 0
    w = World(world_dir)
    if a.cmd == "claim":
        ag = _need_agent(a)
        lz = w.claim(ag, a.region, a.ttl)
        res = {"ok": True, "lease": lz}
        txt = f"{ag} holds {a.region} for {lz['expires'] - w.now():.0f}s (token {lz['token']})"
        if a.seam_with:
            s = w.claim_seam(ag, a.region, a.seam_with, a.ttl)
            res["seam"] = s
            txt += f"; seam {s['key'][5:]} too"
        _out(a, res, txt)
    elif a.cmd == "heartbeat":
        ag = _need_agent(a)
        ls = w.heartbeat(ag, a.ttl, include_seams=a.seams)
        _out(a, {"ok": True, "leases": ls}, f"extended {len(ls)} lease(s): " + ", ".join(x["key"] for x in ls))
    elif a.cmd == "release":
        ag = _need_agent(a)
        done = w.release(ag, a.region, a.seams_only)
        _out(a, {"ok": True, "released": done}, "released: " + (", ".join(done) or "nothing (you held none)"))
    elif a.cmd == "op":
        ag = _need_agent(a)
        if a.batch:
            src = sys.stdin.read() if a.batch == "-" else open(a.batch, encoding="utf-8").read()
            try:
                ops = json.loads(src)
            except json.JSONDecodeError as e:
                raise BadInput(f"--batch is not valid JSON: {e}")
        elif a.op_json:
            try:
                ops = json.loads(a.op_json)
            except json.JSONDecodeError as e:
                raise BadInput(f"--op-json is not valid JSON: {e}")
        elif a.op_type:
            ops = _op_from_args(a)
        else:
            raise BadInput("give an op: `wb op place ...`, --op-json '{...}' or --batch FILE")
        r = w.submit(ag, ops, region=a.region)
        lines = [f"{x['type']} {x.get('id') or ''} -> {r['region']} seq {x['seq']}" + (" (already applied)" if x.get("duplicate") else "")
                 for x in r["results"]]
        if r["seams"]:
            lines.append("seams held: " + ", ".join(s[5:] for s in r["seams"]))
        _out(a, dict(r, ok=True), "\n".join(lines))
    elif a.cmd == "rollback":
        r = w.rollback(_need_agent(a), a.region, a.to_seq)
        _out(a, dict(r, ok=True), f"{a.region} rolled back to seq {a.to_seq} (recorded as seq {r['head_seq']})")
    elif a.cmd == "log":
        recs = w.records(a.region)[-a.limit:] if a.limit > 0 else w.records(a.region)
        _out(a, {"region": a.region, "records": recs},
             "\n".join(f"{r['seq']:>5} {r['agent']:16} {r['type']:12} {json.dumps(r['args'], sort_keys=True)[:120]}" for r in recs)
             or "(empty)")
    elif a.cmd == "validate":
        snap = _snap(w, a.snapshot)
        issues = V.validate_snapshot(w, snap, a.rules_module, check_assets=not a.no_assets,
                                     include_integrity=a.snapshot is None, catalog=_catalog(a, w))
        s = V.summarize(issues)
        fail = s["errors"] > 0 or (a.strict and s["warnings"] > 0)
        txt = [f"{i['severity'].upper():7} {i['rule']:22} {i.get('region') or '':6} {i['message']}" for i in issues]
        txt.append(f"{'FAIL' if fail else 'OK'}: {s['errors']} error(s), {s['warnings']} warning(s)")
        _out(a, dict(s, ok=not fail, issues=issues), "\n".join(txt))
        return 1 if fail else 0
    elif a.cmd == "status":
        s = w.status()
        _out(a, s, _status_text(s))
    elif a.cmd == "verify":
        v = w.verify()
        bad = {k: x for k, x in v.items() if not x["ok"]}
        _out(a, {"ok": not bad, "regions": v},
             "\n".join(f"{k}: {'ok seq ' + str(x['head_seq']) if x['ok'] else 'BROKEN ' + x['error']}" for k, x in v.items()))
        return 4 if bad else 0
    elif a.cmd == "repair":
        bak = w.repair(a.region)
        _out(a, {"ok": True, "backup": bak}, f"repaired {a.region}; backup {bak}" if bak else f"{a.region} needed no repair")
    elif a.cmd == "snapshot":
        s = w.snapshot(name=a.name, force=a.force)
        heads = {k: r["head_seq"] for k, r in s["regions"].items()}
        _out(a, {"ok": True, "name": s["name"], "path": s["path"], "heads": heads}, f"snapshot {s['name']} -> {s['path']}")
    elif a.cmd == "diff":
        d = D.diff_snapshots(_snap(w, a.a), _snap(w, a.b))
        _out(a, d, D.diff_markdown(d))
    elif a.cmd == "preview":
        snap = _snap(w, a.snapshot)
        holders = {k: r["holder"] for k, r in w.status()["regions"].items()} if not a.snapshot else None
        out = a.out or os.path.join(w.dir, "preview.png")
        r = P.render(snap, w.cfg, out, px_per_m=a.px_per_m, holders=holders)
        _out(a, dict(r, ok=True), f"wrote {r['path']} ({r['width']}x{r['height']})")
    elif a.cmd == "export":
        snap = _snap(w, a.snapshot)
        m = X.export(snap, w.cfg, a.out, copy_assets=not a.no_copy_assets, formats=a.format,
                     with_loader=a.with_loader, multimesh_threshold=a.multimesh_threshold,
                     force_licenses=a.force_licenses, catalog=_catalog(a, w), heightmap=_heightmap(a, w),
                     heightmap_strict=a.heightmap_strict, lamp_lights=not a.no_lamp_lights)
        nchunks = len(m.get("chunks") or [])
        extra = f"; {nchunks} chunk(s)" if nchunks else ""
        if m.get("catalog"):
            extra += f"; catalog {m['catalog']['kit'] or m['catalog']['path']}: {sum(m['catalog']['used'].values())} kit prop(s)"
        if m.get("heightmap"):
            extra += f"; snapped to terrain (y {m['heightmap']['y_range'][0]:.2f}..{m['heightmap']['y_range'][1]:.2f})" \
                if m["heightmap"]["y_range"] else "; terrain loaded"
        if m.get("assets_missing"):
            extra += f"; MISSING assets: {', '.join(m['assets_missing'])}"
        _out(a, dict(m, ok=True), f"exported {m['counts']} to {os.path.join(a.out, 'world_build')}" + extra)
    elif a.cmd == "import-live":
        from . import live_import as LI
        ag = a.agent or os.environ.get("WB_AGENT") or "player"
        r = LI.import_live(w, a.live, agent=ag, prop_mode=a.prop_mode, sync=not a.no_sync, dry_run=a.dry_run,
                           backup=not a.no_backup, skip_outside=a.skip_outside, ttl=a.ttl)
        if a.dry_run:
            txt = (f"dry run: build {r['build_id']} ({r['pieces']} pieces): would place {r['to_place']}, remove "
                   f"{r['to_remove']}, keep {r['unchanged']} unchanged")
        else:
            txt = (f"imported build {r['build_id']} as {ag}: placed {r.get('placed', 0)}, removed {r.get('removed', 0)}, "
                   f"unchanged {r['unchanged']}" + "".join(f"\n  {rid}: +{x['placed']} -{x['removed']} (seq {x.get('head_seq', '-')})"
                                                          for rid, x in r["regions"].items()))
            if r["backups"]:
                txt += "\n  backups: " + ", ".join(r["backups"])
        if r["skipped"]:
            txt += "\n  skipped: " + "; ".join(f"{u['id']} ({u['reason']})" for u in r["skipped"])
        _out(a, r, txt)
    elif a.cmd == "assets":
        cat = A.scan(w.cfg.asset_root) if a.scan else w.cfg.assets
        _out(a, {"asset_root": w.cfg.asset_root, "assets": cat},
             "\n".join(f"{k:60} {v.get('footprint')} h={v.get('height')}" for k, v in sorted(cat.items())) or "(catalogue empty)")
    return 0


def main(argv=None):
    as_json = "--json" in (argv if argv is not None else sys.argv[1:])
    try:
        return run(argv)
    except WBError as e:
        if as_json:
            print(json.dumps(dict(e.to_dict(), ok=False), indent=2, default=str))
        print(f"wb: error: {e.message}", file=sys.stderr)
        return e.exit_code
    except OSError as e:
        print(f"wb: error: {e}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
