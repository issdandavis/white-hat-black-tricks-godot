#!/usr/bin/env python3
"""Play DAY TWO through the agent bridge with high-level actions only (standard library).

reset {start: "day2"} puts Jules at 07:00 the morning after a standard FIRST DAY (1 credit).
Then: MATH 98 (the agent works out each slope from the question text), Wren*'s dropped student
ID (--id-choice return | keep | sell), the evening Dive in Lampwell Threshold fought with real
attack / parry / dodge (parry reads each enemy's tell from the observation), home before the
23:45, sleep, and stop on the night summary card. Every target id comes from the observation.

    python3 play_day2.py --port 18771 --seed 1 --name day2_seed1 --actions-out logs/agent_runs/day2_seed1_actions.json
Writes logs/agent_runs/<name>.jsonl (step log) and <name>.md (summary + trace).
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import SLICE, Bridge, launch  # noqa: E402


def slope_answer(title, choices):
    m = re.search(r"\((-?\d+), (-?\d+)\) and \((-?\d+), (-?\d+)\)", title)
    if not m:
        return None
    x1, y1, x2, y2 = map(int, m.groups())
    s = Fraction(y2 - y1, x2 - x1)
    for c in choices:
        try:
            if Fraction(c["text"].strip()) == s:
                return c["index"]
        except (ValueError, ZeroDivisionError):
            continue
    return None


class Player:
    def __init__(self, bridge, id_choice="return", max_steps=600):
        self.b = bridge
        self.id_choice = id_choice
        self.max_steps = max_steps
        self.actions = []
        self.trace = []
        self.errors = 0
        self.obs = None
        self.combat = {"attack": 0, "parry": 0, "parried": 0, "perfect": 0, "dodge": 0, "evaded": 0}
        self.summary = None

    def act(self, action, **kw):
        r = self.b.call(action, **kw)
        self.actions.append(dict(kw, action=action))
        self.obs = r.get("obs", self.obs)
        ok = r.get("ok")
        if not ok:
            self.errors += 1
        o = self.obs or {}
        self.trace.append((len(self.actions), action, kw, ok, (r.get("error") or {}).get("code"),
                           o.get("clock"), (o.get("objective") or {}).get("step"), (o.get("dive") or {}).get("hearts")))
        return r

    def pick(self, menu):
        choices = menu["choices"]
        title = menu.get("title", "")
        if title.startswith("Q"):
            a = slope_answer(title, choices)
            return a if a is not None else 0
        if "student ID" in title:
            return {"return": 0, "keep": 1, "sell": 2}[self.id_choice]
        if title.startswith("RIG"):
            for c in choices:
                if c["text"].startswith("Aethermoor · Floor 1") and "locked" not in c["text"]:
                    return c["index"]
            return choices[-1]["index"]
        for c in choices:
            if c["text"].startswith("Sleep"):
                return c["index"]
        return choices[-1]["index"]

    def fight(self, dv):
        if dv["cleared"]:
            self.act("interact", id="logout")
            return
        en = dv["enemies"]
        if dv["act"] in ("enter", "flicker", "exit"):
            self.act("wait", seconds=0.5)
            return
        if not en:
            self.act("go_to", target="lampwell:next")
            return
        near = en[0]
        telling = [e for e in en if e["state"] == "tell" and e["dist"] < 4.6]
        swingers = [e for e in telling if e["kind"] not in ("plinth_guard", "seneschal")]
        # two tells at once can't both be parried: dodge through them; and dodge the first plain tell of the
        # Dive once so the i-frames are exercised (both read the tell timing from the observation)
        if telling and dv["dodge_cd"] <= 0 and (len(telling) >= 2 or (swingers and self.combat["dodge"] == 0)):
            r = self.act("dodge", at_tell_left=0.1, within_s=1.0)
            self.combat["dodge"] += 1
            if r.get("ok") and r["result"].get("evaded"):
                self.combat["evaded"] += 1
            return
        if telling:
            r = self.act("parry", at_tell_left=0.1, within_s=1.0)
            self.combat["parry"] += 1
            if r.get("ok") and r["result"].get("parried"):
                self.combat["parried"] += 1
                self.combat["perfect"] += int(r["result"].get("perfect", False))
            return
        if near["kind"] in ("plinth_guard", "seneschal") and near["state"] != "stagger" and near["dist"] < 5.0:
            # shields and the bell: read the tell, parry late, then punish the stagger
            r = self.act("parry", at_tell_left=0.1, within_s=3.0)
            self.combat["parry"] += 1
            if r.get("ok") and r["result"].get("parried"):
                self.combat["parried"] += 1
                self.combat["perfect"] += int(r["result"].get("perfect", False))
                self.act("attack", target=near["id"], hits=3)
                self.combat["attack"] += 1
            return
        if dv["hearts"] == 1 and dv["dodge_cd"] <= 0 and near["dist"] < 2.0 and near["state"] in ("chase", "recover"):
            self.act("dodge")
            self.combat["dodge"] += 1
            return
        self.act("attack", target=near["id"], hits=3)
        self.combat["attack"] += 1

    def run(self, seed):
        r = self.act("reset", seed=seed, start="day2")
        if not r.get("ok"):
            raise SystemExit("reset failed: %s" % r.get("error"))
        evening = False
        while len(self.actions) < self.max_steps:
            o = self.obs
            recent = [t[4] for t in self.trace[-5:]]
            if len(recent) == 5 and recent[0] and len(set(recent)) == 1:
                return False
            if o.get("summary"):
                self.summary = o["summary"]
            if o["done"]:
                return bool(o.get("summary"))
            if o.get("dive"):
                self.fight(o["dive"])
                continue
            if o["menu"]:
                self.act("choose", index=self.pick(o["menu"]))
                continue
            if o["busy"]:
                self.act("wait", minutes=1)
                continue
            obj = o["objective"]
            step = obj["step"]
            tid = obj.get("target_id") or ""
            if step == "id" and tid == "place:commons_steps":
                # the path clears after class: walk over and look around
                r = self.act("go_to", target=tid, gait="jog", timeout_s=300)
                if not o["clock_on"] or o["minute"] < 650:
                    self.act("wait", minutes=10)
                continue
            if step == "home" and not tid.endswith(":exit"):
                bed = [n for n in o["nearby"] if n["id"] == "beat:bed"]
                if not (bed and bed[0]["distance"] < 3.0):
                    r = self.act("go_to", target="beat:bed", gait="sprint", timeout_s=500)
                    err = r.get("error") or {}
                    if err.get("code") == "in_room":
                        m = re.search(r"'([^']+:exit)'", err.get("message", ""))
                        if m:
                            self.act("interact", id=m.group(1))
                    continue
                if not evening and o["minute"] < 21 * 60:
                    self.act("wait", minutes=min(60, 21 * 60 - o["minute"]), skip=True)
                    if self.obs["minute"] >= 21 * 60 - 0.5:
                        evening = True
                    continue
                self.act("sleep")
                continue
            if not tid:
                self.act("wait", minutes=5)
                continue
            if ":locked:" in tid:
                self.act("wait", minutes=15, skip=True)
                continue
            focus = (o.get("focus") or {}).get("id")
            if focus == tid.split("#")[0]:
                self.act("interact", id=tid)
                continue
            r = self.act("go_to", target=tid, gait="jog", timeout_s=400)
            if r.get("ok") and r["result"].get("arrived"):
                f2 = (self.obs.get("focus") or {}).get("id")
                if f2 != tid.split("#")[0]:
                    self.act("interact", id=tid)
        return False


def write_summary(path_md, log_path, p, seed, wall, ok):
    o = p.obs or {}
    steps_seen = []
    for t in p.trace:
        if t[6] and (not steps_seen or steps_seen[-1] != t[6]):
            steps_seen.append(t[6])
    counts = {}
    for a in p.actions:
        counts[a["action"]] = counts.get(a["action"], 0) + 1
    s = p.summary or {}
    m = o.get("meters") or {}
    lines = [
        "# Agent run: DAY TWO (play_day2.py)",
        "",
        "- When: %s PT" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "- Seed: %d · ID choice: %s · result: **%s**" % (seed, p.id_choice, "DAY TWO complete, summary card shown" if ok else "not finished"),
        "- Steps (bridge actions): %d · errors returned: %d" % (len(p.actions), p.errors),
        "- Game time: day %s %s · sim time %.1f s · wall time %.1f s" % (o.get("day"), o.get("clock"), o.get("sim_s", 0.0), wall),
        "- Meters: kind_cold %s, rule_rebel %s · credits %s · money $%s · energy %s · id_choice `%s` · party %s" % (
            m.get("kind_cold"), m.get("rule_rebel"), o.get("credits"), o.get("money"), m.get("energy"), m.get("id_choice"), m.get("party_eligible")),
        "- Combat: %s" % json.dumps(p.combat),
        "- Mission steps passed: %s" % " → ".join(steps_seen),
        "- Actions used: %s" % ", ".join("%s ×%d" % kv for kv in sorted(counts.items())),
        "- Step log (JSONL): `%s`" % os.path.relpath(log_path, SLICE),
        "",
        "## Summary card (obs.summary)",
        "",
        "```json",
        json.dumps(s, indent=1)[:4000],
        "```",
        "",
        "## Trace",
        "",
        "| # | action | args | ok | error | clock | step | hearts |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for t in p.trace:
        lines.append("| %d | %s | %s | %s | %s | %s | %s | %s |" % (t[0], t[1], json.dumps(t[2])[:60].replace("|", "/"), t[3], t[4] or "", t[5], t[6], "" if t[7] is None else t[7]))
    open(path_md, "w").write("\n".join(lines) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--connect", action="store_true")
    ap.add_argument("--windowed", action="store_true")
    ap.add_argument("--name", default=None)
    ap.add_argument("--actions-out", default=None)
    ap.add_argument("--id-choice", default="return", choices=["return", "keep", "sell"])
    args = ap.parse_args()
    name = args.name or "day2_" + datetime.datetime.now().strftime("%Y%m%d_%H%M%S") + "_seed%d" % args.seed
    out_dir = os.path.join(SLICE, "logs", "agent_runs")
    os.makedirs(out_dir, exist_ok=True)
    log_path = os.path.join(out_dir, name + ".jsonl")
    proc = None
    if not args.connect:
        proc = launch(port=args.port, fast=not args.windowed, log=log_path, stdout_path=os.path.join(out_dir, name + "_godot.log"))
    t0 = time.time()
    b = Bridge(args.port)
    p = Player(b, args.id_choice)
    ok = False
    try:
        ok = p.run(args.seed)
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
    print("RESULT", "DONE" if ok else "NOT_DONE", "steps=%d errors=%d" % (len(p.actions), p.errors), "log=%s" % log_path)
    return 0 if ok and p.errors == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
