#!/usr/bin/env python3
"""Stdlib client + smoke demo for the arcade bridge (standalone lab bridge OR godot_slice's AgentBridge).

    # standalone lab bridge (no town, fastest):
    python3 tools/arcade_client.py --launch lab --port 8775            # headless
    python3 tools/arcade_client.py --launch lab --port 8775 --rendered --shots 3   # xvfb + cabinet screenshots
    # the in-game cabinet through godot_slice's AgentBridge (reset day1 first, then the same arcade_* actions):
    python3 tools/arcade_client.py --launch game --port 18800
    python3 tools/arcade_client.py --connect --port 8775               # a bridge you started yourself

Plays one seeded episode with a simple timing policy that reads only obs.arcade.sim, twice, and checks the
final state_hash matches. Prints ARCADE_CLIENT {json}.
"""
import argparse
import json
import os
import socket
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.abspath(os.path.join(HERE, ".."))
SLICE = os.path.abspath(os.path.join(LAB, "..", "godot_slice"))
GODOT = os.environ.get("GODOT_BIN", "/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64")


def launch(which, port, rendered=False, log=None):
    if which == "lab":
        args = [GODOT, "--path", LAB]
        args = (["xvfb-run", "-a", "-s", "-screen 0 1280x720x24"] + args) if rendered else args + ["--headless"]
        args += ["--", "--arcade-bridge", "--port", str(port)]
    else:
        args = [GODOT, "--path", SLICE, "--headless", "--fixed-fps", "60", "--", "--agent-bridge", "--port", str(port), "--agent-fast"]
    out = open(log or os.devnull, "w")
    return subprocess.Popen(args, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)


class Bridge:
    def __init__(self, port, timeout=180):
        end = time.time() + timeout
        while True:
            try:
                self.s = socket.create_connection(("127.0.0.1", port), timeout=5)
                break
            except OSError:
                if time.time() > end:
                    raise
                time.sleep(0.5)
        self.s.settimeout(None)
        self.f = self.s.makefile("rwb")

    def call(self, action, **kw):
        kw["action"] = action
        self.f.write((json.dumps(kw) + "\n").encode())
        self.f.flush()
        return json.loads(self.f.readline())


def policy(sim, state):
    """Press PARRY ~50 ms before a pulse lands, DODGE ~100 ms before a ring; counter a staggered core."""
    inp = {"parry": False, "dodge": False, "attack": False}
    if sim["phase"] == "tell" and 0 <= sim["time_to_strike"] <= (0.10 if sim["kind"] == "ring" else 0.05) and state.get("done_idx") != sim["index"]:
        inp["dodge" if sim["kind"] == "ring" else "parry"] = True
        state["done_idx"] = sim["index"]
    if sim["stun_left"] > 0 and not sim["heavy_ready"]:
        inp["attack"] = True       # hold until heavy_ready, then release
    return inp


def episode(b, seed, frames=3, shots=0):
    r = b.call("arcade_start", cabinet="parry_pulse", seed=seed, tuning={})
    assert r["ok"], r
    st, n, shot_paths = {}, 0, []
    while True:
        sim = b.last_obs["arcade"]["sim"] if hasattr(b, "last_obs") else r["obs"]["arcade"]["sim"]
        inp = policy(sim, st)
        want = shots > 0 and n % 120 == 60 and len(shot_paths) < shots
        r = b.call("arcade_step", inputs=inp, frames=1 if any(inp.values()) or sim["phase"] == "tell" else frames, screenshot=want)
        b.last_obs = r["obs"]
        if want and r["obs"].get("screenshot_path"):
            shot_paths.append(r["obs"]["screenshot_path"])
        n += 1
        if r["result"]["done"]:
            break
    stop = b.call("arcade_stop")
    del b.last_obs
    return stop["result"], n, shot_paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--launch", choices=["lab", "game"])
    ap.add_argument("--connect", action="store_true")
    ap.add_argument("--port", type=int, default=8775)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--rendered", action="store_true")
    ap.add_argument("--shots", type=int, default=0)
    a = ap.parse_args()
    proc = launch(a.launch, a.port, a.rendered, "/tmp/arcade_client_%d.log" % a.port) if a.launch else None
    try:
        b = Bridge(a.port)
        if a.launch == "game":
            assert b.call("reset", seed=1, start="day1")["ok"]
        lst = b.call("arcade_list")
        r1, n1, shots = episode(b, a.seed, shots=a.shots)
        r2, n2, _ = episode(b, a.seed)
        out = {"cabinets": [c["id"] for c in lst["result"]["cabinets"]], "result": {k: r1[k] for k in ("score", "tier", "seconds", "won", "hearts")},
               "requests": n1, "same_hash": r1["state_hash"] == r2["state_hash"], "state_hash": r1["state_hash"], "shots": shots,
               "obs_arcade_keys": sorted(b.call("observe")["obs"]["arcade"].keys())}
        print("ARCADE_CLIENT " + json.dumps(out))
        b.call("quit")
    finally:
        if proc:
            try:
                proc.wait(30)
            except Exception:
                proc.kill()


if __name__ == "__main__":
    main()
