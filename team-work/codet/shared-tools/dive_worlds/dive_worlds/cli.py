"""dive-gen command line. Exit codes: 0 ok | 1 validation/build failure | 2 bad input | 3 environment."""
import argparse
import json
import os
import shutil
import sys

from . import __version__
from . import data as D
from .generator import GenError, generate, keyword_profile
from .validate import validate, errors

MARKER = ".dive_gen_out"
OWNED = ["maps", "wb_world", "godot_export"]


class BadInput(Exception):
    pass


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise BadInput(f"file not found: {path}")
    except json.JSONDecodeError as e:
        raise BadInput(f"{path} is not valid JSON: {e}")


def _dump(obj, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False)
        f.write("\n")


def _prep_out(out, force):
    if os.path.exists(os.path.join(out, "world.json")):
        if not force:
            raise BadInput(f"{out} already has a world.json; pick a new --out or pass --force")
        if not os.path.exists(os.path.join(out, MARKER)):
            raise BadInput(f"{out} was not written by dive-gen (no {MARKER}); refusing to overwrite")
        for sub in OWNED:          # only our own rebuildable sub-folders
            p = os.path.join(out, sub)
            if os.path.isdir(p):
                shutil.rmtree(p)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, MARKER), "w") as f:
        f.write("written by dive-gen; safe to regenerate\n")


def _kw(s):
    if s is None:
        return None
    parts = [p for p in s.replace(" ", ",").split(",") if p]
    return parts


def _flavor_client(a):
    from .flavor import make_client
    return make_client(a.flavor, model=a.model, base_url=a.base_url, key_env=a.key_env, api_key_file=a.api_key_file,
                       timeout=a.timeout, mock_scenario=a.mock_scenario)


def _add_flavor_args(p, required=False):
    p.add_argument("--flavor" if not required else "--provider", dest="flavor", required=required, default=None,
                   help="LLM flavour pass provider: mock | grok | hf | openrouter | together | fireworks | groq | local")
    p.add_argument("--model")
    p.add_argument("--base-url")
    p.add_argument("--key-env", help="env var holding the key (default: the preset's, e.g. XAI_API_KEY); value never printed")
    p.add_argument("--api-key-file")
    p.add_argument("--timeout", type=float, default=60.0)
    p.add_argument("--mock-scenario", default="ok", help="mock flavour: ok | malformed | banned | long")


def cmd_generate(a, out_json):
    from . import report as R
    world = generate(seed=a.seed, rank=a.rank, theme=a.theme, floors=a.floors, keywords=_kw(a.keywords))
    _prep_out(a.out, a.force)
    files = []
    flav_rep = None
    if a.flavor:
        from .flavor import flavor
        client, info = _flavor_client(a)
        world, flav_rep = flavor(world, client, info)
    issues = validate(world)
    wp = os.path.join(a.out, "world.json")
    _dump(world, wp)
    files.append(wp)
    if not a.no_png:
        from .floormap import render_all
        files += render_all(world, os.path.join(a.out, "maps"))
    wb = None
    if a.wb or a.wb_build or a.godot_export:
        from . import export_wb as E
        plan = E.layout(world)
        files.append(E.write_layout(plan, os.path.join(a.out, "wb_layout.json")))
        if a.wb_build or a.godot_export:
            wb = E.build(plan, os.path.join(a.out, "wb_world"), preview_png=os.path.join(a.out, "wb_preview.png"),
                         export_dir=os.path.join(a.out, "godot_export") if a.godot_export else None)
            files.append(wb["preview_png"])
    rep = R.build_report(world, issues, files, wb=wb, flavor=flav_rep)
    md, js = os.path.join(a.out, "report.md"), os.path.join(a.out, "report.json")
    rep["files"] += [md, js]
    R.write(rep, world, md, js)
    summary = {"ok": rep["ok"], "id": world["id"], "name": world["name"], "rank": world["rank"], "theme": world["theme"],
               "stats": world["stats"], "errors": rep["validation"]["errors"], "report": md}
    if out_json:
        print(json.dumps(summary))
    else:
        print(f"DIVE-GEN {'PASS' if rep['ok'] else 'FAIL'} {world['id']} '{world['name']}' rank={world['rank']} "
              f"floors={world['floors_count']} rooms={world['stats']['rooms']} errors={rep['validation']['errors']} report={md}")
    return 0 if rep["ok"] else 1


def cmd_keywords(a, out_json):
    p = keyword_profile(a.words)
    if out_json:
        print(json.dumps(p))
    else:
        print(f"gate code: {p['gate_code']}  ->  theme={p['theme']} rank={p['rank']} (level {p['level_delta']:+d})")
        for s in p["slots"]:
            print(f"  slot {s['slot']}: {s['word']}" + ("" if s["known"] else f"  (unknown, mapped by hash to '{s['mapped_to']}')"))
        print(f"  population x{p['population']}, light={p['light']}, enemy bias={p['enemy_bias']}, rules={p['rules']}")
    return 0


def cmd_list(a, out_json):
    what = a.what
    obj = {"themes": {k: {"label": v["label"], "tone": v["tone"], "blurb": v["blurb"]} for k, v in D.THEMES.items()},
           "ranks": D.RANK_RULES, "archetypes": D.ARCHETYPES,
           "keywords": {str(k): sorted(v) for k, v in D.KEYWORDS.items()}}[what]
    if out_json:
        print(json.dumps(obj))
    elif what == "themes":
        for k, v in obj.items():
            print(f"{k:22s} {v['label']} ({v['tone']}): {v['blurb']}")
    elif what == "ranks":
        for k, v in obj.items():
            print(f"{k}: floors={v['floors']} grid={v['grid']} rooms={v['rooms']} levels={v['level']} boss_phases={v['boss_phases']} "
                  f"red_gate={v['red_gate_chance']}")
    elif what == "archetypes":
        for k, v in obj.items():
            print(f"{k:10s} {v['label']}: {v['pattern']}")
    else:
        for k, v in obj.items():
            print(f"slot {k}: {', '.join(v)}")
    return 0


def cmd_validate(a, out_json):
    w = _load(a.file)
    iss = validate(w)
    e = errors(iss)
    if out_json:
        print(json.dumps({"ok": not e, "issues": iss}))
    else:
        for i in iss:
            print(f"{i['level']:7s} {i['code']}: {i['message']}")
        print(f"VALIDATE {'PASS' if not e else 'FAIL'} errors={len(e)} warnings={len(iss) - len(e)}")
    return 0 if not e else 1


def cmd_map(a, out_json):
    from .floormap import render_all
    w = _load(a.file)
    if errors(validate(w)):
        raise BadInput(f"{a.file} has validation errors; run dive-gen validate")
    paths = render_all(w, a.out)
    print(json.dumps({"ok": True, "pngs": paths}) if out_json else "\n".join(paths))
    return 0


def cmd_wb(a, out_json):
    from . import export_wb as E
    w = _load(a.file)
    if errors(validate(w)):
        raise BadInput(f"{a.file} has validation errors; run dive-gen validate")
    plan = E.layout(w, region_size=a.region_size)
    res = {"layout": None}
    if a.layout:
        res["layout"] = E.write_layout(plan, a.layout)
    if a.world:
        if os.path.exists(os.path.join(a.world, "world.json")):
            raise BadInput(f"a world_build world already exists at {a.world}; pick a new --world")
        b = E.build(plan, a.world, agent=a.agent, preview_png=a.preview, export_dir=a.godot_export)
        res.update({k: v for k, v in b.items() if k != "issues"})
    if not a.layout and not a.world:
        raise BadInput("give --layout FILE and/or --world DIR")
    ok = not res.get("errors")
    print(json.dumps(res, default=str) if out_json else
          f"WB {'PASS' if ok else 'FAIL'} ops={plan['ops_total']} errors={len(res.get('errors', []))} "
          f"warnings={len(res.get('warnings', []))} world={res.get('world_dir')} layout={res.get('layout')}")
    return 0 if ok else 1


def cmd_flavor(a, out_json):
    from .flavor import flavor
    w = _load(a.file)
    client, info = _flavor_client(a)
    nw, rep = flavor(w, client, info)
    iss = validate(nw)
    _dump(nw, a.out)
    with open(os.path.splitext(a.out)[0] + ".flavor_report.json", "w") as f:
        json.dump(rep, f, indent=1)
    ok = not errors(iss) and rep["accepted"] > 0
    print(json.dumps({"ok": ok, **{k: rep[k] for k in ("provider", "model", "calls", "accepted", "tokens")},
                      "rejected": len(rep["rejected"]), "batch_errors": len(rep["batch_errors"]), "out": a.out})
          if out_json else
          f"FLAVOR {'PASS' if ok else 'FAIL'} provider={rep['provider']} model={rep['model']} accepted={rep['accepted']} "
          f"rejected={len(rep['rejected'])} unusable={len(rep['batch_errors'])} out={a.out}")
    return 0 if ok else 1


def cmd_demo(a, out_json):
    """Showcase set: one world per required theme + a keyword world, maps for all, world_build for the campus mirror."""
    from .floormap import render_all
    from . import export_wb as E
    a.out = os.path.abspath(a.out)
    os.makedirs(a.out, exist_ok=True)
    specs = [("cyber_ruin", "B", 11, None), ("floating_archipelago", "C", 5, None), ("tower_floor", "A", 3, None),
             ("campus_mirror", "C", 2026, None), ("neon_night_market", "S", 8, None), (None, None, None, "mirrored,restless,clock")]
    rows = []
    for th, rk, sd, kw in specs:
        w = generate(seed=sd, rank=rk, theme=th, keywords=_kw(kw))
        iss = validate(w)
        d = os.path.join(a.out, w["id"])
        if os.path.exists(os.path.join(d, "world.json")) and not a.force:
            raise BadInput(f"{d} exists; pass --force")
        _prep_out(d, True)
        _dump(w, os.path.join(d, "world.json"))
        pngs = render_all(w, os.path.join(d, "maps"))
        wb = None
        if th == "campus_mirror":
            plan = E.layout(w)
            E.write_layout(plan, os.path.join(d, "wb_layout.json"))
            wb = E.build(plan, os.path.join(d, "wb_world"), preview_png=os.path.join(d, "wb_preview.png"),
                         export_dir=os.path.join(d, "godot_export"))
        from . import report as R
        rep = R.build_report(w, iss, [os.path.join(d, "world.json")] + pngs, wb=wb, command="demo")
        R.write(rep, w, os.path.join(d, "report.md"), os.path.join(d, "report.json"))
        rows.append({"id": w["id"], "name": w["name"], "rank": w["rank"], "theme": w["theme"], "errors": len(errors(iss)),
                     "card": pngs[-1], "wb_errors": len(wb["errors"]) if wb else None})
    md = ["# dive-gen demo set", "", "| world | rank | theme | errors | card |", "|---|---|---|---|---|"]
    md += [f"| {r['name']} (`{r['id']}`) | {r['rank']} | {r['theme']} | {r['errors']} | `{r['card']}` |" for r in rows]
    with open(os.path.join(a.out, "DEMO_INDEX.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    _dump({"worlds": rows}, os.path.join(a.out, "DEMO_INDEX.json"))
    ok = all(r["errors"] == 0 and not r["wb_errors"] for r in rows)
    print(json.dumps({"ok": ok, "worlds": rows}) if out_json else f"DEMO {'PASS' if ok else 'FAIL'} worlds={len(rows)} index={a.out}/DEMO_INDEX.md")
    return 0 if ok else 1


def build_parser():
    p = argparse.ArgumentParser(prog="dive-gen", description="Seeded anime/manhwa-pattern Dive world generator (White Hat, Black Tricks).")
    p.add_argument("--version", action="version", version=f"dive-gen {__version__}")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate", help="generate a world (+ maps, report, optional world_build / Godot export)")
    g.add_argument("--seed", type=int)
    g.add_argument("--rank", help="E D C B A S (default C, or from keywords)")
    g.add_argument("--theme", help="see `dive-gen list themes`")
    g.add_argument("--floors", type=int)
    g.add_argument("--keywords", help=".hack-style three-word gate code, e.g. rusted,boiling,giant")
    g.add_argument("--out", required=True)
    g.add_argument("--force", action="store_true", help="overwrite a previous dive-gen output folder")
    g.add_argument("--no-png", action="store_true")
    g.add_argument("--wb", action="store_true", help="also write wb_layout.json")
    g.add_argument("--wb-build", action="store_true", help="build the world_build world, validate it and render its preview")
    g.add_argument("--godot-export", action="store_true", help="--wb-build plus world_build's Godot chunk export")
    _add_flavor_args(g)
    k = sub.add_parser("keywords", help="show what a three-word gate code maps to")
    k.add_argument("words", nargs=3)
    li = sub.add_parser("list", help="list themes | ranks | archetypes | keywords")
    li.add_argument("what", choices=["themes", "ranks", "archetypes", "keywords"])
    v = sub.add_parser("validate", help="validate a world.json")
    v.add_argument("file")
    m = sub.add_parser("map", help="render PNG floor maps + world card for a world.json")
    m.add_argument("file")
    m.add_argument("--out", required=True)
    wb = sub.add_parser("wb", help="world_build layout / build for a world.json")
    wb.add_argument("file")
    wb.add_argument("--layout", help="write the layout plan JSON here")
    wb.add_argument("--world", help="build a world_build world in this NEW folder")
    wb.add_argument("--preview", help="PNG preview path (with --world)")
    wb.add_argument("--godot-export", help="Godot export folder (with --world)")
    wb.add_argument("--agent", default="dive_gen")
    wb.add_argument("--region-size", type=float, default=40.0)
    fl = sub.add_parser("flavor", help="LLM flavour pass on a world.json (mechanics untouched)")
    fl.add_argument("file")
    fl.add_argument("--out", required=True)
    _add_flavor_args(fl, required=True)
    de = sub.add_parser("demo", help="write the showcase set")
    de.add_argument("--out", required=True)
    de.add_argument("--force", action="store_true")
    return p


def main(argv=None):
    p = build_parser()
    try:
        a = p.parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    out_json = a.json
    try:
        return {"generate": cmd_generate, "keywords": cmd_keywords, "list": cmd_list, "validate": cmd_validate,
                "map": cmd_map, "wb": cmd_wb, "flavor": cmd_flavor, "demo": cmd_demo}[a.cmd](a, out_json)
    except (BadInput, GenError) as e:
        print(f"dive-gen: error: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        from .flavor import FlavorInputError, FlavorEnvError
        name = type(e).__name__
        if isinstance(e, FlavorInputError) or name in ("BadInput", "OpRejected"):
            print(f"dive-gen: error: {e}", file=sys.stderr)
            return 2
        if isinstance(e, (FlavorEnvError, EnvironmentError)):
            print(f"dive-gen: environment: {e}", file=sys.stderr)
            return 3
        raise


if __name__ == "__main__":
    sys.exit(main())
