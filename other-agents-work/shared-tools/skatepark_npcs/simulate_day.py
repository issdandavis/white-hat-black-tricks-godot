#!/usr/bin/env python3
"""CLI: deterministic morning -> dusk skatepark NPC session.

  python simulate_day.py [--seed 7] [--out timeline.json] [--quiet] [--script events.json]
  python simulate_day.py --export-config [path]
"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from skatepark_npcs.engine import export_config  # noqa: E402
from skatepark_npcs.simulate import run_session  # noqa: E402


def _fmt_t(t: float) -> str:
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def print_timeline(session) -> None:
    print(f"A Day at the Skatepark - NPC timeline (seed={session['seed']})")
    for rec in session["timeline"]:
        if rec["kind"] == "session_start":
            c = rec["crowd"]
            print(f"[{_fmt_t(rec['t'])}] START {rec['phase']}: {c['present']} present, energy {c['energy']}")
            for nid, h in rec["hangouts"].items():
                if h["present"]:
                    print(f"      {nid:<8} {h['activity']:<16} @ {h['zone']}  ({h['idle_clip_id']})")
            continue
        c = rec["crowd"]
        if rec["kind"] == "time_of_day":
            print(f"[{_fmt_t(rec['t'])}] TIME -> {rec['phase']}: {c['present']} present, density {c['density']}, energy {c['energy']}")
            for nid, h in rec["hangouts"].items():
                where = f"{h['activity']} @ {h['zone']}" if h["present"] else "left the park"
                print(f"      {nid:<8} {where}")
            continue
        ev = rec["event"]
        desc = ev["type"] + (f" {ev.get('trick')}" if ev.get("trick") else "") + \
            (f" combo={rec.get('combo')}" if "combo" in rec else "") + \
            (f" severity={ev['severity']} board_flew={ev['board_flew']}" if ev["type"] == "bail" else "")
        extra = ""
        if ev["type"] == "bail":
            extra = f" helper={rec['helper']} retriever={rec['retriever']}"
        print(f"[{_fmt_t(rec['t'])}] {rec['phase']:<11} {desc} @ {ev['zone']}{extra}  (energy {c['energy']})")
        for r in rec["reactions"]:
            bark = f' "{r["bark_text"]}"' if r["bark_text"] else ""
            print(f"      {r['npc_id']:<8} {r['reaction_type']:<15} i={r['intensity']:.2f} "
                  f"{r['animation_clip_id']:<28} {r['emotion_tag']}{bark}")
        if rec.get("throttled"):
            print(f"      (throttled: {', '.join(rec['throttled'])})")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", help="write the JSON timeline here")
    ap.add_argument("--quiet", action="store_true", help="no text timeline")
    ap.add_argument("--script", help="JSON list of steps (same format as DEMO_SCRIPT)")
    ap.add_argument("--start-phase", default="morning")
    ap.add_argument("--export-config", nargs="?", const="", metavar="PATH",
                    help="write the roster/reactions config JSON (default: data/skatepark_roster_and_reactions.json)")
    a = ap.parse_args(argv)
    if a.export_config is not None:
        path = a.export_config or os.path.join(os.path.dirname(os.path.abspath(__file__)), "data",
                                               "skatepark_roster_and_reactions.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(export_config(), f, indent=2, sort_keys=True)
            f.write("\n")
        print(f"wrote {path}")
        return 0
    script = None
    if a.script:
        with open(a.script, encoding="utf-8") as f:
            script = json.load(f)
    session = run_session(a.seed, script, a.start_phase)
    if not a.quiet:
        print_timeline(session)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(session, f, indent=2, sort_keys=True)
            f.write("\n")
        print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
