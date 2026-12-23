#!/usr/bin/env python3
"""Phase 1 check through the agent bridge (standard library): the four needs + per-NPC memory.

Runs one scripted DAY TWO session in two fast headless copies at once (same seed, same actions) and checks:
  needs   decay over game time (wait 60 min: Energy -4, Hunger -7, Social -3, Fun -4, +-1 for rounding),
          refill through real stations (noodles: Hunger, arcade: Fun), cost money, show in obs.needs
  memory  talking to a person records it (obs.npc_memory talks/talked_today/first_met), feeds Social,
          and the second talk gets the remembered lead-in ("Twice in one day, Jules.")
  persist save -> wait 30 min (needs move) -> load: needs + memory come back exactly
  sleep   Energy back to 100; next day the same person says "Oh, hey, Jules." / "Jules! Good to see you."
  replay  both copies give identical per-step obs hashes (sim clock only, no wall time)

    python3 phase1_check.py [--seed 1] [--base-port 18960]
Writes logs/agent_runs/phase1_check.{jsonl,md}. Prints PHASE1_CHECK PASS|FAIL and PHASE1_REPLAY_IDENTICAL|DIFFERS.
"""
import argparse
import json
import os
import sys
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import SLICE, Bridge, launch  # noqa: E402

PEOPLE_PREF = ["npc:Dot*", "npc:Theo* (3A)", "town:Rafa* (Cafe Row regular)", "npc:Mara"]


def session(port, seed, logdir, out):
    tag = "phase1_check" if port % 2 == 0 else "phase1_check_b"
    proc = launch(port=port, fast=True, log=os.path.join(logdir, tag + ".jsonl"), stdout_path=os.path.join(logdir, tag + "_godot.log"))
    b = Bridge(port)
    checks, hashes, notes = [], [], []

    def call(action, **kw):
        r = b.call(action, **kw)
        hashes.append(r.get("obs_hash"))
        return r

    def check(ok, what):
        checks.append((bool(ok), what))

    try:
        r = call("reset", seed=seed, start="day2")
        check(r.get("ok"), "reset day2")
        o = call("observe")["obs"]
        n0 = o["needs"]
        check(isinstance(n0, dict) and all(k in n0 for k in ("energy", "hunger", "social", "fun", "low", "mood", "dive_focus")), "obs.needs has the four needs + low/mood/dive_focus: %s" % n0)
        check("ione" in o["npc_memory"] and "tour_done" in o["npc_memory"]["ione"]["tags"], "Day 1 memory carried into DAY TWO (Ione: tour_done)")
        # --- decay over 60 game minutes
        r = call("wait", minutes=60)
        n1 = r["obs"]["needs"]
        exp = {"energy": 4, "hunger": 7, "social": 3, "fun": 4}
        drops = {k: n0[k] - n1[k] for k in exp}
        check(all(abs(drops[k] - exp[k]) <= 1 for k in exp), "60 game minutes decay %s (want %s +-1)" % (drops, exp))
        notes.append("decay 60 min: %s -> %s" % ({k: n0[k] for k in exp}, {k: n1[k] for k in exp}))
        # --- refill: noodles (Hunger) and the arcade (Fun)
        m0 = r["obs"]["money"]
        call("go_to", target="need:noodles", gait="jog", timeout_s=120)
        r = call("interact", id="need:noodles")
        n2 = r["obs"]["needs"]
        check(r.get("ok") and n2["hunger"] - n1["hunger"] >= min(39, 100 - n1["hunger"]) - 1 and r["obs"]["money"] == m0 - 5, "noodles: Hunger %d -> %d, $%d -> $%d" % (n1["hunger"], n2["hunger"], m0, r["obs"]["money"]))
        notes.append("noodles: hunger %d -> %d ($%d -> $%d), clock %s" % (n1["hunger"], n2["hunger"], m0, r["obs"]["money"], r["obs"]["clock"]))
        call("go_to", target="need:arcade", gait="walk", timeout_s=60)
        r = call("interact", id="need:arcade")
        n3 = r["obs"]["needs"]
        check(r.get("ok") and n3["fun"] - n2["fun"] >= 15, "arcade: Fun %d -> %d" % (n2["fun"], n3["fun"]))
        notes.append("arcade: fun %d -> %d" % (n2["fun"], n3["fun"]))
        # --- memory: talk twice to one person
        who, d1, d2 = None, None, None
        o = call("observe")["obs"]
        ids = [x["id"] for x in o["nearby"] if x["kind"] == "person" and "talk" in x.get("verbs", [])]
        cands = [p for p in PEOPLE_PREF] + [i for i in ids if i not in PEOPLE_PREF]
        for pid in cands:
            g = call("go_to", target=pid, gait="jog", timeout_s=90)
            if not g.get("ok"):
                continue
            s_before = g["obs"]["needs"]["social"]
            t1 = call("talk", id=pid)
            if not t1.get("ok") or not t1["obs"].get("dialogue"):
                continue
            t2 = call("talk", id=pid)
            if not t2.get("ok") or not t2["obs"].get("dialogue"):
                continue
            who, d1, d2 = pid, t1["obs"]["dialogue"]["line"], t2["obs"]["dialogue"]["line"]
            mem = t2["obs"]["npc_memory"]
            key = [k for k, v in mem.items() if pid.split(":", 1)[1].split(" (")[0].replace("*", "") == v["name"].replace("*", "")]
            e = mem[key[0]] if key else {}
            check(e.get("talks", 0) >= 2 and e.get("talked_today") and "first_met" in e.get("tags", []), "memory for %s: %s" % (pid, e))
            check(t1["obs"]["needs"]["social"] > s_before, "talking fed Social (%d -> %d)" % (s_before, t1["obs"]["needs"]["social"]))
            check(d2.startswith("Twice in one day") or d2.startswith("Back again"), "repeat talk acknowledged: %r" % d2[:80])
            notes.append("talk %s: first %r / second %r" % (pid, d1[:70], d2[:70]))
            break
        check(who is not None, "found someone to talk to (%s)" % who)
        # --- persistence: save, let the needs move, load
        s = call("save")
        saved = s["obs"]
        check(s.get("ok"), "bridge save")
        w = call("wait", minutes=30)
        moved = w["obs"]["needs"]
        lo = call("load")
        back = lo["obs"]
        check(lo.get("ok") and moved["hunger"] != saved["needs"]["hunger"], "needs moved after the save (%d -> %d)" % (saved["needs"]["hunger"], moved["hunger"]))
        same_needs = all(back["needs"][k] == saved["needs"][k] for k in ("energy", "hunger", "social", "fun"))
        check(same_needs and back["npc_memory"] == saved["npc_memory"] and back["clock"] == saved["clock"], "load restores needs %s + memory + clock %s" % ({k: back["needs"][k] for k in ("energy", "hunger", "social", "fun")}, back["clock"]))
        # --- evening, sleep, next morning: Energy 100 and remembered from yesterday
        call("wait", minutes=600, skip=True)
        call("go_to", target="beat:bed", gait="jog", timeout_s=240)
        sl = call("sleep")
        check(sl.get("ok"), "sleep (%s)" % sl.get("error"))
        if sl["obs"].get("summary"):
            sl = call("choose", index=0)
        n4 = sl["obs"]["needs"]
        check(n4["energy"] == 100, "slept: Energy %d" % n4["energy"])
        if who:
            g = call("go_to", target=who, gait="jog", timeout_s=120)
            t3 = call("talk", id=who)
            line3 = (t3["obs"].get("dialogue") or {}).get("line", "")
            if t3.get("ok") and line3:
                check(line3.startswith("Oh, hey, Jules") or line3.startswith("Jules! Good to see you") or line3.startswith("Jules!"), "next-day talk remembered: %r" % line3[:80])
                notes.append("next day %s: %r" % (who, line3[:80]))
            else:
                notes.append("next day: %s not reachable this morning (%s)" % (who, t3.get("error") or g.get("error")))
        final = call("observe")["obs"]
        notes.append("final needs %s, memory ids %s" % ({k: final["needs"][k] for k in ("energy", "hunger", "social", "fun")}, sorted(final["npc_memory"].keys())))
        call("quit")
    finally:
        try:
            proc.wait(30)
        except Exception:
            proc.kill()
    out[port] = {"checks": checks, "hashes": hashes, "notes": notes}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--base-port", type=int, default=18960)
    args = ap.parse_args()
    logdir = os.path.join(SLICE, "logs", "agent_runs")
    os.makedirs(logdir, exist_ok=True)
    out = {}
    ports = [args.base_port, args.base_port + 1]
    ths = [threading.Thread(target=session, args=(p, args.seed, logdir, out)) for p in ports]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    a = out.get(ports[0], {"checks": [(False, "copy A did not finish")], "hashes": [], "notes": []})
    bb = out.get(ports[1], {"hashes": None})
    same = a["hashes"] == bb["hashes"] and bool(a["hashes"])
    ok = all(c[0] for c in a["checks"])
    lines = ["# Phase 1 check (needs + per-NPC memory)", "", "seed %d, DAY TWO start, two fast headless copies" % args.seed, ""]
    for good, what in a["checks"]:
        lines.append("- %s %s" % ("PASS" if good else "FAIL", what))
    lines += ["", "## Notes", ""] + ["- " + n for n in a["notes"]]
    lines += ["", "Replay: %s (%d steps)" % ("PHASE1_REPLAY_IDENTICAL" if same else "PHASE1_REPLAY_DIFFERS", len(a["hashes"])), "", "Result: **%s**" % ("PASS" if ok else "FAIL")]
    open(os.path.join(logdir, "phase1_check.md"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print("PHASE1_CHECK", "PASS" if ok else "FAIL")
    print("PHASE1_REPLAY_IDENTICAL" if same else "PHASE1_REPLAY_DIFFERS")
    return 0 if ok and same else 1


if __name__ == "__main__":
    sys.exit(main())
