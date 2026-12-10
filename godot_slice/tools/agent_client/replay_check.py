#!/usr/bin/env python3
"""Replay determinism + speed check for the agent bridge (standard library).

Runs the same seed + action list in N fresh fast-mode copies AT THE SAME TIME (different ports) and
compares per-step observation hashes (obs_hash, sha256 of canonical obs JSON without image paths).

    python3 replay_check.py --actions acts.json --seed 1 --copies 2
Prints REPLAY_IDENTICAL or REPLAY_DIFFERS, plus game seconds per wall second for each copy.
"""
import argparse
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge_client import SLICE, Bridge, launch  # noqa: E402


def run_copy(port, seed, actions, out, logdir):
    proc = launch(port=port, fast=True, log=os.path.join(logdir, "replay_p%d.jsonl" % port),
                  stdout_path=os.path.join(logdir, "replay_p%d_godot.log" % port))
    try:
        b = Bridge(port)
        hashes = []
        t0 = None
        sim0 = 0.0
        last = None
        for a in actions:
            a = dict(a)
            name = a.pop("action")
            if name == "reset":
                a["seed"] = seed
            r = b.call(name, **a)
            if name == "reset":
                t0 = time.time()
                sim0 = r["obs"]["sim_s"]
            hashes.append(r.get("obs_hash"))
            last = r
        wall = time.time() - t0
        sim = last["obs"]["sim_s"] - sim0
        out[port] = {"hashes": hashes, "wall": wall, "sim": sim, "end": (last["obs"]["day"], last["obs"]["clock"], last["obs"]["objective"]["step"])}
        b.call("quit")
    finally:
        try:
            proc.wait(30)
        except Exception:
            proc.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--actions", required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--copies", type=int, default=2)
    ap.add_argument("--base-port", type=int, default=18780)
    ap.add_argument("--logdir", default=os.path.join(SLICE, "logs", "agent_runs", "replay"))
    args = ap.parse_args()
    os.makedirs(args.logdir, exist_ok=True)
    actions = json.load(open(args.actions))
    out = {}
    ths = [threading.Thread(target=run_copy, args=(args.base_port + i, args.seed, actions, out, args.logdir)) for i in range(args.copies)]
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    ports = sorted(out)
    ref = out[ports[0]]["hashes"]
    same = all(out[p]["hashes"] == ref for p in ports) and len(ports) == args.copies
    first_diff = None
    if not same and len(ports) > 1:
        for i, (x, y) in enumerate(zip(ref, out[ports[1]]["hashes"])):
            if x != y:
                first_diff = i
                break
    for p in ports:
        o = out[p]
        print("copy port=%d steps=%d sim=%.1fs wall=%.1fs speed=%.2f game-s/wall-s end=%s" % (p, len(o["hashes"]), o["sim"], o["wall"], o["sim"] / max(o["wall"], 1e-6), o["end"]))
    print("REPLAY_IDENTICAL" if same else "REPLAY_DIFFERS first_diff_step=%s" % first_diff)
    return 0 if same else 1


if __name__ == "__main__":
    sys.exit(main())
