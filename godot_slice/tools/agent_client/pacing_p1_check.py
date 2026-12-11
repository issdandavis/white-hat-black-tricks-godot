#!/usr/bin/env python3
"""Dec 10 pacing review P1 check (studio/handoff/gamer-grok/pacing_review_day1_day2/review.md, P1 #1-#6).

Two parts, both sim-clock only:
 1. pacing_p1_check.gd: a headless run of the real main.tscn that measures each P1 (teach line, toast
    queue, roam finds card, Day 1 class beacon after the 08:30 seat closes, Day 2 afternoon card + beacon,
    [T] snapping). Prints PACING_P1_CHECK PASS 6/6.
 2. a live AgentBridge copy (fast, headless): [T] through `low {buttons:{skip_hour:true}}`
    - FIRST DAY 07:30 (clock off): ignored, clock stays 07:30
    - DAY TWO 07:00: 4 presses stop at 09:45, MATH 98 not skipped, then a held press skips on purpose
Usage: python3 tools/agent_client/pacing_p1_check.py [--port 19262]
Prints PACING_P1_PY PASS and exits 0 when every check passes.
"""
import argparse
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import GODOT, SLICE, Bridge, launch  # noqa: E402


def run_gd(log_dir):
    out = os.path.join(log_dir, "pacing_p1_check_gd.log")
    with open(out, "w") as f:
        rc = subprocess.call([GODOT, "--headless", "--fixed-fps", "60", "--path", SLICE, "-s",
                              "res://tools/agent_client/pacing_p1_check.gd", "--", "--day1"],
                             stdout=f, stderr=subprocess.STDOUT, timeout=900)
    lines = [ln.rstrip() for ln in open(out, encoding="utf-8", errors="replace") if ln.startswith("PACING_P1")]
    return rc == 0 and any(ln.startswith("PACING_P1_CHECK PASS") for ln in lines), lines


def bridge_part(port, log_dir):
    checks = []
    proc = launch(port=port, fast=True, log=os.path.join(log_dir, "pacing_p1_bridge.jsonl"),
                  stdout_path=os.path.join(log_dir, "pacing_p1_bridge_godot.log"))
    b = None
    try:
        b = Bridge(port)

        def tap():
            return b.call("low", buttons={"skip_hour": True}, frames=2)

        def obs():
            return b.call("observe")["obs"]

        b.call("reset", seed=1, start="day1")
        tap()
        b.call("low", frames=4)
        o = obs()
        checks.append(("day1 clock off: [T] ignored (07:30)", o["clock"] == "07:30", o["clock"] + " · " + o.get("toast", "")[:60]))

        b.call("reset", seed=1, start="day2")
        mins = []
        for _ in range(4):
            tap()
            b.call("low", frames=4)
            mins.append(obs()["minute"])
        o = obs()
        skipped = any(d.get("deed") == "math_skip" for d in o["meters"]["today"])
        checks.append(("day2 4x[T] stops at 09:45", all(584.9 <= m < 586.5 for m in mins), str(mins)))
        checks.append(("day2 MATH 98 not skipped, still step class", (not skipped) and o["objective"]["step"] == "class", o["objective"]["step"]))
        checks.append(("day2 [T] toast names MATH 98", "MATH 98" in o.get("toast", ""), o.get("toast", "")[:80]))
        b.call("low", buttons={"skip_hour": True}, frames=110)    # hold ~1.8 s
        b.call("low", frames=6)
        o = obs()
        skipped = any(d.get("deed") == "math_skip" for d in o["meters"]["today"])
        checks.append(("day2 hold [T]: skipped on purpose, stops at 10:50", skipped and 650 <= o["minute"] < 660, "%s %s" % (o["clock"], o["objective"]["step"])))
    finally:
        if b:
            try:
                b.call("quit")
            except Exception:
                pass
            b.close()
        try:
            proc.wait(30)
        except Exception:
            proc.kill()
    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=19262)
    a = ap.parse_args()
    log_dir = os.path.join(SLICE, "logs", "agent_runs")
    os.makedirs(log_dir, exist_ok=True)
    ok_gd, lines = run_gd(log_dir)
    for ln in lines:
        print(ln[:400])
    checks = bridge_part(a.port, log_dir)
    ok = ok_gd
    for name, good, info in checks:
        print("BRIDGE", "PASS" if good else "FAIL", name, "·", info)
        ok = ok and good
    print("PACING_P1_PY", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
