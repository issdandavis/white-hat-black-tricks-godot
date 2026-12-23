"""`npc` command line: new, validate, simulate, inspect, diff, archetypes, schema, export-godot.

Exit codes: 0 ok · 1 validation failed / behavior changed (diff) · 2 bad input or usage.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any, List, Optional

from . import __version__
from .definition import (SCHEMA_PATH, cross_check, expand_sources, instantiate_archetype, list_archetypes,
                         load_definitions, validate_definition)
from .errors import DefinitionError, NpcError
from .world import DEFAULT_WORLD_PATH, WORLD_SCHEMA_PATH, World

PROG = "npc"


class UsageError(Exception):
    pass


def _err(msg: str) -> None:
    print(f"{PROG}: error: {msg}", file=sys.stderr)


def _world(arg: Optional[str], default_builtin: bool) -> Optional[World]:
    if arg is None:
        return World.load() if default_builtin else None
    if arg == "builtin":
        return World.load()
    return World.load(arg)


def backup(path: Path) -> Optional[Path]:
    """Copy an existing file to <name>.bak-YYYY-MM-DD-HHMMSS before it is overwritten."""
    if not path.exists():
        return None
    dst = path.with_name(f"{path.name}.bak-{time.strftime('%Y-%m-%d-%H%M%S')}")
    shutil.copy2(path, dst)
    return dst


def write_out(path: Path, text: str, force: bool) -> None:
    if path.exists() and not force:
        raise UsageError(f"{path} exists; pass --force to overwrite (a .bak copy is kept)")
    path.parent.mkdir(parents=True, exist_ok=True)
    b = backup(path)
    if b:
        print(f"backed up {path} -> {b.name}", file=sys.stderr)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def _parse_value(raw: str) -> Any:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def _kv(items: List[str], what: str) -> dict:
    out = {}
    for it in items or []:
        if "=" not in it:
            raise UsageError(f"{what} expects KEY=VALUE, got {it!r}")
        k, v = it.split("=", 1)
        out[k.strip()] = v
    return out


# ---------------------------------------------------------------- commands
def cmd_new(a) -> int:
    params = _kv(a.param, "--param")
    sets = {k: _parse_value(v) for k, v in _kv(a.set, "--set").items()}
    w = _world(a.world, False)
    d = instantiate_archetype(a.archetype, a.id, a.name, params=params, overrides=sets, world=w)
    d["meta"] = {**d.get("meta", {}), "scaffolded_by": f"npc new --archetype {a.archetype}", "tool_version": __version__}
    text = json.dumps(d, indent=2, ensure_ascii=False) + "\n"
    if a.out in (None, "-"):
        sys.stdout.write(text)
    else:
        write_out(Path(a.out), text, a.force)
        print(f"wrote {a.out} (archetype {a.archetype}, valid{' against world ' + w.id if w else ''})")
    return 0


def cmd_validate(a) -> int:
    w = _world(a.world, False)
    files = expand_sources(a.paths)
    report = []
    n_err = 0
    n_warn = 0
    loaded = []
    for f in files:
        issues = validate_definition(f, w)
        errs = [i for i in issues if i.severity == "error"]
        warns = [i for i in issues if i.severity == "warning"]
        n_err += len(errs)
        n_warn += len(warns)
        report.append({"file": str(f), "ok": not errs and not (a.strict and warns),
                       "errors": [{"path": i.path, "message": i.message} for i in errs],
                       "warnings": [{"path": i.path, "message": i.message} for i in warns]})
        if not errs:
            try:
                loaded.extend(load_definitions([f]))
            except DefinitionError:
                pass
    set_warn = [str(i) for i in cross_check(loaded)] if len(loaded) > 1 else []
    ids = [d["id"] for d in loaded]
    dups = sorted({i for i in ids if ids.count(i) > 1})
    if dups:
        n_err += 1
    ok = n_err == 0 and not (a.strict and (n_warn or set_warn))
    if a.json:
        print(json.dumps({"ok": ok, "world": w.id if w else None, "files": report, "set_warnings": set_warn,
                          "duplicate_ids": dups}, indent=2))
    else:
        for r in report:
            mark = "OK  " if r["ok"] else "FAIL"
            print(f"{mark} {r['file']}")
            for e in r["errors"]:
                print(f"     error   {e['path']}: {e['message']}")
            for e in r["warnings"]:
                print(f"     warning {e['path']}: {e['message']}")
        for s in set_warn:
            print(f"     set     {s}")
        if dups:
            print(f"FAIL duplicate NPC ids across files: {', '.join(dups)}")
        print(f"{len(files)} file(s), {n_err} error(s), {n_warn} warning(s){' [strict]' if a.strict else ''}"
              f"{' · world ' + w.id if w else ' · no world check (pass --world)'}")
    return 0 if ok else 1


def cmd_simulate(a) -> int:
    from .dialogue import CommandLLMBackend
    from .report import day_in_the_life
    from .sim import simulate
    w = _world(a.world, True)
    defs = load_definitions(a.paths, w)
    ticks = a.ticks
    if a.hours is not None:
        ticks = int(round(a.hours * 60 / a.tick_minutes))
    backend = CommandLLMBackend(a.llm_cmd, timeout=a.llm_timeout) if a.llm_cmd else None
    log = simulate(defs, w, ticks=ticks, seed=a.seed, mode=a.mode, start=a.start, tick_minutes=a.tick_minutes,
                   dialogue=backend, keep_candidates=not a.no_candidates)
    md = day_in_the_life(log)
    if a.log:
        write_out(Path(a.log), json.dumps(log, indent=1, ensure_ascii=False) + "\n", a.force)
    if a.md:
        write_out(Path(a.md), md, a.force)
    if a.print_md or not (a.log or a.md):
        print(md)
    else:
        m = log["meta"]
        print(f"simulated {len(defs)} NPC(s) in {m['world']}: {m['start']} -> {m['end']}, seed {m['seed']}, mode {m['mode']}, "
              f"{len(log['events'])} events" + (f" · log {a.log}" if a.log else "") + (f" · summary {a.md}" if a.md else ""))
    return 0


def cmd_inspect(a) -> int:
    from .analysis import load_log
    from .inspect_log import as_json, decision_list, explain, find_decision
    log = load_log(a.log)
    if a.npc not in log["npcs"]:
        raise UsageError(f"unknown npc '{a.npc}'; log has: {', '.join(sorted(log['npcs']))}")
    if a.list:
        print(decision_list(log, a.npc))
        return 0
    dec = find_decision(log, a.npc, tick=a.tick, at=a.at)
    if dec is None:
        raise UsageError("no decision at or before that time")
    print(json.dumps(as_json(dec), indent=2) if a.json else explain(dec))
    return 0


def cmd_diff(a) -> int:
    from .analysis import load_log
    from .diff import diff_logs, to_markdown
    la, lb = load_log(a.a), load_log(a.b)
    d = diff_logs(la, lb, threshold_pp=a.threshold, npcs=a.npc or None)
    text = json.dumps(d, indent=2) if a.json else to_markdown(d, Path(a.a).name, Path(a.b).name)
    if a.out:
        write_out(Path(a.out), text + "\n", a.force)
        print(f"wrote {a.out}: {'CHANGED' if d['changed'] else 'no shifts over threshold'}")
    else:
        print(text)
    return 1 if (d["changed"] and not a.no_fail) else 0


def cmd_archetypes(a) -> int:
    arcs = list_archetypes()
    if a.json:
        print(json.dumps(arcs, indent=2))
        return 0
    for x in arcs:
        params = ", ".join(f"{k}={v.get('default')}" for k, v in (x["params"] or {}).items())
        print(f"{x['archetype_id']:<12} {x['title']}: {x['description']}  [params: {params}]")
    return 0


def cmd_schema(a) -> int:
    p = WORLD_SCHEMA_PATH if a.world else SCHEMA_PATH
    if a.print:
        sys.stdout.write(p.read_text(encoding="utf-8"))
    else:
        print(p)
    return 0


def cmd_export_godot(a) -> int:
    """Copy catalog + definitions + world (+ a core-mode parity fixture) into a Godot addon data dir."""
    from .catalog import CATALOG_PATH
    from .sim import simulate
    w = _world(a.world, True)
    defs = load_definitions(a.defs, w)
    out = Path(a.out)
    plan = [(CATALOG_PATH.read_text(encoding="utf-8"), out / "data" / "npc_catalog.json")]
    plan.append((json.dumps(w.data, indent=2, ensure_ascii=False) + "\n", out / "data" / "npc_worlds" / f"{w.id}.json"))
    for d in defs:
        raw = {k: v for k, v in d.items()}
        plan.append((json.dumps(raw, indent=2, ensure_ascii=False) + "\n", out / "data" / "npcs" / f"{d['id']}.json"))
    log = simulate(defs, w, ticks=a.ticks, seed=a.seed, mode="core", start=a.start, keep_candidates=True,
                   record_intents=True)
    fixture = {"format": "agentic_npc.parity/1", "seed": a.seed, "ticks": a.ticks, "start": a.start, "world": w.id,
               "tick_minutes": log["meta"]["tick_minutes"], "npcs": sorted(d["id"] for d in defs),
               "decisions": [{"tick": e["tick"], "npc": e["npc"], "goal": e["goal"], "reason": e["reason"], "total": e["total"],
                              "plan": [f"{s['action']}@{s['place']}" for s in e["plan"]]}
                             for e in log["events"] if e["type"] == "decide"],
               "intents": log["intents"],
               "final": {k: {"location": v["location"], "needs": v["needs"]} for k, v in log["final"].items()}}
    plan.append((json.dumps(fixture, indent=1) + "\n", out / "tests" / "parity_fixture.json"))
    for text, path in plan:
        if a.dry_run:
            print(f"would write {path}")
            continue
        if path.exists() and path.read_text(encoding="utf-8") == text:
            print(f"unchanged {path}")
            continue
        write_out(path, text, force=True)
        print(f"wrote {path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog=PROG, description="Agentic NPC dev tools: scaffold, validate, simulate, inspect and diff NPC brains.")
    p.add_argument("--version", action="version", version=f"agentic_npc {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("new", help="scaffold a definition from an archetype")
    s.add_argument("--archetype", required=True)
    s.add_argument("--id", required=True, help="machine id, e.g. 'gus'")
    s.add_argument("--name", required=True, help="display name, e.g. 'Gus*'")
    s.add_argument("--param", action="append", metavar="KEY=VALUE", help="archetype param (home, work_place, job ...)")
    s.add_argument("--set", action="append", metavar="DOTTED.PATH=JSON", help="override any field, e.g. personality.traits.extraversion=0.9")
    s.add_argument("--world", help="validate places against this world JSON ('builtin' = harbor_end_slice)")
    s.add_argument("--out", help="output file (default: stdout)")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("validate", help="validate definition files/directories")
    s.add_argument("paths", nargs="+")
    s.add_argument("--world", help="also check places/affordances against a world ('builtin' = harbor_end_slice)")
    s.add_argument("--strict", action="store_true", help="warnings fail too")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_validate)

    s = sub.add_parser("simulate", help="run NPCs headless; write JSON log + markdown summary")
    s.add_argument("paths", nargs="+", help="definition files or directories")
    s.add_argument("--world", help=f"world JSON (default: builtin {DEFAULT_WORLD_PATH.stem})")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--ticks", type=int, default=144)
    g.add_argument("--hours", type=float)
    s.add_argument("--seed", type=int, default=0)
    s.add_argument("--mode", choices=["full", "core"], default="full")
    s.add_argument("--start", default="D1 06:00")
    s.add_argument("--tick-minutes", type=int, default=10)
    s.add_argument("--log", help="write the JSON event log here")
    s.add_argument("--md", help="write the markdown day-in-the-life here")
    s.add_argument("--print-md", action="store_true", help="print the markdown even when writing files")
    s.add_argument("--no-candidates", action="store_true", help="smaller log: drop per-decision score breakdowns")
    s.add_argument("--llm-cmd", help="optional local command for dialogue: prompt on stdin, one line on stdout")
    s.add_argument("--llm-timeout", type=float, default=20.0)
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_simulate)

    s = sub.add_parser("inspect", help="why did an NPC choose that goal? (score breakdown)")
    s.add_argument("log")
    s.add_argument("--npc", required=True)
    g = s.add_mutually_exclusive_group()
    g.add_argument("--at", help="day-time, e.g. 'D1 12:00' (latest decision at or before)")
    g.add_argument("--tick", type=int)
    g.add_argument("--list", action="store_true", help="list every decision with its margin")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_inspect)

    s = sub.add_parser("diff", help="compare two behavior logs; exit 1 if any shift exceeds --threshold")
    s.add_argument("a")
    s.add_argument("b")
    s.add_argument("--threshold", type=float, default=10.0, help="percentage points of time (default 10)")
    s.add_argument("--npc", action="append")
    s.add_argument("--json", action="store_true")
    s.add_argument("--out")
    s.add_argument("--force", action="store_true")
    s.add_argument("--no-fail", action="store_true", help="always exit 0")
    s.set_defaults(fn=cmd_diff)

    s = sub.add_parser("archetypes", help="list built-in archetypes")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_archetypes)

    s = sub.add_parser("schema", help="path to (or contents of) the JSON Schema")
    s.add_argument("--world", action="store_true", help="the world schema instead of the NPC schema")
    s.add_argument("--print", action="store_true")
    s.set_defaults(fn=cmd_schema)

    s = sub.add_parser("export-godot", help="copy catalog/defs/world + a parity fixture into a Godot bridge folder (ROOT/data/npcs/*.json, ROOT/data/npc_worlds, ROOT/data/npc_catalog.json, ROOT/tests/parity_fixture.json)")
    s.add_argument("--defs", nargs="+", required=True)
    s.add_argument("--world")
    s.add_argument("--out", required=True)
    s.add_argument("--seed", type=int, default=7)
    s.add_argument("--ticks", type=int, default=288)
    s.add_argument("--start", default="D1 06:00")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_export_godot)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    p = build_parser()
    a = p.parse_args(argv)
    try:
        return a.fn(a)
    except DefinitionError as e:
        _err(str(e))
        return 1 if a.cmd == "validate" else 2
    except (UsageError, NpcError, ValueError) as e:
        _err(str(e))
        return 2
    except BrokenPipeError:  # pragma: no cover
        return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
