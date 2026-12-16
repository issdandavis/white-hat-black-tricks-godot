#!/usr/bin/env python3
"""Scripted-input controls regression for Godot 4 games.

    controls_regression.py validate SCRIPT
    controls_regression.py compile  SCRIPT -o compiled.json
    controls_regression.py run      SCRIPT --project DIR [--baseline FILE] [--update-baseline]
                                    [--out-dir DIR] [--runs 2] [--xvfb] [--lavapipe] [--timeout 300]
    controls_regression.py evaluate SCRIPT TRACE.json [--baseline FILE]      (no Godot needed)

Exit codes: 0 pass | 1 regression (a check failed, a metric drifted from the baseline, the harness could
not reach a hook, or Godot died / timed out) | 2 bad input (script, arguments, project) | 3 environment
(no Godot / xvfb). It never edits the project. Python 3.9+, stdlib only. License: MIT (original work).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "godot_headless"))

import evaluate as ev                      # noqa: E402
import input_script as isc                 # noqa: E402

DRIVER = HERE / "godot" / "controls_driver.gd"
REPORT_FORMAT = "controls-report/1"
BASELINE_FORMAT = "controls-baseline/1"


class EnvProblem(RuntimeError):
    pass


# --------------------------------------------------------------------------- evaluation
def load_baseline(path: Optional[str]) -> Optional[dict]:
    if not path or not Path(path).is_file():
        return None
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise isc.ScriptError(f"baseline {path} is not valid JSON: {e}") from e
    if data.get("format") != BASELINE_FORMAT or not isinstance(data.get("metrics"), dict):
        raise isc.ScriptError(f"baseline {path} is not a {BASELINE_FORMAT} file")
    return data


def evaluate_trace(spec: dict, trace: dict, baseline: Optional[dict] = None, strict_baseline: bool = False) -> dict:
    """Judge a trace. Returns the report dict (verdict + per-scenario checks). Raises ev.EvalError / ScriptError on bad scripts."""
    hz = int(trace.get("physics_hz", spec.get("physics_hz", 60)))
    scen_reports: List[dict] = []
    all_metrics: Dict[str, Any] = {}
    per_scen_metrics: Dict[str, Dict[str, Any]] = {}
    for sc in spec["scenarios"]:
        st = trace.get("scenarios", {}).get(sc["id"])
        if st is None:
            per_scen_metrics[sc["id"]] = {}
            continue
        m = ev.compute_metrics(sc, st, hz)
        per_scen_metrics[sc["id"]] = m
        for k, v in m.items():
            all_metrics[f"{sc['id']}.{k}"] = v
    base_metrics = (baseline or {}).get("metrics", {})
    for sc in spec["scenarios"]:
        sid = sc["id"]
        rec: Dict[str, Any] = {"id": sid, "control": sc.get("control", "other"), "description": sc.get("description", ""),
                               "metrics": per_scen_metrics.get(sid, {}), "checks": [], "baseline": [], "status": "pass"}
        if sid not in trace.get("scenarios", {}):
            rec["status"] = "fail"
            rec["checks"].append({"metric": "(scenario ran)", "op": "true", "status": "fail", "measured": 0,
                                  "expected": 1, "why": "scenario missing from the trace (driver stopped early)"})
            scen_reports.append(rec)
            continue
        local = per_scen_metrics[sid]
        for a in sc.get("asserts", []):
            rec["checks"].append(ev.check_assert(a, local, all_metrics))
        for name, mdef in sc.get("metrics", {}).items():
            tr = ev.track_spec(mdef)
            if tr is None or not isinstance(local.get(name), (int, float)):
                continue
            key = f"{sid}.{name}"
            rec["baseline"].append(ev.compare_baseline(key, float(local[name]), base_metrics.get(key), tr))
        bad = [c for c in rec["checks"] if c["status"] == "fail"]
        drift = [b for b in rec["baseline"] if b["status"] == "drift"]
        nob = [b for b in rec["baseline"] if b["status"] == "no_baseline"]
        if bad or drift or (strict_baseline and nob):
            rec["status"] = "fail"
        scen_reports.append(rec)
    bindings = ev.check_bindings(spec.get("bindings", {}), trace.get("bindings", {}))
    controls: Dict[str, dict] = {}
    for r in scen_reports:
        c = controls.setdefault(r["control"], {"status": "pass", "scenarios": []})
        c["scenarios"].append(r["id"])
        if r["status"] != "pass":
            c["status"] = "fail"
    if bindings:
        controls["bindings"] = {"status": "pass" if all(b["status"] == "pass" for b in bindings) else "fail",
                                "scenarios": []}
    harness = list(trace.get("errors", []))
    warnings: List[str] = []
    if baseline is None:
        warnings.append("no baseline file: drift checks skipped (run with --update-baseline to record one)")
    elif any(b["status"] == "no_baseline" for r in scen_reports for b in r["baseline"]):
        warnings.append("some tracked metrics have no baseline entry yet (run with --update-baseline)")
    if not trace.get("completed", False):
        harness.append("driver did not finish (trace marked incomplete)")
    failed = any(c["status"] == "fail" for c in controls.values()) or bool(harness)
    return {"format": REPORT_FORMAT, "name": spec["name"], "verdict": "regression" if failed else "pass",
            "exit_code": 1 if failed else 0, "godot": trace.get("godot", ""), "seed": trace.get("seed"),
            "physics_hz": hz, "controls": controls, "scenarios": scen_reports, "bindings": bindings,
            "harness_errors": harness, "warnings": warnings, "metrics": all_metrics}


def baseline_from(spec: dict, report: dict, old: Optional[dict]) -> dict:
    metrics: Dict[str, float] = dict((old or {}).get("metrics", {}))
    for sc in spec["scenarios"]:
        for name, mdef in sc.get("metrics", {}).items():
            if ev.track_spec(mdef) is None:
                continue
            v = report["metrics"].get(f"{sc['id']}.{name}")
            if isinstance(v, (int, float)):
                metrics[f"{sc['id']}.{name}"] = round(float(v), 4)
    return {"format": BASELINE_FORMAT, "name": spec["name"], "godot": report.get("godot", ""),
            "seed": report.get("seed"), "physics_hz": report.get("physics_hz"),
            "recorded": time.strftime("%Y-%m-%d %H:%M:%S %Z"), "metrics": dict(sorted(metrics.items()))}


# --------------------------------------------------------------------------- reports
def _fmt(v: Any) -> str:
    if isinstance(v, float):
        return f"{v:.3f}".rstrip("0").rstrip(".") if abs(v) < 1e6 else f"{v:.3g}"
    if isinstance(v, list):
        return "[" + ", ".join(_fmt(x) for x in v) + "]"
    return str(v)


def _expect_text(c: dict) -> str:
    op, e, t = c["op"], c.get("expected"), c.get("tol")
    if op == "approx":
        return f"= {_fmt(e)} ± {_fmt(t)}"
    if op == "rel":
        return f"= {_fmt(e)} ± {_fmt(t * 100)}%"
    if op == "between":
        return f"in [{_fmt(e[0])}, {_fmt(e[1])}]"
    sym = {"gt": ">", "ge": ">=", "lt": "<", "le": "<=", "eq": "==", "ne": "!=", "contains": "contains"}.get(op)
    if sym:
        return f"{sym} {_fmt(e)}"
    return op


def render_markdown(report: dict, extra: Optional[dict] = None) -> str:
    L: List[str] = []
    L.append(f"# Controls regression: {report['name']}  —  **{report['verdict'].upper()}**")
    L.append("")
    meta = f"Godot {report.get('godot') or '?'} · seed {report.get('seed')} · {report.get('physics_hz')} Hz physics"
    if extra:
        meta += " · " + " · ".join(f"{k} {v}" for k, v in extra.items())
    L.append(meta)
    L.append("")
    L.append("| Control | Result | Scenarios |")
    L.append("|---|---|---|")
    for name, c in report["controls"].items():
        L.append(f"| {name} | {'PASS' if c['status'] == 'pass' else '**FAIL**'} | {', '.join(c['scenarios']) or '-'} |")
    L.append("")
    for s in report["scenarios"]:
        L.append(f"## {s['control']} / {s['id']} — {'PASS' if s['status'] == 'pass' else 'FAIL'}")
        if s["description"]:
            L.append(s["description"])
        L.append("")
        if s["checks"]:
            L.append("| Check | Measured | Expected | |")
            L.append("|---|---|---|---|")
            for c in s["checks"]:
                why = f" — {c['why']}" if c.get("why") else ""
                L.append(f"| {c['metric']}{why} | {_fmt(c['measured'])} | {_expect_text(c)} | {'ok' if c['status'] == 'pass' else '**FAIL**'} |")
            L.append("")
        if s["baseline"]:
            L.append("| Baseline metric | Measured | Baseline | Allowed ± | |")
            L.append("|---|---|---|---|---|")
            for b in s["baseline"]:
                st = {"pass": "ok", "drift": "**DRIFT**", "no_baseline": "no baseline"}[b["status"]]
                L.append(f"| {b['metric']} | {_fmt(b['measured'])} | {_fmt(b['baseline']) if b['baseline'] is not None else '-'} | "
                         f"{_fmt(b['allowed']) if b['allowed'] is not None else '-'} | {st} |")
            L.append("")
    if report["bindings"]:
        L.append("## Input bindings")
        L.append("")
        L.append("| Action | Expected | Found | |")
        L.append("|---|---|---|---|")
        for b in report["bindings"]:
            L.append(f"| {b['action']} | {', '.join(b['expected'])} | {', '.join(b['events']) or '-'} | {'ok' if b['status'] == 'pass' else '**FAIL** ' + b['why']} |")
        L.append("")
    if report["harness_errors"]:
        L.append("## Harness errors (a hook the script needs is missing)")
        L.extend(f"- {e}" for e in report["harness_errors"])
        L.append("")
    if report["warnings"]:
        L.append("## Warnings")
        L.extend(f"- {w}" for w in report["warnings"])
        L.append("")
    return "\n".join(L)


# --------------------------------------------------------------------------- godot run
def godot_command(spec: dict, compiled_path: Path, trace_path: Path, project: str, *, godot: Optional[str],
                  xvfb: bool, lavapipe: bool, windowed: bool = False, extra_game_args: Sequence[str] = ()) -> List[str]:
    import godot_headless as gh
    proj = gh.validate_project(project)
    main_scene = spec.get("main_scene", "res://scenes/main.tscn")
    gh.validate_scene(proj, main_scene)
    binary = gh.resolve_godot(godot)
    game_args = list(spec.get("game_args", [])) + list(extra_game_args) + \
        [f"--ctrl-script={compiled_path}", f"--ctrl-out={trace_path}"]
    return gh.build_run_command(binary, proj, None, xvfb=xvfb, headless=not windowed,
                                fixed_fps=int(spec.get("physics_hz", 60)), game_args=game_args,
                                engine_args=["--script", str(DRIVER)])


def run_godot_once(spec: dict, compiled_path: Path, out_dir: Path, tag: str, args) -> dict:
    import godot_headless as gh
    trace_path = out_dir / f"trace{tag}.json"
    if trace_path.exists():
        trace_path.unlink()
    try:
        cmd = godot_command(spec, compiled_path, trace_path, args.project, godot=args.godot, xvfb=args.xvfb, lavapipe=args.lavapipe, windowed=args.windowed)
    except gh.EnvironmentProblem as e:
        raise EnvProblem(str(e)) from e
    except gh.GodotToolError as e:
        if getattr(e, "exit_code", 2) == 3:
            raise EnvProblem(str(e)) from e
        raise isc.ScriptError(str(e)) from e
    if args.dry_run:
        print(" ".join(shlex.quote(c) for c in cmd))
        return {"dry_run": True}
    try:
        env = gh._env_for(args.lavapipe)
    except gh.GodotToolError as e:
        raise EnvProblem(str(e)) from e
    res = gh.run_with_timeout(cmd, args.timeout, env=env, cwd=str(Path(args.project)))
    log_path = out_dir / f"godot{tag}.log"
    log_path.write_text(res["output"])
    out = {"returncode": res["returncode"], "timed_out": res["timed_out"], "seconds": res["seconds"],
           "log": str(log_path), "trace_path": str(trace_path), "output": res["output"]}
    return out


def _sig(trace: dict, ignore: Sequence[str] = ()) -> str:
    """Hash of every sample and signal event, minus probes the script marks "volatile" (wall-clock UI text etc.)."""
    h = hashlib.sha256()
    drop = set(ignore)
    clean = {sid: {"samples": [{k: v for k, v in smp.items() if k not in drop} for smp in sc["samples"]],
                   "signals": sc.get("signals", [])} for sid, sc in trace.get("scenarios", {}).items()}
    h.update(json.dumps(clean, sort_keys=True).encode())
    return h.hexdigest()[:16]


def cmd_run(args) -> int:
    spec = isc.load_script(args.script)
    out_dir = Path(args.out_dir or f"controls_out/{spec['name']}")
    out_dir.mkdir(parents=True, exist_ok=True)
    compiled = isc.compile_script(spec)
    compiled_path = out_dir / "compiled_script.json"
    compiled_path.write_text(isc.dumps(compiled))
    baseline = load_baseline(args.baseline)
    sigs: List[str] = []
    last_trace: Optional[dict] = None
    runs_meta: List[dict] = []
    for i in range(args.runs):
        tag = "" if args.runs == 1 else f"_run{i + 1}"
        r = run_godot_once(spec, compiled_path, out_dir, tag, args)
        if r.get("dry_run"):
            continue
        runs_meta.append({k: r[k] for k in ("returncode", "timed_out", "seconds", "log")})
        tp = Path(r["trace_path"])
        if r["timed_out"] or not tp.is_file():
            why = "timed out" if r["timed_out"] else f"exited {r['returncode']} without writing a trace"
            tail = "\n".join(r["output"].splitlines()[-15:])
            rep = {"format": REPORT_FORMAT, "name": spec["name"], "verdict": "regression", "exit_code": 1, "godot": "",
                   "seed": spec.get("seed", 0), "physics_hz": spec.get("physics_hz", 60), "controls": {}, "scenarios": [],
                   "bindings": [], "harness_errors": [f"Godot {why}", tail], "warnings": [], "metrics": {}}
            _write_reports(rep, out_dir, {"runs": runs_meta})
            print(f"controls_regression: Godot {why}; see {r['log']}", file=sys.stderr)
            return 124 if r["timed_out"] else 1
        last_trace = json.loads(tp.read_text())
        sigs.append(_sig(last_trace, [k for k, p in spec['probes'].items() if p.get('volatile')]))
    if args.dry_run:
        return 0
    assert last_trace is not None
    script_errs = sum(1 for ln in Path(runs_meta[-1]["log"]).read_text().splitlines() if "SCRIPT ERROR" in ln)
    report = evaluate_trace(spec, last_trace, baseline, strict_baseline=args.strict_baseline)
    if script_errs:
        report["warnings"].append(f"{script_errs} 'SCRIPT ERROR' line(s) in the Godot log ({runs_meta[-1]['log']})")
    if args.runs > 1:
        same = len(set(sigs)) == 1
        report["determinism"] = {"runs": args.runs, "identical": same, "signatures": sigs}
        if not same:
            report["harness_errors"].append(f"not deterministic: {args.runs} runs gave different traces {sigs}")
            report["verdict"], report["exit_code"] = "regression", 1
    if args.update_baseline:
        if report["exit_code"] != 0 and not args.force:
            print("controls_regression: checks failed; baseline NOT updated (use --force to record anyway)", file=sys.stderr)
        else:
            if not args.baseline:
                raise isc.ScriptError("--update-baseline needs --baseline FILE")
            bp = Path(args.baseline)
            if bp.exists():
                bak = bp.with_name(bp.name + ".bak-" + time.strftime("%Y%m%d-%H%M%S"))
                bak.write_bytes(bp.read_bytes())
            bp.write_text(isc.dumps(baseline_from(spec, report, baseline)))
            report["warnings"] = [w for w in report["warnings"] if "baseline" not in w]
            report["warnings"].append(f"baseline written to {bp}")
    _write_reports(report, out_dir, {"runs": runs_meta, "wall_s": round(sum(m["seconds"] for m in runs_meta), 1)})
    print(f"CONTROLS {report['verdict'].upper()} " + " ".join(f"{k}={'PASS' if c['status'] == 'pass' else 'FAIL'}" for k, c in report["controls"].items()))
    print(f"report: {out_dir / 'report.md'}")
    return report["exit_code"]


def _write_reports(report: dict, out_dir: Path, extra: dict) -> None:
    report = dict(report, run=extra)
    (out_dir / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + "\n")
    flat = {"wall_s": extra.get("wall_s", "?")} if extra.get("wall_s") is not None else {}
    (out_dir / "report.md").write_text(render_markdown(report, flat) + "\n")


def cmd_evaluate(args) -> int:
    spec = isc.load_script(args.script)
    tp = Path(args.trace)
    if not tp.is_file():
        raise isc.ScriptError(f"trace not found: {tp}")
    trace = json.loads(tp.read_text())
    report = evaluate_trace(spec, trace, load_baseline(args.baseline), strict_baseline=args.strict_baseline)
    out_dir = Path(args.out_dir or tp.parent)
    out_dir.mkdir(parents=True, exist_ok=True)
    _write_reports(report, out_dir, {})
    print(render_markdown(report))
    return report["exit_code"]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="controls_regression", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    v = sub.add_parser("validate")
    v.add_argument("script")
    c = sub.add_parser("compile")
    c.add_argument("script")
    c.add_argument("-o", "--out", required=True)
    r = sub.add_parser("run")
    r.add_argument("script")
    r.add_argument("--project", required=True)
    r.add_argument("--baseline")
    r.add_argument("--update-baseline", action="store_true")
    r.add_argument("--force", action="store_true", help="with --update-baseline: record even if checks failed")
    r.add_argument("--strict-baseline", action="store_true", help="a tracked metric with no baseline entry fails")
    r.add_argument("--out-dir")
    r.add_argument("--runs", type=int, default=1, help=">1: run Godot N times and require identical traces")
    r.add_argument("--godot")
    r.add_argument("--xvfb", action="store_true")
    r.add_argument("--lavapipe", action="store_true")
    r.add_argument("--windowed", action="store_true", help="do not pass --headless (use with --xvfb --lavapipe to render)")
    r.add_argument("--timeout", type=float, default=300)
    r.add_argument("--dry-run", action="store_true")
    e = sub.add_parser("evaluate")
    e.add_argument("script")
    e.add_argument("trace")
    e.add_argument("--baseline")
    e.add_argument("--strict-baseline", action="store_true")
    e.add_argument("--out-dir")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "validate":
            s = isc.load_script(a.script)
            print(f"ok: {s['name']}: {len(s['scenarios'])} scenario(s), {len(s['probes'])} probe(s)")
            return 0
        if a.cmd == "compile":
            Path(a.out).write_text(isc.dumps(isc.compile_script(isc.load_script(a.script))))
            return 0
        if a.cmd == "run":
            if a.runs < 1 or a.timeout <= 0:
                raise isc.ScriptError("--runs must be >= 1 and --timeout > 0")
            return cmd_run(a)
        return cmd_evaluate(a)
    except (isc.ScriptError, ev.EvalError) as ex:
        print(f"controls_regression: bad input: {ex}", file=sys.stderr)
        return 2
    except EnvProblem as ex:
        print(f"controls_regression: environment: {ex}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
