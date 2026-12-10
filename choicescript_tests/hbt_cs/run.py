"""Run the ChoiceScript logic tests.

    python3 -m hbt_cs.run --seeds 200 --runs 20          # the standard suite
    python3 -m hbt_cs.run --seeds 30 --mutate bus_after_cutoff   # prove a check really catches its bug
    python3 -m hbt_cs.run --seeds 10 --tag time_of_day=night --tag npcs_present=mara   # steer the tags
    python3 -m hbt_cs.run --mutation-suite                # every deliberate bug must be caught

For each seed: generate a game, run ChoiceScript quicktest (every branch), then randomtest (--runs random
playthroughs), then re-check each playthrough's trace against the real slice data.
Exit code 0 = no new violations (known issues are listed but allowed unless --strict).
"""
from __future__ import annotations

import argparse
import collections
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from . import checks, gen
from . import world as W
from .tags import ALL_TAGS

TESTS_DIR = W.TESTS_DIR
CS_DIR = TESTS_DIR / "vendor" / "choicescript"
CS_URL = "https://github.com/dfabulich/choicescript.git"
CS_COMMIT = "60a6c3ee7393c9ee7e42650b8e1642ae38e3cb6a"  # pinned: the version these tests were built against
REPORTS = TESTS_DIR / "reports"
GENERATED = TESTS_DIR / "generated"


def ensure_choicescript() -> Path:
    if not shutil.which("node"):
        sys.exit("Node.js is missing. Install it (https://nodejs.org) and run again.")
    if not (CS_DIR / "randomtest.js").exists():
        if not shutil.which("git"):
            sys.exit("git is missing; install git or clone dfabulich/choicescript into vendor/choicescript yourself.")
        CS_DIR.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", CS_URL, str(CS_DIR)], check=True)
        subprocess.run(["git", "-C", str(CS_DIR), "checkout", "-q", CS_COMMIT], check=True)
    return CS_DIR


def node(args, timeout=120):
    p = subprocess.run(["node", *args], cwd=CS_DIR, capture_output=True, text=True, timeout=timeout)
    return p.returncode, p.stdout + p.stderr


INV = re.compile(r"Bug: (INV:[A-Z_]+)\s*(.*)")


def _fail_info(out: str) -> tuple[str, str]:
    m = INV.search(out)
    if m:
        return m.group(1)[4:], m.group(2).strip()[:200]
    m = re.search(r"(?:FAILED[:\n ]+)(.*)", out)
    return "CHOICESCRIPT_ERROR", (m.group(1).strip() if m else out.strip()[-200:])[:200]


def run_seed(seed: int, runs: int, tag_items, mutate, keep: bool, soft: bool = False) -> dict:
    name = f"hbt_{os.getpid()}_{seed}"
    gdir = CS_DIR / "web" / name
    res = {"seed": seed, "violations": [], "branches": [], "quick": None, "random": None, "tags": None, "final": [], "coverage": {}}
    try:
        man = gen.generate(seed, tag_items, gdir, trace=True, mutate=mutate, soft=soft)
        res["tags"] = man["tags"]
        res["notes"] = man["notes"]
        res["manifest_branches"] = man["branches"]
        res["spine"] = [s["scene"] for s in man["spine"]]
        res["overrides"] = 1 if "moving_day" in res["spine"] else 0
        code, out = node(["quicktest.js", name])
        res["quick"] = "QUICKTEST PASSED" in out
        if not res["quick"]:
            rid, msg = _fail_info(out)
            res["violations"].append({"source": "quicktest", "rule": rid, "msg": msg, "run": None})
        code, out = node(["randomtest.js", f"game={name}", f"num={runs}", f"seed={seed * 1000}", "showText=true"], timeout=300)
        res["random"] = "RANDOMTEST PASSED" in out
        if not res["random"]:
            rid, msg = _fail_info(out.split("*****Seed")[-1] if "*****Seed" in out else out)
            seeds = re.findall(r"^\*{5}Seed (\d+)", out, flags=re.M)
            res["violations"].append({"source": "randomtest", "rule": rid, "msg": msg, "run": int(seeds[-1]) if seeds else None})
        visited = set()
        for rs, text in checks.split_runs(out).items():
            ev = checks.parse_trace(text)
            for e in ev:
                if e.get("ev") == "branch":
                    visited.add(e["id"])
                elif e.get("ev") == "end":
                    res["final"].append({k: e.get(k) for k in ("how", "lab", "clue", "first_fall")})
            if "RANDOMTEST FAILED" in text:
                continue  # the run stopped on a *bug; the trace is partial
            for rule, msg in checks.check_run(ev):
                res["violations"].append({"source": "trace", "rule": rule, "msg": msg, "run": rs})
        res["branches"] = sorted(visited)
        # ChoiceScript's own line coverage (how many lines of the generated game ran at least once)
        code, cov = node(["randomtest.js", f"game={name}", f"num={runs}", f"seed={seed * 1000}", "showCoverage=true", "showChoices=false"], timeout=300)
        lines = [m for m in re.finditer(r"^(\w+) (\d+): (.*)$", cov, flags=re.M)]
        real = [m for m in lines if "[[T " not in m[3] and "*bug" not in m[3] and not m[3].strip().startswith("*comment") and m[3].strip()]
        res["coverage"] = {"lines": len(real), "hit": sum(1 for m in real if int(m[2]) > 0),
                           "bug_lines_hit": sum(1 for m in lines if "*bug" in m[3] and int(m[2]) > 0)}
        if keep or (res["violations"] and not mutate):
            dest = GENERATED / f"seed_{seed:04d}{'_' + '_'.join(mutate) if mutate else ''}"
            if dest.exists():
                shutil.rmtree(dest)
            shutil.copytree(gdir, dest)
            res["saved"] = str(dest.relative_to(TESTS_DIR))
    except Exception as e:  # keep going; report it
        res["violations"].append({"source": "harness", "rule": "HARNESS_ERROR", "msg": repr(e)[:200], "run": None})
    finally:
        shutil.rmtree(gdir, ignore_errors=True)
    return res


def run_suite(seeds, runs, tag_items, mutate, jobs, keep=0, soft=False) -> list[dict]:
    ensure_choicescript()
    seeds = list(seeds)
    out = []
    with cf.ProcessPoolExecutor(max_workers=jobs) as ex:
        futs = {ex.submit(run_seed, s, runs, tag_items, mutate, i < keep, soft): s for i, s in enumerate(seeds)}
        for f in cf.as_completed(futs):
            out.append(f.result())
    return sorted(out, key=lambda r: r["seed"])


def summarize(results, mutate=()):
    viol = collections.Counter()
    first = {}
    for r in results:
        for v in r["violations"]:
            viol[v["rule"]] += 1
            first.setdefault(v["rule"], (r["seed"], v))
    return viol, first


def coverage_report(results) -> dict:
    cov: dict = {"tags": {}, "branches": {}, "outcomes": {}, "cs_lines": {}}
    tagvals = collections.defaultdict(collections.Counter)
    for r in results:
        t = r["tags"] or {}
        tagvals["time_of_day"][t.get("time_of_day")] += 1
        tagvals["location(start)"][t.get("location")] += 1
        for k in t.get("npcs_present", []):
            tagvals["npcs_present(start)"][k] += 1
        if not t.get("npcs_present"):
            tagvals["npcs_present(start)"]["(nobody)"] += 1
        for h in ("athletic", "studious", "prankster"):
            tagvals[h][("high(>=60)" if t.get(h, 0) >= 60 else "low(<60)")] += 1
        tagvals["reputation"][t.get("reputation")] += 1
        for b in ("lab_passed", "clue_found", "registrar_pings", "day1", "rushes_tool"):
            tagvals[b][str(t.get(b))] += 1
    cov["tags"] = {k: dict(sorted(v.items(), key=lambda kv: str(kv[0]))) for k, v in tagvals.items()}
    possible, hit = set(), set()
    for r in results:
        possible.update(r.get("manifest_branches", []))
        hit.update(r["branches"])
    cov["branches"] = {"possible": len(possible), "hit": len(hit & possible), "never_hit": sorted(possible - hit)}
    out = collections.Counter()
    for r in results:
        for f in r["final"]:
            out[f"ended by {f['how']}"] += 1
            out[f"lab_passed={f['lab']}"] += 1
            out[f"clue_found={f['clue']}"] += 1
            out[f"first_fall={f['first_fall']}"] += 1
    cov["outcomes"] = dict(sorted(out.items()))
    lines = sum(r["coverage"].get("lines", 0) for r in results)
    hitl = sum(r["coverage"].get("hit", 0) for r in results)
    cov["cs_lines"] = {"lines": lines, "hit": hitl, "pct": round(100 * hitl / lines, 1) if lines else 0,
                       "bug_lines_hit": sum(r["coverage"].get("bug_lines_hit", 0) for r in results)}
    return cov


def write_report(results, runs, conf, mut_results, args, elapsed) -> tuple[str, bool]:
    viol, first = summarize(results)
    cov = coverage_report(results)
    known = checks.KNOWN_ISSUES
    findings = conf["findings"]
    new_findings = sorted(set(findings) - set(known))
    failed_checks = [c for c in conf["checks"] if not c["passed"]]
    n_runs = sum(runs for _ in results)
    quick_ok = sum(1 for r in results if r["quick"])
    rand_ok = sum(1 for r in results if r["random"])
    clean = not viol and not failed_checks and not new_findings and quick_ok == len(results) and rand_ok == len(results)
    if args.strict and findings:
        clean = False
    L = []
    L.append("# White Hat, Black Tricks: ChoiceScript logic test report")
    L.append("")
    L.append(f"- Seeds: {len(results)} (first {results[0]['seed'] if results else '-'}), random playthroughs each: {runs}, total playthroughs: {n_runs}")
    L.append(f"- Mutation under test: {', '.join(args.mutate) if args.mutate else 'none (the real rules)'}")
    L.append(f"- Tags given: {', '.join(args.tag) if args.tag else 'none (all filled from each seed)'}")
    L.append(f"- quicktest (every branch): {quick_ok}/{len(results)} games passed")
    L.append(f"- randomtest ({runs} playthroughs each): {rand_ok}/{len(results)} games passed")
    L.append(f"- Rule violations found: {sum(viol.values())}" + ("" if not viol else "  -> " + ", ".join(f"{k} x{v}" for k, v in viol.most_common())))
    L.append(f"- Backend/slice conformance checks: {len(conf['checks']) - len(failed_checks)}/{len(conf['checks'])} passed")
    L.append(f"- Known issues in the slice/backend (real, documented, not blocking): {len(findings)}")
    L.append(f"- Time: {elapsed:.0f}s")
    L.append(f"- **Result: {'PASS' if clean else 'FAIL'}**")
    L.append("")
    if viol:
        L.append("## Rule violations")
        for rule, n in viol.most_common():
            s, v = first[rule]
            L.append(f"- `{rule}` x{n}; first on seed {s} ({v['source']}, run {v['run']}): {v['msg']}")
        L.append("")
    L.append("## Real problems found in the slice / backend (known issues)")
    if not findings:
        L.append("None.")
    for fid, detail in findings.items():
        k = known.get(fid)
        tag = "KNOWN" if k else "NEW"
        L.append(f"- **{fid}** [{tag}, {k['severity'] if k else 'unrated'}]: {k['title'] if k else detail}")
        L.append(f"  - Evidence: {detail}")
        if k:
            L.append(f"  - Where: {k['where']}")
            L.append(f"  - Suggested fix: {k['fix']}")
    L.append("")
    if failed_checks:
        L.append("## Failed conformance checks")
        for c in failed_checks:
            L.append(f"- {c['name']}: {c['detail']}")
        L.append("")
    L.append("## Rules checked (inside the game with *bug, and again from the trace)")
    for line in RULES:
        L.append(f"- {line}")
    L.append("")
    L.append("## Coverage")
    L.append(f"- Story branches reached: {cov['branches']['hit']}/{cov['branches']['possible']}")
    if cov["branches"]["never_hit"]:
        L.append("  - never reached: " + ", ".join(cov["branches"]["never_hit"]))
    L.append(f"- ChoiceScript lines run at least once: {cov['cs_lines']['hit']}/{cov['cs_lines']['lines']} ({cov['cs_lines']['pct']}%); `*bug` lines that fired in a passing run: {cov['cs_lines']['bug_lines_hit']}")
    L.append("- Tag values across the seeds:")
    for k, v in cov["tags"].items():
        L.append(f"  - {k}: " + ", ".join(f"{a}={b}" for a, b in v.items()))
    L.append("- Where the playthroughs ended:")
    for k, v in cov["outcomes"].items():
        L.append(f"  - {k}: {v}")
    if mut_results:
        L.append("")
        L.append("## Mutation suite: does each check catch its bug?")
        for m, info in mut_results.items():
            L.append(f"- {m} ({info['what']}): **{'CAUGHT' if info['caught'] else 'MISSED'}**. In-game checks flagged {info['hits']}/{info['seeds']} seeds ({', '.join(info['rules']) or '-'}); with those switched off, the trace checker alone flagged {info['trace_hits']}/{info['seeds']} ({', '.join(info['trace_rules']) or '-'}).")
    notes = [(r["seed"], n) for r in results for n in (r.get("notes") or [])]
    if notes:
        L.append("")
        L.append(f"## Tag adjustments ({len(notes)}; the generator keeps tags legal)")
        for s, n in notes[:15]:
            L.append(f"- seed {s}: {n}")
        if len(notes) > 15:
            L.append(f"- ... and {len(notes) - 15} more (see report.json)")
    text = "\n".join(L) + "\n"
    REPORTS.mkdir(exist_ok=True)
    (REPORTS / "report.md").write_text(text)
    (REPORTS / "report.json").write_text(json.dumps({
        "result": "PASS" if clean else "FAIL", "seeds": len(results), "runs_each": runs,
        "violations": dict(viol), "known_issues": findings, "conformance": conf["checks"], "coverage": cov,
        "mutation_suite": mut_results,
        "per_seed": [{k: r[k] for k in ("seed", "quick", "random", "tags", "spine", "violations", "saved") if k in r} for r in results],
    }, indent=1, default=str))
    return text, clean


RULES = [
    "NPCs never follow Jules: an NPC is only shown where their own schedule puts them at that clock time (NPC_FOLLOWS_OR_TELEPORTS, NPC_OFF_SCHEDULE)",
    "Mara only appears where her schedule puts her at that hour (same checks; the Moving Day cameo is a marked, scripted exception)",
    "NPC lines come from the slice's schedule table, word for word (NPC_LINE_MISMATCH)",
    "Nobody is scheduled inside Jules's private apartment (NPC_IN_PRIVATE_HOME)",
    "The transit tool is only usable after the lab is passed, and the unlock matches the pass (TOOL_USED_WITHOUT_LAB, TOOL_UNLOCK_MISMATCH)",
    "A clue can only be found by running the tool, on logs that really contain it (CLUE_WITHOUT_TOOL, CLUE_NOT_IN_LOGS)",
    "No boarding after 23:45, and only when a bus is at the stop (BUS_BOARDED_AFTER_LAST, BUS_BOARDED_NO_BUS)",
    "The clock never runs backwards or past midnight (CLOCK_BACKWARDS, CLOCK_PAST_MIDNIGHT)",
    f"First Fall only happens when athletic is {W.ATHLETIC_HIGH}+ and the person who takes the fall is at the landing by schedule (FIRST_FALL_NOT_ATHLETIC, FIRST_FALL_NO_WITNESS)",
    "Jules never punches down: every punch lands on a punch-up target, never a bystander (PUNCH_DOWN, PUNCH_ON_BYSTANDER)",
]


def mutation_suite(seeds, runs, jobs) -> dict:
    out = {}
    for m in gen.MUTATIONS:
        res = run_suite(seeds, runs, [], [m], jobs)
        rules = collections.Counter(v["rule"] for r in res for v in r["violations"])
        hits = sum(1 for r in res if r["violations"])
        soft = run_suite(seeds, runs, [], [m], jobs, soft=True)  # in-game *bug checks off: only the trace checker can catch it
        shits = sum(1 for r in soft if any(v["source"] == "trace" for v in r["violations"]))
        srules = collections.Counter(v["rule"] for r in soft for v in r["violations"] if v["source"] == "trace")
        out[m] = {"caught": hits > 0 and shits > 0, "hits": hits, "seeds": len(res), "rules": sorted(rules),
                  "trace_hits": shits, "trace_rules": sorted(srules), "what": gen.MUTATIONS[m]}
        print(f"  mutation {m}: in-game {'CAUGHT' if hits else 'MISSED'} ({hits}/{len(res)} seeds), "
              f"trace-only {'CAUGHT' if shits else 'MISSED'} ({shits}/{len(res)}) {sorted(rules)}", flush=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seeds", type=int, default=200, help="how many seeds to generate and test")
    ap.add_argument("--start", type=int, default=0, help="first seed")
    ap.add_argument("--runs", type=int, default=20, help="random playthroughs per seed")
    ap.add_argument("--tag", action="append", default=[], help=f"fix a tag for every seed; tags: {', '.join(ALL_TAGS)}")
    ap.add_argument("--mutate", action="append", default=[], choices=sorted(gen.MUTATIONS))
    ap.add_argument("--mutation-suite", action="store_true", help="also check that every deliberate bug is caught")
    ap.add_argument("--strict", action="store_true", help="known slice/backend issues count as failures")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--keep", type=int, default=3, help="save the first N generated games under generated/")
    a = ap.parse_args(argv)
    t0 = time.time()
    ensure_choicescript()
    seeds = range(a.start, a.start + a.seeds)
    print(f"ChoiceScript tests: {len(seeds)} seeds x {a.runs} playthroughs, {a.jobs} workers", flush=True)
    conf = checks.conformance()
    results = run_suite(seeds, a.runs, a.tag, a.mutate, a.jobs, a.keep)
    mut = None
    if a.mutation_suite:
        print("Mutation suite (deliberate bugs must be caught):", flush=True)
        mut = mutation_suite(range(a.start, a.start + min(a.seeds, 40)), min(a.runs, 15), a.jobs)
    text, clean = write_report(results, a.runs, conf, mut, a, time.time() - t0)
    print(text)
    print(f"Report saved to {REPORTS.relative_to(TESTS_DIR.parent)}/report.md and report.json")
    if mut and not all(m["caught"] for m in mut.values()):
        return 1
    if a.mutate:  # a mutated run is supposed to fail; the exit code says whether it did
        return 0 if any(r["violations"] for r in results) else 1
    return 0 if clean else 1


if __name__ == "__main__":
    sys.exit(main())
