#!/usr/bin/env python3
"""Single-player check of the 7 Player Build Mode bridge actions (+ lan_status off) on one headless fast bridge.

    python3 tools/agent_client/player_build_check.py [--port 19251]
Prints PB_CHECK PASS / FAIL; log in logs/agent_runs/player_build_check.{jsonl,md}.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import SLICE, Bridge, launch  # noqa: E402

R = []


def check(name, ok, detail=""):
    R.append((name, bool(ok), detail))
    print("%s %s %s" % ("ok  " if ok else "FAIL", name, detail[:240]), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=19251)
    a = ap.parse_args()
    out = os.path.join(SLICE, "logs", "agent_runs")
    proc = launch(port=a.port, fast=True, log=os.path.join(out, "player_build_check.jsonl"),
                  stdout_path=os.path.join(out, "player_build_check_godot.log"))
    try:
        b = Bridge(a.port)
        r = b.call("hello")
        check("hello lists build_* + lan_status", all(x in r["result"]["high"] for x in ["build_mode", "build_list_pieces", "build_place", "build_remove", "build_undo", "build_save", "build_status", "lan_status"]))
        r = b.call("reset", seed=1, start="day1")
        check("reset", r.get("ok"))
        check("no obs.lan in single-player", "lan" not in r["obs"])
        p = r["obs"]["jules"]["pos"]
        r = b.call("build_list_pieces")
        check("build_list_pieces", r.get("ok") and len(r["result"]["structures"]) >= 6, str([s["id"] for s in r["result"].get("structures", [])]))
        r = b.call("build_mode", on=True)
        check("build_mode on", r.get("ok") and r["result"]["active"] is True)
        r = b.call("build_place", piece="wall", pos=[p[0] + 7, p[1], p[2]], rot=0)
        check("build_place wall", r.get("ok") and r["result"]["record"]["by"] == "agent:grok", json.dumps(r.get("result", r.get("error"))))
        wid = r["result"]["id"]
        r = b.call("build_place", piece="wall", pos=[p[0] + 7, p[1], p[2]], rot=0)
        check("overlap blocked", not r.get("ok") and r["error"]["code"] == "blocked", json.dumps(r.get("error")))
        r = b.call("build_place", piece="floor", cell=[2, 2], level=0, by="tester")
        check("build_place by cell + by tag", r.get("ok") and r["result"]["record"]["by"] == "agent:tester", json.dumps(r.get("result", r.get("error"))))
        r = b.call("build_status")
        check("build_status 2 pieces", r.get("ok") and r["result"]["pieces"] == 2 and r["result"]["active"], json.dumps(r.get("result")))
        r = b.call("build_remove", id=wid)
        check("build_remove", r.get("ok") and r["result"]["id"] == wid)
        r = b.call("build_undo")
        check("build_undo restores the wall", r.get("ok") and r["result"].get("undid") == "remove" and r["result"]["id"] == wid, json.dumps(r.get("result", r.get("error"))))
        r = b.call("build_save", slot="pb_check")
        ok = r.get("ok") and r["result"]["count"] == 2 and os.path.exists(r["result"]["abs_path"])
        check("build_save writes the file", ok, json.dumps(r.get("result", r.get("error"))))
        r = b.call("lan_status")
        check("lan_status off in single-player", r.get("ok") and r["result"]["role"] == "off" and r["result"]["connected"] is False)
        r = b.call("build_mode", on=False)
        check("build_mode off", r.get("ok") and r["result"]["active"] is False)
        b.call("quit")
    except Exception as e:  # noqa: BLE001
        check("harness", False, repr(e))
    finally:
        try:
            proc.wait(30)
        except Exception:
            proc.kill()
    bad = [x for x in R if not x[1]]
    v = "PASS" if not bad else "FAIL"
    with open(os.path.join(out, "player_build_check.md"), "w") as f:
        f.write("# Player Build bridge check - %s\n\n" % v + "".join("- %s %s %s\n" % ("ok" if o else "**FAIL**", n, d[:200]) for n, o, d in R))
    print("PB_CHECK %s (%d/%d)" % (v, len(R) - len(bad), len(R)))
    return 0 if v == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
