"""`chartest` command line. Exit codes: 0 ok, 1 checks failed, 2 bad input, 3 environment (e.g. Godot required but missing)."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import List, Optional

from agentic_npc.errors import Issue

from . import DEFAULT_GAME_ROOT, DEFAULT_GODOT_ADDON, OVERLAY_FORMAT, PACKAGE_FORMAT, SPEC_FORMAT, __version__
from .package import PackageError, has_errors, load_package, validate_package
from .runner import build_context, run_python
from .suite import run_suite

PROG = "chartest"


def _die(msg: str, code: int = 2) -> int:
    print(f"{PROG}: error: {msg}", file=sys.stderr)
    return code


def _seeds(s: Optional[str]) -> Optional[List[int]]:
    if not s:
        return None
    try:
        return [int(x) for x in s.split(",") if x.strip()]
    except ValueError:
        raise SystemExit(_die(f"--seeds must be comma-separated integers, got {s!r}"))


def _game_root(a) -> Optional[Path]:
    if a.no_game:
        return None
    p = Path(a.game_root)
    return p if p.is_dir() else None


def cmd_validate(a) -> int:
    issues = validate_package(a.package, _game_root(a))
    for i in issues:
        print(f"{i.severity}: {i.path}: {i.message}")
    bad = has_errors(issues)
    print("INVALID" if bad else f"OK ({len(issues)} warning(s))" if issues else "OK")
    return 1 if bad else 0


def cmd_run(a) -> int:
    if not Path(a.package).is_dir():
        return _die(f"package folder not found: {a.package}")
    if a.days is not None and not 1 <= a.days <= 30:
        return _die("--days must be 1..30")
    rep = run_suite(a.package, _game_root(a), _seeds(a.seeds), a.days, godot=a.godot, bridge=not a.no_bridge, godot_bin=a.godot_bin)
    md = rep.markdown()
    if a.md:
        Path(a.md).write_text(md, encoding="utf-8")
    if a.json:
        Path(a.json).write_text(json.dumps(rep.to_json(), indent=1), encoding="utf-8")
    if a.verbose or not rep.ok:
        print(md)
    n = rep.counts()
    print(f"{'PASS' if rep.ok else 'FAIL'} {Path(a.package).name}: {n['passed']}/{n['checks']} checks passed, {n['failed']} failed, {n['advisories']} advisories")
    for c in rep.failed:
        print(f"  FAIL {c.name}: {c.detail}")
    return 0 if rep.ok else 1


def cmd_world(a) -> int:
    try:
        ctx = build_context(load_package(a.package))
    except PackageError as e:
        return _die(str(e))
    text = json.dumps(ctx.world_data, indent=2, ensure_ascii=False) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"wrote {a.out}")
    else:
        sys.stdout.write(text)
    return 0


def cmd_export(a) -> int:
    """Write what the in-engine brain needs (data/npcs/<id>.json, data/npc_worlds/<world>.json, data/npc_catalog.json)."""
    from agentic_npc.catalog import CATALOG_PATH
    from agentic_npc.cli import write_out
    try:
        ctx = build_context(load_package(a.package))
    except PackageError as e:
        return _die(str(e))
    out = Path(a.out)
    plan = [(json.dumps(ctx.world_data, indent=2, ensure_ascii=False) + "\n", out / "data" / "npc_worlds" / f"{ctx.world_data['id']}.json")]
    for d in ctx.defs:
        plan.append((json.dumps(d, indent=2, ensure_ascii=False) + "\n", out / "data" / "npcs" / f"{d['id']}.json"))
    if a.with_catalog:
        plan.append((CATALOG_PATH.read_text(encoding="utf-8"), out / "data" / "npc_catalog.json"))
    for text, p in plan:
        if a.dry_run:
            print(f"would write {p}")
        elif p.exists() and p.read_text(encoding="utf-8") == text:
            print(f"unchanged {p}")
        else:
            write_out(p, text, force=True)
            print(f"wrote {p}")
    return 0


def cmd_scaffold(a) -> int:
    """New package from a kit archetype: definition + empty overlay + a spec whose routine rules come from the schedule."""
    from agentic_npc import instantiate_archetype
    from agentic_npc.errors import NpcError
    out = Path(a.out)
    if out.exists() and any(out.iterdir()) and not a.force:
        return _die(f"{out} exists and is not empty (use --force)")
    try:
        params = dict(kv.split("=", 1) for kv in (a.param or []))
        from agentic_npc import World
        d = instantiate_archetype(a.archetype, a.id, a.name, params=params, world=World.load())
    except (NpcError, ValueError, KeyError) as e:
        return _die(str(e))
    engine = a.engine_name or a.name
    d["identity"]["engine_name"] = engine
    d["identity"]["placeholder"] = a.name.endswith("*")
    (out / "npc").mkdir(parents=True, exist_ok=True)
    (out / "world").mkdir(exist_ok=True)
    (out / "tests").mkdir(exist_ok=True)
    w = lambda p, o: (out / p).write_text(json.dumps(o, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")   # noqa: E731
    w(f"npc/{a.id}.json", d)
    w("world/overlay.json", {"format": OVERLAY_FORMAT, "places": [], "objects": []})
    routine = []
    for s in d.get("schedule", []):
        routine.append({"id": s["id"], "place": s["place"], "from": s["from"], "to": s["to"], "min_fraction": 0.5,
                        **({"days": s["days"]} if s.get("days") and len(s["days"]) < 7 else {})})
    w("tests/spec.json", {"format": SPEC_FORMAT, "seeds": [1, 7], "days": 3, "modes": ["core"], "determinism": True,
                          "routine": routine, "needs": {"critical_fraction": 0.2}, "smart_objects": {}})
    w("character.json", {"format": PACKAGE_FORMAT, "id": a.id, "display_name": a.name, "engine_name": engine, "version": "0.1.0",
                         "license": "MIT", "original": True, "author": a.author, "base_world": "builtin",
                         "files": {"definition": f"npc/{a.id}.json", "world_overlay": "world/overlay.json", "spec": "tests/spec.json"}, "assets": []})
    (out / "LICENSES.md").write_text(f"# Licence log: {a.name}\n\n| Item | Licence | Source |\n|---|---|---|\n| Character package `{a.id}` | MIT | Original work by {a.author} |\n\nNo external assets.\n", encoding="utf-8")
    print(f"scaffolded {out} (edit the definition, add overlay places/objects, then: chartest run {out})")
    return 0


def cmd_bridge_serve(a) -> int:
    from .bridge import SimAgentBridge, serve_tcp
    try:
        ctx = build_context(load_package(a.package))
    except PackageError as e:
        return _die(str(e))
    ad = SimAgentBridge(ctx, seed=a.seed, mode="core", start=a.start)
    srv, port = serve_tcp(ad, a.port)
    print(f"AGENT_BRIDGE_READY port={port} adapter=character_harness (127.0.0.1 only, protocol wbt-agent/1); Ctrl-C to stop", flush=True)
    try:
        while not ad.closed:
            time.sleep(0.2)
    except KeyboardInterrupt:
        pass
    srv.shutdown()
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog=PROG, description="Character test harness: validate and test a character package.")
    p.add_argument("--version", action="version", version=f"{PROG} {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(s):
        s.add_argument("package", help="path to the character package folder (has character.json)")
        s.add_argument("--game-root", default=str(DEFAULT_GAME_ROOT), help="game repo (read-only) for name/marker/zone checks")
        s.add_argument("--no-game", action="store_true", help="skip the game-name checks")

    s = sub.add_parser("validate", help="layout, licences, names, world overlay, definition, spec")
    common(s)
    s.set_defaults(fn=cmd_validate)
    s = sub.add_parser("run", help="validate + seeded multi-day simulation + all assertions (+ bridge probes, + --godot parity)")
    common(s)
    s.add_argument("--seeds", help="comma list; default = spec.seeds")
    s.add_argument("--days", type=int, help="override spec.days")
    s.add_argument("--godot", action="store_true", help="also run the GDScript brain headless and compare")
    s.add_argument("--godot-bin", help="Godot binary (default: godot_headless lookup)")
    s.add_argument("--no-bridge", action="store_true", help="skip the AgentBridge adapter probes")
    s.add_argument("--md", help="write the markdown report here")
    s.add_argument("--json", help="write the JSON report here")
    s.add_argument("-v", "--verbose", action="store_true", help="print the full report even when it passes")
    s.set_defaults(fn=cmd_run)
    s = sub.add_parser("world", help="print/write the merged world JSON (base + overlay)")
    s.add_argument("package")
    s.add_argument("--out")
    s.set_defaults(fn=cmd_world)
    s = sub.add_parser("export", help="write data/npcs, data/npc_worlds (+ catalog) for the in-engine brain (backs up existing files)")
    s.add_argument("package")
    s.add_argument("--out", required=True, help="ROOT; files go to ROOT/data/...")
    s.add_argument("--with-catalog", action="store_true")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(fn=cmd_export)
    s = sub.add_parser("scaffold", help="create a new package from a kit archetype")
    s.add_argument("--id", required=True)
    s.add_argument("--name", required=True, help="display name, e.g. 'Pip*'")
    s.add_argument("--engine-name", help="TownNPC npc_name (default = --name)")
    s.add_argument("--archetype", required=True)
    s.add_argument("--param", action="append", metavar="KEY=VALUE")
    s.add_argument("--author", default="me")
    s.add_argument("--out", required=True)
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_scaffold)
    s = sub.add_parser("bridge-serve", help="serve the AgentBridge test adapter on 127.0.0.1")
    s.add_argument("package")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--seed", type=int, default=7)
    s.add_argument("--start", default="D1 06:00")
    s.set_defaults(fn=cmd_bridge_serve)
    return p


def main(argv: Optional[List[str]] = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        return a.fn(a)
    except PackageError as e:
        return _die(str(e))
    except (FileNotFoundError, ValueError) as e:
        return _die(str(e))
