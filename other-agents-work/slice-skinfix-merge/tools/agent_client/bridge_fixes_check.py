#!/usr/bin/env python3
"""Regression check for two AgentBridge fixes (Dec 9 r2, from llm_playtest's report).

  A. PC terminal exit: interact 'pc' -> busy message names the exits -> close_terminal and low ui_cancel both close it,
     normal actions resume; `terminal` runs a CampusOS command (help) and refuses unsafe ones.
  B. Ione's tour (Day 1 step 4/8): go_to 'ione' no longer returns instantly at ~3.5 m while she walks away. Each call chases
     her to the next stop and ends when she has spoken; three calls finish the tour (the bell rings, step moves on).

    python3 bridge_fixes_check.py [--port 18791] [--seed 1]
Exit 0 = every check passed. Writes logs/agent_runs/bridge_fixes_check.jsonl and .md.
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import SLICE, Bridge, launch  # noqa: E402

fails = []
lines = []
steps = []


def check(ok, what):
    lines.append(("PASS " if ok else "FAIL ") + what)
    print(lines[-1], flush=True)
    if not ok:
        fails.append(what)


def call(b, action, **kw):
    r = b.call(action, **kw)
    steps.append({"action": action, "args": kw, "ok": r.get("ok"), "result": r.get("result"), "error": r.get("error")})
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=18791)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    out_dir = os.path.join(SLICE, "logs", "agent_runs")
    os.makedirs(out_dir, exist_ok=True)
    proc = launch(port=a.port, fast=True, log=os.path.join(out_dir, "bridge_fixes_godot.jsonl"),
                  stdout_path=os.path.join(out_dir, "bridge_fixes_godot.log"))
    try:
        b = Bridge(port=a.port)
        call(b, "reset", seed=a.seed, start="day1")
        # ---------------- A. terminal
        call(b, "go_to", target="beat:unpack_box:A", timeout_s=30)   # approach the PC from the south: the desk props steal [E] focus from the side
        r = call(b, "interact", id="pc")
        check(r.get("ok"), "interact pc ok: %s" % (r.get("result") or r.get("error")))
        r = call(b, "go_to", target="beat:radio")
        msg = (r.get("error") or {}).get("message", "")
        check((r.get("error") or {}).get("code") == "busy" and "close_terminal" in msg and "ui_cancel" in msg,
              "busy message names the exits: %r" % msg)
        r = call(b, "terminal", command="help")
        out = (r.get("result") or {}).get("output", "")
        check(r.get("ok") and "CampusOS" in out and "exit" in out, "terminal 'help' prints the command list (%d chars)" % len(out))
        r = call(b, "terminal", command="submit")
        check((r.get("error") or {}).get("code") == "not_allowed", "terminal 'submit' refused (story-changing)")
        r = call(b, "close_terminal")
        check(r.get("ok") and r["result"]["closed"] is True, "close_terminal closes it: %s" % r.get("result"))
        r = call(b, "go_to", target="beat:radio", timeout_s=20)
        check(r.get("ok"), "normal go_to works after close_terminal")
        r = call(b, "close_terminal")
        check(r.get("ok") and r["result"]["closed"] is False, "close_terminal when closed is a harmless no-op")
        r = call(b, "go_to", target="beat:unpack_box:A", timeout_s=20)
        r = call(b, "interact", id="pc")
        check(r.get("ok"), "re-open the PC: %s" % (r.get("result") or r.get("error")))
        r = call(b, "low", buttons={"ui_cancel": True}, frames=3)
        check(r.get("ok") and r["result"]["terminal_open"] is False, "low ui_cancel closes the terminal: %s" % r.get("result"))
        r = call(b, "go_to", target="beat:radio", timeout_s=20)
        check(r.get("ok"), "normal go_to works after low ui_cancel")
        r = call(b, "terminal", command="help")
        check((r.get("error") or {}).get("code") == "not_open", "terminal with the PC closed says not_open")

        # inspect view (same soft-lock class): the busy message says how to put the object down
        call(b, "go_to", target="pc", timeout_s=20)
        r = call(b, "interact", id="beat:inspect:book")
        if r.get("ok"):
            r = call(b, "go_to", target="beat:radio", timeout_s=20)
            check("low" in (r.get("error") or {}).get("message", "") and "interact" in (r.get("error") or {}).get("message", ""),
                  "inspect busy message says how to put it down: %r" % (r.get("error") or {}).get("message"))
            call(b, "low", buttons={"interact": True}, frames=3)
            call(b, "wait", seconds=1)
            r = call(b, "go_to", target="beat:radio", timeout_s=20)
            check(r.get("ok"), "low interact put the notebook down; go_to works again")
        else:
            check(False, "could not open the notebook inspect view: %s" % r.get("error"))

        # ---------------- B. tour
        o = b.last["obs"]
        for _ in range(120):
            o = b.last["obs"]
            if o["objective"]["step"] == "tour":
                break
            if o["menu"]:
                ch = o["menu"]["choices"]
                pick = next((c["index"] for c in ch if c["text"].startswith("Take out")), ch[-1]["index"])
                call(b, "choose", index=pick)
                continue
            if o["busy"]:
                call(b, "wait", minutes=1)
                continue
            tid = o["objective"].get("target_id") or ""
            if not tid:
                call(b, "wait", minutes=1)
                continue
            if (o.get("focus") or {}).get("id") == tid.split("#")[0]:
                call(b, "interact", id=tid)
            else:
                r = call(b, "go_to", target=tid, timeout_s=400)
                if r.get("ok") and r["result"].get("arrived"):
                    call(b, "interact", id=tid)
        o = b.last["obs"]
        check(o["objective"]["step"] == "tour", "reached tour step (%s %s)" % (o["objective"]["step"], o["clock"]))
        stops = []
        for i in range(4):
            if b.last["obs"]["objective"]["step"] != "tour":
                break
            r = call(b, "go_to", target="ione", gait="jog", timeout_s=120)
            res = r.get("result") or {}
            say = (b.last["obs"].get("dialogue") or {}).get("speaker")
            stops.append(res)
            print("  go_to ione #%d -> %s sim_s=%s" % (i + 1, json.dumps(res), b.last.get("sim_s")), flush=True)
            check(r.get("ok") and res.get("arrived") and res.get("guide_spoke"),
                  "go_to ione #%d: arrived and Ione spoke at stop %s (distance %s m, walked %s m)" % (i + 1, res.get("tour_stop"), res.get("distance"), res.get("path_m")))
            if b.last["obs"]["objective"]["step"] == "tour":
                call(b, "wait", seconds=1)
        o = b.last["obs"]
        check(o["objective"]["step"] != "tour", "tour finished in <= 3-4 go_to calls: now step %s at %s (stalls would stay on 'tour')" % (o["objective"]["step"], o["clock"]))
        call(b, "quit")
    finally:
        try:
            proc.wait(timeout=20)
        except Exception:
            proc.kill()
    with open(os.path.join(out_dir, "bridge_fixes_check.jsonl"), "w") as f:
        for s in steps:
            f.write(json.dumps(s) + "\n")
    with open(os.path.join(out_dir, "bridge_fixes_check.md"), "w") as f:
        f.write("# bridge_fixes_check\n\n" + "\n".join("- " + l for l in lines) + "\n\n%s\n" % ("ALL PASS" if not fails else "FAILED: %d" % len(fails)))
    print("ALL PASS" if not fails else "FAILED: %s" % fails)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
