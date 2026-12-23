#!/usr/bin/env python3
"""skate-pipe: seeded skateboard path testing + deterministic Godot Animation generation (White Hat, Black Tricks).

  skate_pipeline.py scan        --out scan.json   [--slice DIR] [--kit DIR] [--thresholds FILE]
  skate_pipeline.py graph       --scan scan.json --out skate_graph.json [--preview-dir DIR]
  skate_pipeline.py run         --scan scan.json --graph skate_graph.json --out-dir DIR [--k 8] [--bands slow,med,fast]
                                [--kinds grind,gap,...] [--domains harbor_end,valley] [--limit N] [--telemetry showcase|all|none]
  skate_pipeline.py export-anim --scan scan.json --telemetry DIR/telemetry --out-dir DIR/anim [--report DIR/skate_report.json]
  skate_pipeline.py pipeline    --out-dir DIR [--k 8] [--godot BIN] [...]   (all stages end to end + summary.md)
  skate_pipeline.py verify-godot --anim DIR/anim --godot BIN [--scratch /tmp/skate_gen_verify]
                                (clean scratch project: import, load + play + seek every clip, 0 errors / 0 warnings)

Exit codes: 0 ok, 1 pipeline ran but failed a gate (--fail-under / missing data), 2 bad input (paths, arguments).
Reads godot_slice/ and the world kit read-only; never writes outside --out / --out-dir.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from skatepipe import __version__, anim_gen, graph as graph_mod, pipeline, scanner  # noqa: E402

EXIT_OK, EXIT_FAIL, EXIT_USAGE = 0, 1, 2


class UsageError(Exception):
    pass


def _need_file(p, what):
    if not p or not os.path.isfile(p):
        raise UsageError("%s not found: %s" % (what, p))
    return p


def _need_dir(p, what, marker=None):
    if not p or not os.path.isdir(p):
        raise UsageError("%s not found: %s" % (what, p))
    if marker and not os.path.exists(os.path.join(p, marker)):
        raise UsageError("%s does not look right (missing %s): %s" % (what, marker, p))
    return p


def _load(p):
    with open(_need_file(p, "input")) as f:
        return json.load(f)


def _csv(s, allowed=None):
    if not s:
        return None
    vals = [v.strip() for v in s.split(",") if v.strip()]
    if allowed:
        bad = [v for v in vals if v not in allowed]
        if bad:
            raise UsageError("unknown value(s) %s (allowed: %s)" % (",".join(bad), ",".join(sorted(allowed))))
    return vals


def _sources(args):
    sl = None if args.no_harbor else _need_dir(args.slice, "--slice", "scripts/town_data.gd")
    kit = None if args.no_valley else _need_dir(args.kit, "--kit", "terrain/valley_heightmap.r16")
    if not sl and not kit:
        raise UsageError("nothing to scan (both --no-harbor and --no-valley)")
    if args.thresholds:
        _need_file(args.thresholds, "--thresholds")
    return sl, kit


def cmd_scan(args):
    sl, kit = _sources(args)
    sc = scanner.scan(sl, kit, args.thresholds)
    pipeline.write_json(args.out, sc)
    print(json.dumps({"scan": args.out, "counts": sc["counts"]}))
    return EXIT_OK


def cmd_graph(args):
    sc = _load(args.scan)
    worlds = pipeline.load_worlds(sc, args.slice, args.kit)
    gr = graph_mod.build(sc, args.slice, args.kit, worlds)
    pipeline.write_json(args.out, gr)
    if args.preview_dir:
        os.makedirs(args.preview_dir, exist_ok=True)
        for d in gr["domains"]:
            graph_mod.preview_png(gr, d, os.path.join(args.preview_dir, "skate_graph_%s.png" % d))
    print(json.dumps({"graph": args.out, **{d: {"nodes": len(v["nodes"]), "edges": len(v["edges"]),
                                                  "unreachable": len(v["reachability"]["unreachable_feature_edges"])} for d, v in gr["domains"].items()}}))
    return EXIT_OK


def _run_args(args):
    if args.k < 1 or args.k > 64:
        raise UsageError("--k must be 1..64")
    bands = tuple(_csv(args.bands, {"slow", "med", "fast"}) or ("slow", "med", "fast"))
    kinds = _csv(args.kinds, set(pipeline.runner.MANEUVERS_BY_KIND))
    domains = _csv(args.domains, {"harbor_end", "valley"})
    if args.telemetry not in ("showcase", "all", "none"):
        raise UsageError("--telemetry must be showcase|all|none")
    return bands, kinds, domains


def cmd_run(args):
    sc, gr = _load(args.scan), _load(args.graph)
    bands, kinds, domains = _run_args(args)
    worlds = pipeline.load_worlds(sc, args.slice, args.kit)
    rep = pipeline.run_suite(sc, gr, worlds, args.out_dir, args.k, bands, kinds, args.limit, domains, args.telemetry,
                             progress=(lambda m: print(m, file=sys.stderr)) if args.verbose else None)
    print(json.dumps({"runs": rep["runs"], "outcomes": rep["outcomes"], "pass_rate": rep["pass_rate"]}))
    if args.fail_under is not None and rep["pass_rate"] < args.fail_under:
        return EXIT_FAIL
    return EXIT_OK


def cmd_export(args):
    sc = _load(args.scan)
    _need_file(os.path.join(args.telemetry, "index.json"), "telemetry index")
    rep = _load(args.report) if args.report else None
    worlds = pipeline.load_worlds(sc, args.slice, args.kit)
    man = pipeline.export_anim(sc, worlds, args.telemetry, args.out_dir, rep)
    print(json.dumps({"clips": len(man["clips"]), "out_dir": args.out_dir}))
    return EXIT_OK if man["clips"] else EXIT_FAIL


def _godot_busy():
    import subprocess
    try:
        out = subprocess.run(["pgrep", "-af", "godot"], capture_output=True, text=True).stdout
    except FileNotFoundError:
        return False
    return any("pgrep" not in l and "skate_pipeline" not in l for l in out.splitlines() if l.strip())


def _verify(anim, godot, scratch, out_json=None, force=False):
    _need_file(godot, "--godot")
    _need_file(os.path.join(anim, "skate_clips.json"), "clip manifest")
    if _godot_busy() and not force:
        res = {"ok": None, "skipped": "another Godot process is running (use --force to verify anyway)"}
    else:
        res = pipeline.godot_verify(anim, godot, scratch)
    if out_json:
        pipeline.write_json(out_json, res)
    return res


def cmd_verify(args):
    res = _verify(args.anim, args.godot, args.scratch, args.out, args.force)
    print(json.dumps({k: res.get(k) for k in ("ok", "skipped", "verify", "godot")}))
    return EXIT_OK if res.get("ok") else EXIT_FAIL


def cmd_pipeline(args):
    sl, kit = _sources(args)
    bands, kinds, domains = _run_args(args)
    out = args.out_dir
    os.makedirs(out, exist_ok=True)
    t0 = time.time()
    sc = scanner.scan(sl, kit, args.thresholds)
    pipeline.write_json(os.path.join(out, "scan.json"), sc)
    worlds = pipeline.load_worlds(sc, sl, kit)
    gr = graph_mod.build(sc, sl, kit, worlds)
    pipeline.write_json(os.path.join(out, "skate_graph.json"), gr)
    for d in gr["domains"]:
        graph_mod.preview_png(gr, d, os.path.join(out, "skate_graph_%s.png" % d))
    rep = pipeline.run_suite(sc, gr, worlds, out, args.k, bands, kinds, args.limit, domains, "showcase" if args.telemetry == "none" else args.telemetry,
                             progress=(lambda m: print(m, file=sys.stderr)) if args.verbose else None)
    man = pipeline.export_anim(sc, worlds, os.path.join(out, "telemetry"), os.path.join(out, "anim"), rep)
    gv = None
    if args.godot:
        gv = _verify(os.path.join(out, "anim"), args.godot, args.scratch, os.path.join(out, "godot_verify.json"), args.force)
    summary = pipeline.summary_md(sc, gr, rep, man, time.time() - t0, gv)
    with open(os.path.join(out, "summary.md"), "w", newline="\n") as f:
        f.write(summary)
    print(json.dumps({"out_dir": out, "runs": rep["runs"], "pass_rate": rep["pass_rate"], "clips": len(man["clips"]),
                      "godot_ok": gv.get("ok") if gv else None}))
    if gv is not None and gv.get("ok") is False:
        return EXIT_FAIL
    if args.fail_under is not None and rep["pass_rate"] < args.fail_under:
        return EXIT_FAIL
    return EXIT_OK


def build_parser():
    p = argparse.ArgumentParser(prog="skate-pipe", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version="skate-pipe %s" % __version__)
    sub = p.add_subparsers(dest="cmd")

    def src(sp):
        sp.add_argument("--slice", default=pipeline.DEFAULT_SLICE, help="godot_slice dir (read-only)")
        sp.add_argument("--kit", default=pipeline.DEFAULT_KIT, help="world kit dir (read-only)")
        sp.add_argument("--no-harbor", action="store_true")
        sp.add_argument("--no-valley", action="store_true")
        sp.add_argument("--thresholds", default=None)

    def runopts(sp):
        sp.add_argument("--k", type=int, default=8, help="seeds per edge x maneuver x band (doc default 8)")
        sp.add_argument("--bands", default="slow,med,fast")
        sp.add_argument("--kinds", default=None)
        sp.add_argument("--domains", default=None)
        sp.add_argument("--limit", type=int, default=None)
        sp.add_argument("--telemetry", default="showcase")
        sp.add_argument("--fail-under", type=float, default=None, help="exit 1 if suite pass rate is below this")
        sp.add_argument("-v", "--verbose", action="store_true")

    s = sub.add_parser("scan", help="S0 mesh / terrain scan")
    src(s)
    s.add_argument("--out", required=True)
    s.set_defaults(fn=cmd_scan)
    s = sub.add_parser("graph", help="S1 skate path graph")
    s.add_argument("--scan", required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--preview-dir", default=None)
    s.add_argument("--slice", default=pipeline.DEFAULT_SLICE)
    s.add_argument("--kit", default=pipeline.DEFAULT_KIT)
    s.set_defaults(fn=cmd_graph)
    s = sub.add_parser("run", help="S2/S3 seeded maneuver suite + telemetry")
    s.add_argument("--scan", required=True)
    s.add_argument("--graph", required=True)
    s.add_argument("--out-dir", required=True)
    s.add_argument("--slice", default=pipeline.DEFAULT_SLICE)
    s.add_argument("--kit", default=pipeline.DEFAULT_KIT)
    runopts(s)
    s.set_defaults(fn=cmd_run)
    s = sub.add_parser("export-anim", help="S4 Godot Animation .tres clips")
    s.add_argument("--scan", required=True)
    s.add_argument("--telemetry", required=True)
    s.add_argument("--out-dir", required=True)
    s.add_argument("--report", default=None)
    s.add_argument("--slice", default=pipeline.DEFAULT_SLICE)
    s.add_argument("--kit", default=pipeline.DEFAULT_KIT)
    s.set_defaults(fn=cmd_export)
    s = sub.add_parser("pipeline", help="all stages end to end")
    src(s)
    runopts(s)
    s.add_argument("--out-dir", required=True)
    s.add_argument("--godot", default=None, help="Godot 4.7 binary: verify the clips in a clean scratch project")
    s.add_argument("--scratch", default="/tmp/skate_gen_verify")
    s.add_argument("--force", action="store_true", help="verify even if another Godot process is running")
    s.set_defaults(fn=cmd_pipeline)
    s = sub.add_parser("verify-godot", help="load + play every clip in a clean scratch Godot project")
    s.add_argument("--anim", required=True)
    s.add_argument("--godot", required=True)
    s.add_argument("--scratch", default="/tmp/skate_gen_verify")
    s.add_argument("--out", default=None)
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_verify)
    return p


def main(argv=None):
    p = build_parser()
    try:
        args = p.parse_args(argv)
    except SystemExit as e:
        return EXIT_USAGE if e.code not in (0, None) else EXIT_OK
    if not getattr(args, "fn", None):
        p.print_help()
        return EXIT_USAGE
    try:
        return args.fn(args)
    except UsageError as e:
        print("skate-pipe: error: %s" % e, file=sys.stderr)
        return EXIT_USAGE
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print("skate-pipe: error: %s" % e, file=sys.stderr)
        return EXIT_USAGE


if __name__ == "__main__":
    sys.exit(main())
