#!/usr/bin/env python3
"""Agent bridge: grab the three rendered views at a few spots and profile game logic (standard library).

    python3 views_and_profile.py --port 8766 [--headless] --out OUT.json
Without --headless it launches a rendered copy (use xvfb-run on a box without a display).
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import GODOT, SLICE, Bridge  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--out", required=True)
    ap.add_argument("--frames", type=int, default=240)
    a = ap.parse_args()
    args = [GODOT, "--path", SLICE]
    if a.headless:
        args += ["--headless", "--fixed-fps", "60"]
    else:
        args += ["--rendering-driver", "vulkan", "--fixed-fps", "60"]
    args += ["--", "--agent-bridge", "--port", str(a.port), "--quality=medium"]
    if a.headless:
        args.append("--agent-fast")
    log = open(a.out + ".godot.log", "w")
    proc = subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    res = {"headless": a.headless, "spots": []}
    try:
        b = Bridge(a.port, connect_timeout=300)
        b.call("reset", seed=1, start="day1")
        plan = [("room", None), ("cafe_row", "beat:stop"), ("hill", None)]
        for name, target in plan:
            if target:
                b.call("go_to", target=target, timeout_s=300)
            if name == "hill":
                # FIRST DAY's own way up: phone, then the 07:40 from the stop
                o = b.call("observe")["obs"]
                b.call("go_to", target="beat:day1:phone", timeout_s=300)
                b.call("interact", id="beat:day1:phone")
                b.call("go_to", target="beat:day1:bus", timeout_s=300)
                b.call("interact", id="beat:day1:bus")
            r = b.call("observe", views=["first", "second", "third"])
            prof = b.call("profile", frames=a.frames)
            res["spots"].append({"spot": name, "area": r["obs"]["area"], "views": r["obs"].get("views"),
                                 "perceived": len(r["obs"].get("perceived", [])), "profile": prof.get("result", prof.get("error"))})
        b.call("quit")
    finally:
        try:
            proc.wait(60)
        except Exception:
            proc.kill()
        json.dump(res, open(a.out, "w"), indent=1)
    print("VIEWS_PROFILE_DONE", a.out)


if __name__ == "__main__":
    main()
