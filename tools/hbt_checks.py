#!/usr/bin/env python3
"""hbt_checks: run every automated test suite of White Hat, Black Tricks and report one summary.

Suites (all read-only with respect to game code):
  game          python -m pytest tests            (defender, inspector, transit, last-bus lab, sandbox, region map, this tool)
  campusos      python -m pytest tools/campusos   (audited CampusOS prototype)
  drift         read-only compare of campus_os/ vs tools/campusos/ (warning on drift; --strict fails)
  choicescript  python -m pytest choicescript_tests
  godot_runs    python -m pytest tools/godot_runs
  godot         godot_slice/tests/run_checks.sh   (needs Godot; opt-in with --with-godot)

Usage:
  python3 tools/hbt_checks.py                 # run all default suites
  python3 tools/hbt_checks.py --only game --only campusos
  python3 tools/hbt_checks.py --only drift --unified-diff
  python3 tools/hbt_checks.py --strict        # treat campus_os drift as a failure
  python3 tools/hbt_checks.py --with-godot    # also the headless Godot smoke checks
  python3 tools/hbt_checks.py --json          # machine-readable summary on stdout
  python3 tools/hbt_checks.py --list

Exit code: 0 all green (warnings allowed), 1 any suite failed/timed out, 2 bad arguments / missing suite directory.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Suite:
    name: str
    cwd: str                     # relative to root
    cmd: Sequence[str]
    default: bool = True
    timeout: int = 900
    parse: str = "pytest"        # "pytest" | "exit"


SUITES: Dict[str, Suite] = {s.name: s for s in [
    Suite("game", ".", (sys.executable, "-m", "pytest", "-q", "tests")),
    Suite("campusos", "tools/campusos", (sys.executable, "-m", "pytest", "-q")),
    Suite("drift", "campus_os", (sys.executable, "tools/campusos_drift.py"), parse="drift"),
    Suite("choicescript", "choicescript_tests", (sys.executable, "-m", "pytest", "-q"), timeout=1200),
    Suite("godot_runs", "tools/godot_runs", (sys.executable, "-m", "pytest", "-q")),
    Suite("godot", "godot_slice", ("bash", "tests/run_checks.sh"), default=False, timeout=1500, parse="exit"),
]}

_COUNT = re.compile(r"(\d+) (passed|failed|errors?|skipped|xfailed|xpassed|deselected|warnings?)")


def parse_pytest_summary(text: str) -> Dict[str, int]:
    """Counts from the last pytest summary line, e.g. '1 failed, 44 passed, 2 skipped in 2.1s'."""
    counts: Dict[str, int] = {}
    for line in reversed(text.strip().splitlines()):
        if " in " in line and _COUNT.search(line):
            for n, kind in _COUNT.findall(line):
                kind = "error" if kind.startswith("error") else ("warning" if kind.startswith("warning") else kind)
                counts[kind] = counts.get(kind, 0) + int(n)
            return counts
        if "no tests ran" in line:
            return {}
    return counts


@dataclass
class Result:
    name: str
    status: str                  # passed | failed | timeout | error | warning
    seconds: float
    returncode: Optional[int]
    counts: Dict[str, int] = field(default_factory=dict)
    tail: str = ""


def run_drift_suite(root: Path, *, unified: bool = False, strict: bool = False) -> Result:
    """Compare campus_os/ and tools/campusos/ in-process (read-only)."""
    t0 = time.time()
    try:
        from campusos_drift import compare_trees, format_report
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from campusos_drift import compare_trees, format_report
    left, right = root / "campus_os", root / "tools" / "campusos"
    report = compare_trees(left, right, unified=unified)
    text = format_report(report, unified=unified)
    counts = {
        "overlap": len(report.overlap),
        "identical": len(report.identical),
        "differ": len(report.diffs),
        "only_left": len(report.only_left),
        "only_right": len(report.only_right),
    }
    if report.error:
        status, rc = "error", 2
    elif not report.has_drift:
        status, rc = "passed", 0
    elif strict:
        status, rc = "failed", 1
    else:
        status, rc = "warning", 0
    return Result("drift", status, round(time.time() - t0, 2), rc, counts, text)


def run_suite(suite: Suite, root: Path = ROOT, timeout: Optional[int] = None,
              env: Optional[Dict[str, str]] = None, *,
              drift_strict: bool = False, drift_unified: bool = False) -> Result:
    if suite.parse == "drift":
        return run_drift_suite(root, unified=drift_unified, strict=drift_strict)
    cwd = root / suite.cwd
    if not cwd.is_dir():
        return Result(suite.name, "error", 0.0, None, tail=f"suite directory missing: {cwd}")
    t0 = time.time()
    try:
        proc = subprocess.Popen(list(suite.cmd), cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, errors="replace", env=env, start_new_session=True)
    except OSError as e:
        return Result(suite.name, "error", round(time.time() - t0, 2), None, tail=f"cannot start: {e}")
    try:
        out, _ = proc.communicate(timeout=timeout or suite.timeout)
        status = "passed" if proc.returncode == 0 else "failed"
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, _ = proc.communicate()
        status = "timeout"
    counts = parse_pytest_summary(out) if suite.parse == "pytest" else {}
    if status == "passed" and suite.parse == "pytest" and not counts.get("passed"):
        status = "failed"          # exit 0 but nothing ran is not green
        out += "\n[hbt_checks] pytest exited 0 but reported no passed tests"
    return Result(suite.name, status, round(time.time() - t0, 2), proc.returncode, counts,
                  "\n".join(out.strip().splitlines()[-25:]))


def select(only: Sequence[str], skip: Sequence[str], with_godot: bool) -> List[Suite]:
    for n in [*only, *skip]:
        if n not in SUITES:
            raise ValueError(f"unknown suite {n!r}; choose from: {', '.join(SUITES)}")
    names = list(only) if only else [n for n, s in SUITES.items() if s.default or (with_godot and n == "godot")]
    if with_godot and "godot" not in names and not only:
        names.append("godot")
    return [SUITES[n] for n in names if n not in skip]


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="hbt_checks", description=__doc__.split("\n\n")[0])
    ap.add_argument("--only", action="append", default=[], metavar="SUITE")
    ap.add_argument("--skip", action="append", default=[], metavar="SUITE")
    ap.add_argument("--with-godot", action="store_true")
    ap.add_argument("--root", default=str(ROOT), help="game root (default: this repo)")
    ap.add_argument("--timeout", type=int, help="override per-suite timeout (seconds)")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--verbose", "-v", action="store_true", help="print the output tail of passing suites too")
    ap.add_argument("--strict", action="store_true",
                    help="treat campus_os vs tools/campusos drift as a failure (default: warning)")
    ap.add_argument("--unified-diff", action="store_true",
                    help="include unified diffs in the drift report")
    a = ap.parse_args(argv)
    if a.list:
        for s in SUITES.values():
            print(f"{s.name:13} {'(opt-in) ' if not s.default else '':9}{s.cwd}: {' '.join(s.cmd[1:] if s.cmd[0] == sys.executable else s.cmd)}")
        return 0
    if a.timeout is not None and a.timeout <= 0:
        print("hbt_checks: --timeout must be > 0", file=sys.stderr)
        return 2
    root = Path(a.root).resolve()
    if not root.is_dir():
        print(f"hbt_checks: root not found: {root}", file=sys.stderr)
        return 2
    try:
        suites = select(a.only, a.skip, a.with_godot)
    except ValueError as e:
        print(f"hbt_checks: {e}", file=sys.stderr)
        return 2
    if not suites:
        print("hbt_checks: nothing selected", file=sys.stderr)
        return 2
    results = []
    for s in suites:
        if not a.json:
            print(f"== {s.name} ...", flush=True)
        results.append(run_suite(s, root, a.timeout, drift_strict=a.strict, drift_unified=a.unified_diff))
    failed = any(r.status in {"failed", "timeout", "error"} for r in results)
    warned = any(r.status == "warning" for r in results)
    ok = not failed
    if a.json:
        print(json.dumps({"ok": ok, "warnings": warned, "suites": [r.__dict__ for r in results]}, indent=2))
    else:
        print()
        for r in results:
            c = ", ".join(f"{v} {k}" for k, v in r.counts.items()) or "-"
            print(f"{r.status.upper():8} {r.name:13} {r.seconds:7.1f}s  {c}")
            if r.status != "passed" or a.verbose:
                print("\n".join("    " + l for l in r.tail.splitlines()))
        if failed:
            print("FAILURES")
        elif warned:
            print("ALL GREEN (with warnings)")
        else:
            print("ALL GREEN")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
