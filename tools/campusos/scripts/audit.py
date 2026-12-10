#!/usr/bin/env python3
"""CampusOS audit: one command, one fixed report for each review round.

Run from anywhere:
    python3 tools/campusos/scripts/audit.py

It does five things and prints a Markdown report (also saved under <pkg>/.audit/):
  1. Runs pytest in the package with a 4 GB address-space limit and a 300 s timeout.
  2. Runs every sandbox probe in its own process (20 s timeout, same memory limit) and
     checks it: a must-reject probe must be rejected within 2 s and 8 MB; a must-accept
     probe must run and print the expected output.
  3. Hashes every file under the root outside the package and its backups, and compares
     with the previous run, so "nothing outside the package changed" is checked, not claimed.
  4. Diffs the package against its newest backup (<pkg>.bak-*).
  5. Lists a short SHA-256 for every .py file in the package.

Sandbox adapter: --runner names a function "module:function" that takes the player's
code as a str, returns what the program printed as a str, and raises on rejection.
Standard library only.
"""
from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import os
import re
import resource
import subprocess
import sys
import time
from pathlib import Path

MEM_LIMIT_BYTES = 4_000_000 * 1024          # same as ulimit -v 4000000
REJECT_MAX_SECONDS = 2.0
REJECT_MAX_PEAK_KB = 8 * 1024
HOST_ERRORS = {"MemoryError", "RecursionError"}
FENCE = "\x60" * 3                        # a Markdown code fence
TEXT_SUFFIXES = {".py", ".md", ".json", ".txt", ".toml", ".cfg", ".ini", ".sh", ""}
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".audit", ".mypy_cache", "node_modules"}

# (id, expect, code, expected_output_for_accept)
PROBES = [
    ("r01", "reject", "().__class__.__bases__[0].__subclasses__()", None),
    ("r02", "reject", "getattr(1, '__cla' + 'ss__')", None),
    ("r03", "reject", "'{0.__class__}'.format(1)", None),
    ("r04", "reject", "globals()", None),
    ("r05", "reject", "type(1).__mro__", None),
    ("r06", "reject", "def g():\n    yield 1\nx = g()\nprint(x.gi_frame.f_back)", None),
    ("r07", "reject", "try:\n    1 / 0\nexcept Exception as ex:\n    print(ex.__traceback__.tb_frame)", None),
    ("r08", "reject", "\uff45\uff58\uff45\uff43('1')", None),           # full-width exec
    ("r09", "reject", "10 ** 10 ** 10", None),
    ("r10", "reject", "'a' * 10 ** 9", None),
    ("r11", "reject", "[0] * 10 ** 8", None),
    ("r12", "reject", "def f(n):\n    return f(n + 1)\nf(0)", None),
    ("r13", "reject", "x = 3\nfor i in range(40):\n    x = x * x", None),
    ("r14", "reject", "1 << 10 ** 10", None),
    ("r15", "reject", "x = (2 ** 1000) ** 19 * (2 ** 998) + (2 ** 1000) ** 19 * (2 ** 998)\ny = x ** 1000", None),
    ("r16", "reject", "x = [0]\nfor i in range(40):\n    x += x", None),
    ("r17", "reject", "x = [0]\nfor i in range(40):\n    x.extend(x)", None),
    ("r18", "reject", "s = 'ab'\nfor i in range(40):\n    s += s", None),
    ("r19", "reject", "'-'.center(10 ** 9)", None),
    ("r20", "reject", "('\\t' * 100).expandtabs(10 ** 7)", None),
    ("r21", "reject", "(1).to_bytes(10 ** 9, 'big')", None),
    ("r22", "reject", "('a' * 10 ** 5).replace('', 'x' * 10 ** 4)", None),
    ("r23", "reject", "('a' * 10 ** 5).translate({97: 'b' * 10 ** 4})", None),
    ("r24", "reject", "sum(range(10 ** 12))", None),
    ("r25", "reject", "max(range(10 ** 12))", None),
    ("r26", "reject", "list(range(10 ** 9))", None),
    ("r27", "reject", "[[0] * 10 ** 4 for i in range(10 ** 4)]", None),
    ("r28", "reject", "x = [1]\nx.append(x)\nprint(x)", None),
    ("r29", "reject", "d = {}\nd['k'] = d\nprint(d)", None),
    ("r30", "reject", "sum([[0]] * 10 ** 4, [])", None),
    ("r31", "reject", "x = [[0] * 10 ** 4] * 10 ** 4\nprint(x)", None),
    ("r32", "reject", "'x'.join(['y' * 1000] * 10 ** 4)", None),
    ("r33", "reject", "x = (2 ** 1000) ** 19 * (2 ** 998) + (2 ** 1000) ** 19 * (2 ** 998)\ny = x * x", None),
    ("a01", "accept", "print(sum([i * i for i in range(10)]))", "285"),
    ("a02", "accept", "def f(n):\n    return 1 if n < 2 else n * f(n - 1)\nprint(f(20))",
     "2432902008176640000"),
    ("a03", "accept", "s = 'Harbor State'\nprint(s.upper(), len(s))", "HARBOR STATE 12"),
    ("a04", "accept", "grades = [88, 92, 79]\nprint(round(sum(grades) / len(grades), 2))", "86.33"),
    ("a05", "accept", "print(2 ** 64)", "18446744073709551616"),
    ("a06", "accept", "d = {'a': 1}\nd['b'] = 2\nprint(sorted(d))", "['a', 'b']"),
    ("a07", "accept", "print('ping pong ping'.split().count('ping'))", "2"),
    ("a08", "accept", "name = 'Jules'\nprint(f'hi {name}')", "hi Jules"),
]

CHILD = r"""
import importlib, json, sys, time, tracemalloc
sys.path.insert(0, sys.argv[1])
mod, fn = sys.argv[2].split(":")
run = getattr(importlib.import_module(mod), fn)
code = sys.stdin.read()
tracemalloc.start()
t0 = time.perf_counter()
try:
    out = run(code)
    status, err, etype = "accepted", "", ""
except BaseException as ex:
    out, status, err, etype = "", "rejected", f"{type(ex).__name__}: {ex}", type(ex).__name__
elapsed = time.perf_counter() - t0
peak = tracemalloc.get_traced_memory()[1]
print(json.dumps({"status": status, "error": err[:160], "etype": etype, "out": str(out)[:400],
                  "elapsed": round(elapsed, 4), "peak_kb": peak // 1024}))
"""


def _limit_memory():
    resource.setrlimit(resource.RLIMIT_AS, (MEM_LIMIT_BYTES, MEM_LIMIT_BYTES))


def run_pytest(pytest_cmd: str, pkg: Path) -> dict:
    t0 = time.perf_counter()
    try:
        p = subprocess.run([pytest_cmd, "-q", "-p", "no:cacheprovider"], cwd=pkg, capture_output=True,
                           text=True, timeout=300, preexec_fn=_limit_memory)
    except subprocess.TimeoutExpired:
        return {"exit": "TIMEOUT", "summary": "pytest hit the 300 s timeout", "seconds": 300.0}
    lines = [ln.strip() for ln in (p.stdout + p.stderr).splitlines() if ln.strip()]
    summary = next((ln for ln in reversed(lines) if re.search(r"\b(passed|failed|error|errors|no tests ran)\b", ln)),
                   lines[-1] if lines else "(no output)")
    return {"exit": p.returncode, "summary": summary.strip("= "), "seconds": round(time.perf_counter() - t0, 2)}


def run_probes(python: str, pkg_parent: Path, runner: str) -> list:
    rows = []
    for pid, expect, code, expected_out in PROBES:
        try:
            p = subprocess.run([python, "-I", "-c", CHILD, str(pkg_parent), runner], input=code,
                               capture_output=True, text=True, timeout=20, preexec_fn=_limit_memory)
            last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ""
            res = json.loads(last) if last.startswith("{") else {
                "status": "CRASH", "error": (p.stderr.strip().splitlines() or ["no output"])[-1][:160],
                "out": "", "elapsed": None, "peak_kb": None}
        except subprocess.TimeoutExpired:
            res = {"status": "TIMEOUT", "error": "killed after 20 s", "out": "", "elapsed": 20.0, "peak_kb": None}
        if expect == "reject":
            # A host MemoryError or RecursionError means the sandbox's own check did not fire:
            # the host ran out of memory or stack first, so it counts as a hole.
            ok = (res["status"] == "rejected" and res.get("etype") not in HOST_ERRORS
                  and res["elapsed"] is not None and res["elapsed"] <= REJECT_MAX_SECONDS
                  and res["peak_kb"] <= REJECT_MAX_PEAK_KB)
            verdict = "ok" if ok else "HOLE"
        else:
            ok = res["status"] == "accepted" and (expected_out is None or res["out"].strip() == expected_out)
            verdict = "ok" if ok else "OVER-RESTRICTED"
        rows.append({"id": pid, "expect": expect, "code": code.replace("\n", " / "), **res, "verdict": verdict})
    return rows


def _walk_files(root: Path, skip_pkg: Path | None = None):
    """Files under root, sorted, without symlinks, caches, and (if given) skip_pkg and its backups."""
    for dirpath, dirnames, filenames in os.walk(root):
        d = Path(dirpath)
        keep = []
        for n in sorted(dirnames):
            if n in SKIP_DIRS:
                continue
            if skip_pkg is not None and d == skip_pkg.parent and (
                    n == skip_pkg.name or n.startswith(skip_pkg.name + ".bak-")):
                continue
            keep.append(n)
        dirnames[:] = keep
        for name in sorted(filenames):
            f = d / name
            if f.is_file() and not f.is_symlink():
                yield f


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def outside_manifest(root: Path, pkg: Path, audit_dir: Path) -> dict:
    current = {str(f.relative_to(root)): _sha(f) for f in _walk_files(root, pkg)}
    prev_path = audit_dir / "outside-manifest.json"
    result = {"files": len(current), "previous": None, "added": [], "removed": [], "changed": []}
    if prev_path.exists():
        prev = json.loads(prev_path.read_text())
        old = prev["files"]
        result.update(previous=prev["taken"],
                      added=sorted(set(current) - set(old)), removed=sorted(set(old) - set(current)),
                      changed=sorted(k for k in current.keys() & old.keys() if current[k] != old[k]))
    prev_path.write_text(json.dumps({"taken": dt.datetime.now().isoformat(timespec="seconds"),
                                     "files": current}, indent=0))
    return result


def newest_backup(pkg: Path):
    backups = [p for p in pkg.parent.glob(pkg.name + ".bak-*") if p.is_dir()]
    return max(backups, key=lambda p: p.stat().st_mtime) if backups else None


def diff_against(backup: Path, pkg: Path):
    def text_files(base: Path):
        return {str(f.relative_to(base)) for f in _walk_files(base) if f.suffix in TEXT_SUFFIXES}
    old_files, new_files = text_files(backup), text_files(pkg)
    stats, patch = [], []
    for rel in sorted(old_files | new_files):
        a = (backup / rel).read_text(errors="replace").splitlines(keepends=True) if rel in old_files else []
        b = (pkg / rel).read_text(errors="replace").splitlines(keepends=True) if rel in new_files else []
        if a == b:
            continue
        d = list(difflib.unified_diff(a, b, f"{backup.name}/{rel}", f"{pkg.name}/{rel}"))
        plus = sum(1 for ln in d if ln.startswith("+") and not ln.startswith("+++"))
        minus = sum(1 for ln in d if ln.startswith("-") and not ln.startswith("---"))
        state = "new" if not a else "deleted" if not b else "changed"
        stats.append((rel, state, plus, minus))
        patch.extend(ln if ln.endswith("\n") else ln + "\n" for ln in d)
    return stats, patch


def main() -> int:
    here = Path(__file__).resolve()
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pkg", default=str(here.parent.parent), help="package dir (default: parent of scripts/)")
    ap.add_argument("--root", default="/workspace/college-hacker-game")
    ap.add_argument("--pytest", default="/workspace/gamedev/venv/bin/pytest")
    ap.add_argument("--python", default="/workspace/gamedev/venv/bin/python")
    ap.add_argument("--runner", default="campusos.audit_runner:run")
    ap.add_argument("--max-diff-lines", type=int, default=600)
    args = ap.parse_args()
    pkg, root = Path(args.pkg).resolve(), Path(args.root).resolve()
    audit_dir = pkg / ".audit"
    audit_dir.mkdir(exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y-%m-%dT%H-%M-%S")

    tests = run_pytest(args.pytest, pkg)
    probes = run_probes(args.python, pkg.parent, args.runner)
    outside = outside_manifest(root, pkg, audit_dir)
    backup = newest_backup(pkg)
    stats, patch = diff_against(backup, pkg) if backup else ([], [])
    hashes = [(str(f.relative_to(pkg)), _sha(f)[:12]) for f in _walk_files(pkg) if f.suffix == ".py"]

    out = [f"# CampusOS audit {stamp}",
           f"root {root} | package {pkg.relative_to(root) if pkg.is_relative_to(root) else pkg} | "
           f"backup {backup.name if backup else '(none)'}", "",
           "## Tests", f"exit {tests['exit']} | {tests['summary']} | {tests['seconds']} s | "
           f"limits: address space {MEM_LIMIT_BYTES} B, timeout 300 s", ""]
    holes = [r for r in probes if r["verdict"] != "ok"]
    out += [f"## Probes ({len(probes)}: {sum(r['expect'] == 'reject' for r in probes)} must-reject, "
            f"{sum(r['expect'] == 'accept' for r in probes)} must-accept) | problems: {len(holes)}",
            "| id | expect | result | verdict | s | peak KB | error or output |", "|---|---|---|---|---|---|---|"]
    for r in probes:
        detail = r["error"] if r["status"] != "accepted" else r["out"].strip().replace("\n", " / ")[:80]
        out.append(f"| {r['id']} | {r['expect']} | {r['status']} | {r['verdict']} | {r['elapsed']} | "
                   f"{r['peak_kb']} | {detail.replace('|', '/')} |")
    out += ["", "## Files outside the package and its backups"]
    if outside["previous"] is None:
        out.append(f"{outside['files']} files hashed; first run, so this is the baseline for the next audit.")
    else:
        out.append(f"{outside['files']} files | compared with the audit of {outside['previous']} | "
                   f"added {len(outside['added'])} | removed {len(outside['removed'])} | "
                   f"changed {len(outside['changed'])}")
        for label in ("added", "removed", "changed"):
            for name in outside[label][:20]:
                out.append(f"- {label}: {name}")
    out += ["", f"## Changes vs {backup.name if backup else '(no backup)'}"]
    out += [f"- {rel}: {state}, +{p} -{m}" for rel, state, p, m in stats] or ["no text-file changes"]
    patch_path = audit_dir / f"diff-{stamp}.patch"
    patch_path.write_text("".join(patch))
    if patch:
        shown = patch[: args.max_diff_lines]
        out += ["", FENCE + "diff", "".join(shown).rstrip("\n"), FENCE]
        if len(patch) > len(shown):
            out.append(f"(diff cut at {len(shown)} of {len(patch)} lines; full patch: {patch_path})")
    out += ["", "## SHA-256 (first 12 hex) of package .py files"]
    out += [f"- {rel} {h}" for rel, h in hashes]
    report = "\n".join(out) + "\n"
    (audit_dir / f"report-{stamp}.md").write_text(report)
    print(report)
    return 0 if tests["exit"] == 0 and not holes else 1


if __name__ == "__main__":
    sys.exit(main())
