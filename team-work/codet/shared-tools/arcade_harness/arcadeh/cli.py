"""arcade-test: CLI for the Arcade Lab harness.  Exit codes: 0 pass, 1 P0/P1 failure or regression, 2 bad input."""
from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import __version__, cabinets
from .bots import DOCS, LADDER
from .ladder import SimSpec, determinism_trace, run_ladder
from .sim import SimError

EXIT_OK, EXIT_FAIL, EXIT_BAD = 0, 1, 2


class BadInput(Exception):
    pass


def _parse_tuning(pairs: List[str], js: Optional[str], file: Optional[str]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    try:
        if file:
            out.update(json.loads(Path(file).read_text()))
        if js:
            out.update(json.loads(js))
    except (OSError, ValueError) as e:
        raise BadInput(f"bad tuning JSON: {e}")
    for p in pairs or []:
        if "=" not in p:
            raise BadInput(f"--tuning expects key=value, got {p!r}")
        k, v = p.split("=", 1)
        try:
            out[k.strip()] = json.loads(v)
        except ValueError:
            raise BadInput(f"--tuning {k}: value must be a number/JSON, got {v!r}")
    return out


def _spec(a) -> SimSpec:
    if getattr(a, "sim_cmd", None) and getattr(a, "bridge_port", None):
        raise BadInput("use either --sim-cmd or --bridge-port, not both")
    if getattr(a, "bridge_launch", None) and not getattr(a, "bridge_port", None):
        raise BadInput("--bridge-launch needs --bridge-port")
    if getattr(a, "sim_cmd", None):
        return SimSpec(a.cabinet or "parry_pulse_ref", "stdio", tuple(shlex.split(a.sim_cmd)), timeout_s=a.sim_timeout)
    if getattr(a, "bridge_port", None):
        launch = tuple(shlex.split(a.bridge_launch)) if getattr(a, "bridge_launch", None) else ()
        return SimSpec(a.cabinet or "parry_pulse", "bridge", port=a.bridge_port, timeout_s=a.sim_timeout, launch=launch)
    a.cabinet = a.cabinet or "parry_pulse_ref"
    if a.cabinet not in cabinets.CABINETS:
        raise BadInput(f"unknown builtin cabinet {a.cabinet!r} (have: {', '.join(sorted(cabinets.CABINETS))}); "
                       "use --sim-cmd for an arcade_lab cabinet")
    return SimSpec(a.cabinet)


def _check_tuning(spec: SimSpec, tuning: Dict[str, Any]) -> None:
    if spec.kind == "builtin":
        bad = sorted(set(tuning) - set(cabinets.get(spec.cabinet).MANIFEST["tunables"]))
        if bad:
            raise BadInput(f"unknown tunable(s) for {spec.cabinet}: {', '.join(bad)}")


def _sim_args(p: argparse.ArgumentParser, tuning: bool = True) -> None:
    p.add_argument("--cabinet", default=None, help="cabinet id (default: parry_pulse over --bridge-port, else parry_pulse_ref)")
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--sim-cmd", help="external arcade-sim/1 stdio command (e.g. arcade_lab's Godot runner)")
    p.add_argument("--bridge-port", type=int, help="drive a cabinet through arcade_lab's --arcade-bridge or the game's AgentBridge on 127.0.0.1:PORT")
    p.add_argument("--bridge-launch", help="command that starts that bridge (fresh engine per run; '{port}' is replaced, which also allows --jobs)")
    p.add_argument("--sim-timeout", type=float, default=30.0)
    if tuning:
        p.add_argument("--tuning", action="append", default=[], metavar="KEY=VALUE")
        p.add_argument("--tuning-json", help="tuning overrides as a JSON object")
        p.add_argument("--tuning-file", help="tuning overrides from a JSON file")


def _vision_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--vision", default="offline", help="offline (pixel metrics only) | mock | grok | hf | openrouter | together | fireworks | groq | local")
    p.add_argument("--vision-model")
    p.add_argument("--vision-base-url")
    p.add_argument("--vision-max-calls", type=int, default=10, help="vision call budget per iteration (spec: <= 10)")
    p.add_argument("--mock-scenario", default="agree", choices=["agree", "blind", "contrarian"])
    p.add_argument("--rubric-policy", default="both", choices=["both", "metric"])


def _view(a) -> Dict[str, Any]:
    v: Dict[str, Any] = {}
    for p in getattr(a, "view", []) or []:
        if "=" not in p:
            raise BadInput(f"--view expects key=value, got {p!r}")
        k, val = p.split("=", 1)
        try:
            v[k] = json.loads(val)
        except ValueError:
            v[k] = val
    return v


def _backend(a):
    from .vision import VisionError, make_backend
    try:
        return make_backend(a.vision, model=a.vision_model, base_url=a.vision_base_url, max_calls=a.vision_max_calls,
                            mock_scenario=a.mock_scenario)
    except VisionError as e:
        raise BadInput(str(e))


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="arcade-test", description=__doc__)
    ap.add_argument("--version", action="version", version=f"arcade_harness {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="builtin cabinets and the bot ladder")

    p = sub.add_parser("lint", help="lint an arcade_lab cabinet folder (or a builtin cabinet id)")
    p.add_argument("target")

    p = sub.add_parser("hash", help="P0 determinism probe: reset + N steps, print state hash JSON")
    _sim_args(p)
    p.add_argument("--ticks", type=int, default=600)

    p = sub.add_parser("ladder", help="run the seeded bot ladder only")
    _sim_args(p)
    p.add_argument("--episodes", type=int, default=200)
    p.add_argument("--bots", default=",".join(LADDER))
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("capture", help="paused-frame capture -> frames/ + frames.json + contact_sheet.png (builtin, or a RENDERED bridge)")
    _sim_args(p)
    p.add_argument("--out", required=True)
    p.add_argument("--view", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--bot", default="PRO")
    p.add_argument("--strips", type=int, default=10)

    p = sub.add_parser("rubric", help="evaluate V1-V5 on a frames.json capture")
    p.add_argument("frames", help="capture dir or frames.json")
    _vision_args(p)
    p.add_argument("--out", help="write rubric.json here")

    p = sub.add_parser("run", help="full iteration: P0 -> P5 report (report.json, report.md, frames/, tuning/)")
    _sim_args(p)
    _vision_args(p)
    p.add_argument("--out", required=True, help="report dir (reports/<cabinet>/<run_id>/); refuses to overwrite without --force")
    p.add_argument("--episodes", type=int, default=200)
    p.add_argument("--sweep-episodes", type=int, default=60)
    p.add_argument("--no-sweeps", action="store_true")
    p.add_argument("--no-capture", action="store_true")
    p.add_argument("--frames", help="evaluate an existing frames.json capture (e.g. rendered by arcade_lab) instead of capturing")
    p.add_argument("--view", action="append", default=[], metavar="KEY=VALUE")
    p.add_argument("--fresh-processes", type=int, default=3)
    p.add_argument("--baseline", help="previous report.json; win-rate drops > 10 points are P1 regressions")
    p.add_argument("--human", help="human.md with 'Fun: yes|no' (P4)")
    p.add_argument("--cabinet-dir", help="arcade_lab cabinet folder to lint for P0")
    p.add_argument("--capture-bridge-port", type=int, help="a RENDERED bridge (xvfb-run, no --headless) used only for paused-frame capture")
    p.add_argument("--capture-bridge-launch", help="command that starts the rendered capture bridge ('{port}' is replaced)")
    p.add_argument("--strict", action="store_true", help="P2/P3 failures also exit 1")
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--run-id")
    p.add_argument("--force", action="store_true")

    sub.add_parser("serve", help="reference arcade-sim/1 stdio server over the builtin cabinets")

    sub.add_parser("providers", help="vision backends and which key env vars are set (values never shown)")
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    ap = build_parser()
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return EXIT_BAD if e.code not in (0, None) else EXIT_OK
    try:
        return _dispatch(a, argv)
    except BadInput as e:
        print(f"arcade-test: error: {e}", file=sys.stderr)
        return EXIT_BAD
    except SimError as e:
        print(f"arcade-test: sim error: {e}", file=sys.stderr)
        return EXIT_BAD
    except ValueError as e:
        if "unknown tunable" in str(e) or "tell_s_max" in str(e):
            print(f"arcade-test: error: {e}", file=sys.stderr)
            return EXIT_BAD
        raise


def _dispatch(a, argv) -> int:
    if a.cmd == "list":
        for cid, mod in sorted(cabinets.CABINETS.items()):
            print(f"{cid}: {mod.MANIFEST['title']} (tunables: {', '.join(mod.MANIFEST['tunables'])})")
        print("bot ladder:")
        for b in LADDER:
            print(f"  {b:<10} {DOCS[b]}")
        return EXIT_OK
    if a.cmd == "serve":
        from .server import serve
        return serve()
    if a.cmd == "providers":
        from .vision import PRESETS, key_status
        ks = key_status()
        print("offline  pixel metrics only (default)\nmock     deterministic fake critic for CI")
        for n, p in PRESETS.items():
            print(f"{n:<9} {p['base_url']}  model={p['model'] or '(required)'}  key={p['key_env']}:{ks.get(p['key_env'], 'unset')}")
        return EXIT_OK
    if a.cmd == "lint":
        from .lint import lint_builtin, lint_cabinet_dir
        t = Path(a.target)
        if t.is_dir():
            res = lint_cabinet_dir(t)
        elif a.target in cabinets.CABINETS:
            res = lint_builtin(a.target)
        else:
            raise BadInput(f"{a.target!r} is neither a cabinet folder nor a builtin cabinet id")
        for e in res["errors"]:
            print("ERROR", e)
        for w in res["warnings"]:
            print("WARN ", w)
        print("lint:", "FAIL" if res["errors"] else "ok")
        return EXIT_FAIL if res["errors"] else EXIT_OK
    if a.cmd == "rubric":
        from .rubric import RubricInputError, evaluate
        try:
            r = evaluate(Path(a.frames), _backend(a), {"policy": a.rubric_policy})
        except RubricInputError as e:
            raise BadInput(str(e))
        for it, v in r["items"].items():
            print(f"{it} {v['name']:<28} {'pass' if v['pass'] else 'FAIL'}")
        print(f"rubric: {r['passed']}/5, P3 gate {'PASS' if r['gate_pass'] else 'FAIL'}")
        if a.out:
            Path(a.out).write_text(json.dumps(r, indent=2, default=str))
        return EXIT_OK
    spec = _spec(a)
    tuning = _parse_tuning(a.tuning, a.tuning_json, a.tuning_file)
    _check_tuning(spec, tuning)
    if a.cmd == "hash":
        print(json.dumps(determinism_trace(spec, a.seed, a.ticks, tuning)))
        return EXIT_OK
    if a.cmd == "ladder":
        bots = [b.strip().upper() for b in a.bots.split(",") if b.strip()]
        bad = [b for b in bots if b not in LADDER]
        if bad:
            raise BadInput(f"unknown bot(s): {', '.join(bad)} (ladder: {', '.join(LADDER)})")
        if a.episodes < 1:
            raise BadInput("--episodes must be >= 1")
        r = run_ladder(spec, a.seed, a.episodes, bots, tuning, jobs=a.jobs)
        errs = sum(s["errors"] for s in r["bots"].values())
        if a.json:
            print(json.dumps(r, indent=2))
        else:
            for b, s in r["bots"].items():
                print(f"{b:<10} win {s['win_rate']:6.1%}  score {s['mean_score']:8.1f}  survival {s['mean_survival']:5.0%}  errors {s['errors']}")
        return EXIT_FAIL if errs else EXIT_OK
    if a.cmd == "capture":
        if spec.kind == "bridge":
            from .capture import capture_bridge
            try:
                idx = capture_bridge(spec, a.seed, Path(a.out), tuning=tuning, strips=a.strips, bot=a.bot.upper())
            except RuntimeError as e:
                raise BadInput(str(e))
            print(f"captured {idx['frame_count']} frames -> {a.out}/frames.json (+ contact_sheet.png)")
            return EXIT_OK
        if spec.cabinet not in cabinets.CABINETS:
            raise BadInput(f"no builtin renderer for {spec.cabinet!r}; use a rendered --bridge-port, or write frames.json yourself (see FORMAT.md)")
        from .capture import capture
        idx = capture(spec, a.seed, Path(a.out), tuning=tuning, view=_view(a), strips=a.strips, bot=a.bot.upper())
        print(f"captured {idx['frame_count']} frames -> {a.out}/frames.json (+ contact_sheet.png)")
        return EXIT_OK
    if a.cmd == "run":
        from .run import run_all
        out = Path(a.out)
        if (out / "report.json").exists() and not a.force:
            raise BadInput(f"{out}/report.json exists; every iteration gets a new run dir (or pass --force)")
        if a.episodes < 1 or a.sweep_episodes < 1:
            raise BadInput("--episodes and --sweep-episodes must be >= 1")
        baseline = None
        if a.baseline:
            try:
                baseline = json.loads(Path(a.baseline).read_text())
            except (OSError, ValueError) as e:
                raise BadInput(f"bad --baseline: {e}")
        if a.frames:
            from .rubric import RubricInputError, load_index
            try:
                load_index(Path(a.frames))
            except RubricInputError as e:
                raise BadInput(str(e))
        if a.cabinet_dir and not Path(a.cabinet_dir).is_dir():
            raise BadInput(f"--cabinet-dir {a.cabinet_dir} is not a folder")
        vision = _backend(a)
        cap_spec = None
        if a.capture_bridge_port:
            launch = tuple(shlex.split(a.capture_bridge_launch)) if a.capture_bridge_launch else ()
            cap_spec = SimSpec(spec.cabinet, "bridge", port=a.capture_bridge_port, timeout_s=a.sim_timeout, launch=launch)
        repro = "arcade-test " + " ".join(shlex.quote(x) for x in (argv if argv is not None else sys.argv[1:]))
        r = run_all(spec, seed=a.seed, episodes=a.episodes, out_dir=out, tuning=tuning, view=_view(a),
                    sweep_episodes=a.sweep_episodes, do_sweeps=not a.no_sweeps, vision=vision,
                    rubric_cfg={"policy": a.rubric_policy}, frames_dir=Path(a.frames) if a.frames else None,
                    do_capture=not a.no_capture, fresh_processes=a.fresh_processes, baseline=baseline,
                    human=Path(a.human) if a.human else None, strict=a.strict, jobs=a.jobs,
                    cabinet_dir=Path(a.cabinet_dir) if a.cabinet_dir else None, run_id=a.run_id, reproduce=repro,
                    capture_spec=cap_spec)
        for g in ("P0", "P1", "P2", "P3", "P4", "P5"):
            print(f"{g} {r['gates'][g]['status']}")
        for b, s in r["ladder"]["bots"].items():
            print(f"  {b:<10} win {s['win_rate']:6.1%}")
        if r.get("rubric"):
            print(f"  rubric {r['rubric']['passed']}/5")
        print(f"report: {out}/report.md  (exit {r['exit_code']})")
        return r["exit_code"]
    raise BadInput(f"unknown command {a.cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
