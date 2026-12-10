"""Lab 1 (vertical slice): the dean says the last bus runs empty. Is it?

Player writes `analyze(rows)` -> dict with:
  dean_avg            mean reported boardings per stop-row on the LAST route (2 dp)
  faulty_rows         number of LAST rows where sensor_ok == 0
  corrected_avg_by_stop  {stop: mean of boardings, using manual_count where the sensor failed} (2 dp)
  busiest_stop        stop with the highest corrected average
Fictional data only. Runs inside the CampusOS sandbox.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

from campus_os import sandbox

ROOT = Path(__file__).resolve().parent.parent
DATA = Path(__file__).with_name("data") / "last_bus_ridership.csv"
TOOL = "harbornet_transit_log_parser"
PASS_SCORE = 0.75

CHECKS = [  # (key, weight)
    ("dean_avg", 0.2), ("faulty_rows", 0.2), ("busiest_stop", 0.3), ("corrected_avg_by_stop", 0.3)]

STARTER = '''import statistics

def analyze(rows):
    # rows: list of dicts, every value is a string (like a raw CSV).
    # The dean says the last bus runs "empty". Prove or disprove it.
    # Hints: filter route == "LAST"; look at sensor_ok; manual_count is the driver's clipboard.
    return {"dean_avg": 0.0, "faulty_rows": 0, "corrected_avg_by_stop": {}, "busiest_stop": ""}
'''

REFERENCE_SOLUTION = '''def analyze(rows):
    last = [r for r in rows if r["route"] == "LAST"]
    dean = sum(int(r["boardings"]) for r in last) / len(last)
    faulty = [r for r in last if r["sensor_ok"] == "0"]
    totals, counts = {}, {}
    for r in last:
        n = int(r["boardings"])
        if r["sensor_ok"] == "0" and r["manual_count"] != "":
            n = int(r["manual_count"])
        totals[r["stop"]] = totals.get(r["stop"], 0) + n
        counts[r["stop"]] = counts.get(r["stop"], 0) + 1
    avg = {s: round(totals[s] / counts[s], 2) for s in totals}
    return {"dean_avg": round(dean, 2), "faulty_rows": len(faulty),
            "corrected_avg_by_stop": avg, "busiest_stop": max(avg, key=avg.get)}
'''


def load_rows(path: Path = DATA) -> list[dict]:
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def dataset_hash(path: Path = DATA) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def truth(rows: list[dict]) -> dict:
    """Trusted ground truth, computed independently of any submitted code."""
    last = [r for r in rows if r["route"] == "LAST"]
    tot: dict[str, list[int]] = {}
    for r in last:
        n = int(r["boardings"])
        if r["sensor_ok"] == "0" and r["manual_count"] != "":
            n = int(r["manual_count"])
        tot.setdefault(r["stop"], []).append(n)
    avg = {s: round(sum(v) / len(v), 2) for s, v in tot.items()}
    return {"dean_avg": round(sum(int(r["boardings"]) for r in last) / len(last), 2),
            "faulty_rows": sum(1 for r in last if r["sensor_ok"] == "0"),
            "corrected_avg_by_stop": avg, "busiest_stop": max(avg, key=avg.get)}


def _close(a, b, tol=0.011):
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(a - b) <= tol


def grade_result(res, want: dict) -> tuple[float, dict]:
    ok = {k: False for k, _ in CHECKS}
    if isinstance(res, dict):
        ok["dean_avg"] = _close(res.get("dean_avg"), want["dean_avg"])
        ok["faulty_rows"] = res.get("faulty_rows") == want["faulty_rows"]
        ok["busiest_stop"] = res.get("busiest_stop") == want["busiest_stop"]
        got = res.get("corrected_avg_by_stop")
        ok["corrected_avg_by_stop"] = (isinstance(got, dict) and set(got) == set(want["corrected_avg_by_stop"])
                                       and all(_close(got[s], v) for s, v in want["corrected_avg_by_stop"].items()))
    score = round(sum(w for k, w in CHECKS if ok[k]), 2)
    return score, ok


def _chain_hash(entry: dict) -> str:
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()


def load_profile(path) -> dict:
    if path and Path(path).exists():
        return json.loads(Path(path).read_text())
    return {"unlocked_tools": [], "receipts": []}


def evaluate(code: str, profile_path=None, timeout: float = 5.0, data: Path = DATA) -> dict:
    rows = load_rows(data)
    want = truth(rows)
    run = sandbox.run_code(code, "analyze", [rows], timeout)
    profile = load_profile(profile_path)
    if not run["ok"]:
        return {"passed": False, "score": 0.0, "checks": {}, "error": run["error"],
                "detail": run["detail"], "unlocked": False, "tools": profile["unlocked_tools"]}
    score, checks = grade_result(run["result"], want)
    # The headline finding must be right to count as evidence the dean was wrong.
    passed = score >= PASS_SCORE and checks["busiest_stop"] and checks["corrected_avg_by_stop"]
    receipt = {
        "lab": "last_bus", "dataset_sha256": dataset_hash(data),
        "code_sha256": hashlib.sha256(code.encode()).hexdigest(),
        "result": run["result"], "checks": checks, "score": score, "passed": bool(passed),
        "finding": ("Late-shift riders at %s were averaged away by the headline number."
                    % want["busiest_stop"]) if passed else "Evidence incomplete.",
        "prev": profile["receipts"][-1]["hash"] if profile["receipts"] else None,
    }
    receipt["hash"] = _chain_hash(receipt)
    unlocked = False
    if passed:
        if TOOL not in profile["unlocked_tools"]:
            profile["unlocked_tools"].append(TOOL)
            unlocked = True
    profile["receipts"].append(receipt)
    if profile_path:
        Path(profile_path).parent.mkdir(parents=True, exist_ok=True)
        Path(profile_path).write_text(json.dumps(profile, indent=2))
    return {"passed": bool(passed), "score": score, "checks": checks, "unlocked": unlocked,
            "tool": TOOL if passed else None, "tools": profile["unlocked_tools"], "receipt": receipt}


def submit(code: str, profile_path=None) -> dict:
    return evaluate(code, profile_path or str(ROOT / ".harbor_state" / "profile.json"))


def demo(args=None) -> int:
    """Playable CLI: `python -m labs.last_bus_lab [--solve | --file my.py] [--profile p.json]`"""
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--solve", action="store_true", help="run the reference solution")
    ap.add_argument("--file", help="your solution (defines analyze(rows))")
    ap.add_argument("--starter", action="store_true", help="print starter code")
    ap.add_argument("--profile", default=str(ROOT / ".harbor_state" / "profile.json"))
    a = ap.parse_args(args)
    if a.starter:
        print(STARTER)
        return 0
    rows = load_rows()
    last = [r for r in rows if r["route"] == "LAST"]
    print("DEAN: 'The last bus runs empty. Average %.2f riders per stop.'"
          % (sum(int(r["boardings"]) for r in last) / len(last)))
    print("Jules's PC: %d rows of fictional Harbor State bus logs. Mara closes the cafe at 23:40..." % len(rows))
    if not (a.solve or a.file):
        print("Run with --starter to get a template, then --file yours.py (or --solve for the reference).")
        return 0
    code = REFERENCE_SOLUTION if a.solve else Path(a.file).read_text()
    r = evaluate(code, a.profile)
    if "error" in r:
        print("Sandbox said %s: %s" % (r["error"], r["detail"]))
        return 1
    print("Score %.2f  checks=%s" % (r["score"], r["checks"]))
    if r["passed"]:
        print("EVIDENCE RECEIPT", r["receipt"]["hash"][:16], "|", r["receipt"]["finding"])
        print("TOOL UNLOCKED:" if r["unlocked"] else "Tool already unlocked:", TOOL)
        return 0
    print("Not enough evidence for the hearing yet. Try again.")
    return 1


if __name__ == "__main__":
    sys.exit(demo())
