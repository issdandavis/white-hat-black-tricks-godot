#!/usr/bin/env python3
"""Phase 1 proof stills (rendered copy under xvfb): the needs strip calm, the needs strip with a low
need, and a remembered repeat-talk line. Writes renders/phase1/*.png.

    xvfb-run -a -s "-screen 0 1920x1080x24" python3 phase1_shots.py
"""
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import SLICE, Bridge, launch  # noqa: E402

OUT = os.path.join(SLICE, "renders", "phase1")


def main():
    os.makedirs(OUT, exist_ok=True)
    port = 18975
    proc = launch(port=port, fast=False, log=os.path.join(SLICE, "logs", "phase1", "shots.jsonl"),
                  stdout_path=os.path.join(SLICE, "logs", "phase1", "shots_godot.log"))
    b = Bridge(port)
    shots = []

    def snap(name, action, **kw):
        r = b.call(action, screenshot=True, **kw)
        p = r.get("obs", {}).get("screenshot_path")
        if p:
            src = p if os.path.isabs(p) else os.path.join(SLICE, p)
            dst = os.path.join(OUT, name)
            shutil.copy(src, dst)
            shots.append((dst, r["obs"]["needs"], (r["obs"].get("dialogue") or {}).get("line", "")))
        return r

    try:
        b.call("reset", seed=1, start="day2")
        b.call("go_to", target="npc:Dot*", gait="jog", timeout_s=90)
        b.call("talk", id="npc:Dot*")
        b.call("wait", minutes=1)
        snap("01_needs_calm_talk.png", "talk", id="npc:Dot*")
        b.call("wait", minutes=540, skip=True)
        b.call("go_to", target="need:noodles", gait="jog", timeout_s=120)
        snap("02_needs_low_at_noodles.png", "observe")
        snap("03_after_noodles.png", "interact", id="need:noodles")
        b.call("quit")
    finally:
        try:
            proc.wait(60)
        except Exception:
            proc.kill()
    for s in shots:
        print("SHOT", s[0], s[1], repr(s[2][:80]))


if __name__ == "__main__":
    main()
