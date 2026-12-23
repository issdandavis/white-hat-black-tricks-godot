#!/usr/bin/env python3
"""Play FIRST DAY through the agent bridge with high-level actions only (standard library).

It reads each observation and decides: go to the objective's target, use [E] on it, answer menus,
let Ione lead the tour, sit the first class, take the Training Room, collect the three first-day
finds, wait for evening, walk home before the last bus and sleep. No coordinates are hard-coded:
every target id comes from the observation (objective.target_id, nearby, focus, menu).

    python3 play_day1.py                       # launch a fast headless copy on port 8765
    python3 play_day1.py --connect --port 8765 # use a bridge that's already running
    python3 play_day1.py --seed 3 --actions-out acts.json   # also save the action list (for replay)
Writes logs/agent_runs/<name>.jsonl (the bridge's step log) and <name>.md (summary).
"""
import argparse
import datetime
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import SLICE, Bridge, launch  # noqa: E402

GOOD_MENU_WORDS = ["Training", "Sleep", "Take out"]


class Player:
    def __init__(self, bridge, max_steps=400):
        self.b = bridge
        self.max_steps = max_steps
        self.actions = []
        self.trace = []
        self.errors = 0
        self.obs = None

    def act(self, action, **kw):
        r = self.b.call(action, **kw)
        self.actions.append(dict(kw, action=action))
        self.obs = r.get("obs", self.obs)
        ok = r.get("ok")
        if not ok:
            self.errors += 1
        o = self.obs or {}
        self.trace.append((len(self.actions), action, kw, ok, (r.get("error") or {}).get("code"),
                           o.get("clock"), (o.get("objective") or {}).get("step")))
        return r

    def pick(self, menu):
        choices = menu["choices"]
        title = menu.get("title", "")
        for w in GOOD_MENU_WORDS:
            for c in choices:
                if c["text"].startswith(w) and "locked" not in c["text"]:
                    return c["index"]
        if title.startswith("Q"):          # class question: first option (the agent doesn't know Python yet)
            return 0
        return choices[-1]["index"]        # otherwise the polite way out ("Close the box", "That's enough")

    def run(self, seed):
        r = self.act("reset", seed=seed, start="day1")
        if not r.get("ok"):
            raise SystemExit("reset failed: %s" % r.get("error"))
        evening = False
        while len(self.actions) < self.max_steps:
            o = self.obs
            recent = [t[4] for t in self.trace[-4:]]
            if len(recent) == 4 and recent[0] and len(set(recent)) == 1:
                # the same error four times: stop instead of looping (the summary shows where)
                return False
            if o["done"]:
                return True
            obj = o["objective"]
            step = obj["step"]
            if o["menu"]:
                self.act("choose", index=self.pick(o["menu"]))
                continue
            if o["in_dive"]:
                self.act("wait", minutes=5)
                continue
            if o["busy"]:
                self.act("wait", minutes=1)
                continue
            tid = obj.get("target_id") or ""
            if step == "tour":
                r = self.act("go_to", target="ione", gait="jog")
                self.act("wait", seconds=8)       # let her speak and walk on to the next stop
                continue
            if step in ("roam", "home"):
                finds = obj.get("finds", [])
                if step == "home" and "lookout" not in finds and o["minute"] < 20 * 60:
                    # golden hour already, but there's time for the last find before heading home
                    r = self.act("go_to", target="find:lookout", gait="sprint", timeout_s=400)
                    if r.get("ok"):
                        self.act("wait", seconds=2)
                        continue
                if len(finds) >= 3 or step == "home":
                    bed = [n for n in o["nearby"] if n["id"] == "beat:bed"]
                    near_bed = bool(bed) and bed[0]["distance"] < 3.0
                    if not near_bed:
                        # home first (walking takes game time: ~2 game minutes per real second of travel)
                        self.act("go_to", target="beat:bed", gait="sprint", timeout_s=400)
                        continue
                    if not evening and o["clock_on"] and o["minute"] < 21 * 60:
                        # real free time at home: an evening skip like [T], well before the 23:45 last bus
                        self.act("wait", minutes=min(60, 21 * 60 - o["minute"]), skip=True)
                        if self.obs["minute"] >= 21 * 60 - 0.5:
                            evening = True
                        continue
                    self.act("sleep")                   # sleep steps right up to the bed if needed
                    continue
                if tid.startswith("gull:"):
                    r = self.act("go_to", target=tid, gait="jog", timeout_s=300)
                    self.act("wait", seconds=4)        # a staring contest takes a few seconds
                    continue
                if tid == "find:lookout":
                    self.act("go_to", target=tid, gait="sprint", timeout_s=400)
                    self.act("wait", seconds=2)
                    continue
            if not tid:
                self.act("wait", minutes=5)
                continue
            if ":locked:" in tid:                        # door not open yet
                self.act("wait", minutes=15, skip=bool(o["clock_on"]))
                continue
            focus = (o.get("focus") or {}).get("id")
            if focus == tid.split("#")[0]:
                self.act("interact", id=tid)
                continue
            r = self.act("go_to", target=tid, gait="jog", timeout_s=400)
            if r.get("ok") and r["result"].get("arrived"):
                f2 = (self.obs.get("focus") or {}).get("id")
                if f2 != tid.split("#")[0] and not tid.startswith("ione"):
                    self.act("interact", id=tid)        # steps right up to it, then [E]
        return False


def write_summary(path_md, log_path, p, seed, wall, ok):
    o = p.obs or {}
    obj = o.get("objective") or {}
    steps_seen = []
    for t in p.trace:
        if t[6] and (not steps_seen or steps_seen[-1] != t[6]):
            steps_seen.append(t[6])
    counts = {}
    for a in p.actions:
        counts[a["action"]] = counts.get(a["action"], 0) + 1
    lines = [
        "# Agent run: FIRST DAY (play_day1.py)",
        "",
        "- When: %s PT" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "- Seed: %d · result: **%s**" % (seed, "FIRST DAY complete" if ok else "not finished"),
        "- Steps (bridge actions): %d · errors returned: %d" % (len(p.actions), p.errors),
        "- Game time: day %s %s · sim time %.1f s · wall time %.1f s" % (o.get("day"), o.get("clock"), o.get("sim_s", 0.0), wall),
        "- Ending state: step `%s`, finds %s, credits %s, license %s, money $%s, area %s" % (
            obj.get("step"), obj.get("finds"), o.get("credits"), o.get("license"), o.get("money"), o.get("area")),
        "- Mission steps passed: %s" % " → ".join(steps_seen),
        "- Actions used: %s" % ", ".join("%s ×%d" % kv for kv in sorted(counts.items())),
        "- Step log (JSONL, one line per step): `%s`" % os.path.relpath(log_path, SLICE),
        "",
        "Only high-level actions; every target id came from the observation (objective.target_id, focus, menu).",
        "- Ends on the night summary card: **%s**%s" % ("yes" if o.get("summary") else "NO",
            (" (abs_day %s, dive note \"%s\", money $%s from $%s)" % (o["summary"].get("abs_day"), o["summary"].get("dive_note"),
             o["summary"].get("money"), o["summary"].get("money_start"))) if o.get("summary") else ""),
        "",
        "## Summary card (obs.summary)",
        "",
        "```json",
        json.dumps(o.get("summary"), indent=1),
        "```",
        "",
        "## Trace",
        "",
        "| # | action | args | ok | error | clock | step |",
        "|---|---|---|---|---|---|---|",
    ]
    for t in p.trace:
        lines.append("| %d | %s | %s | %s | %s | %s | %s |" % (t[0], t[1], json.dumps(t[2])[:60].replace("|", "/"), t[3], t[4] or "", t[5], t[6]))
    open(path_md, "w").write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--connect", action="store_true", help="connect to a running bridge instead of launching one")
    ap.add_argument("--windowed", action="store_true", help="launch with rendering (not fast mode)")
    ap.add_argument("--name", default=None)
    ap.add_argument("--actions-out", default=None)
    args = ap.parse_args()
    name = args.name or "day1_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + "_seed%d" % args.seed
    out_dir = os.path.join(SLICE, "logs", "agent_runs")
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, name + ".jsonl")
    proc = None
    if not args.connect:
        proc = launch(port=args.port, fast=not args.windowed, log=log_path, stdout_path=os.path.join(out_dir, name + "_godot.log"))
    t0 = time.time()
    b = Bridge(args.port)
    p = Player(b)
    ok = False
    try:
        ok = p.run(args.seed)
        if ok and not (p.obs or {}).get("summary"):
            print("FIRST DAY done but no summary card in the observation")
            ok = False
    finally:
        wall = time.time() - t0
        write_summary(os.path.join(out_dir, name + ".md"), log_path, p, args.seed, wall, ok)
        if args.actions_out:
            json.dump(p.actions, open(args.actions_out, "w"), indent=1)
        if proc:
            try:
                b.call("quit")
            except Exception:
                pass
            try:
                proc.wait(30)
            except Exception:
                proc.kill()
        b.close()
    print("RESULT", "DONE" if ok else "NOT_DONE", "steps=%d" % len(p.actions), "log=%s" % log_path)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
