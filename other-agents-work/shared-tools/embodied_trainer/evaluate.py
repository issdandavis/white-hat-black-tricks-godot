#!/usr/bin/env python3
"""Evaluate a trained policy inside Godot using the pure-GDScript runtime (the same code path the game uses), MIT.

  python3 evaluate.py runs/crawl/policy_best.json --seconds 10 --bodies 16 [--json out.json] [--compare-python]

Every body starts from the policy's pose with a different seed and small joint noise, then the GDScript policy drives
the joint motors for --seconds of simulated time (no Python in the loop). Reports distance per 10 s, fall rate and
stage-specific success. --compare-python also runs the same seeds with the numpy policy in the loop and reports the
largest trajectory difference (runtime parity in closed loop).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import protocol  # noqa: E402
from policy import CpgMlpPolicy  # noqa: E402


def _x(env, ex, name):
    return env.extra(ex, name)


def evaluate(env, pj: dict, seconds: float = 10.0, seed0: int = 1000, noise: float = 0.03, chunk_ticks: int = 30,
             stage: str | None = None, push_ns: float = 0.0, push_at: float = 2.0) -> dict:
    stage = stage or pj.get("stage", "")
    pose = pj.get("pose", "stand")
    seeds = [seed0 + i for i in range(env.n)]
    obs, ex = env.reset(pose, seeds, noise)
    z0, x0 = _x(env, ex, "com_z").copy(), _x(env, ex, "com_x").copy()
    env.set_policy(pj, True)
    hz = int(env.info["physics_hz"])
    total = int(round(seconds * hz))
    fell = np.zeros(env.n, bool)
    flipped = np.zeros(env.n, bool)
    rolled_at = np.full(env.n, np.nan)
    clear = np.zeros(env.n)
    support = np.zeros(env.n)
    head_min = np.full(env.n, np.inf)
    viol_n = 0
    viol_max = 0.0
    chunks = 0
    done = 0
    push_tick = int(round(push_at * hz)) if push_ns > 0 else -1
    while done < total:
        k = min(chunk_ticks, total - done)
        if done < push_tick < done + k:
            k = push_tick - done            # stop exactly at the shove
        if done == push_tick:               # one sideways shove on the chest of every body (same for all seeds)
            env.call({"cmd": "push", "impulse": [push_ns, 0.0, 0.0], "part": 1})
        obs, ex = env.run(k)
        done += k
        chunks += 1
        head = _x(env, ex, "head_y")
        chest = _x(env, ex, "chest_up")
        head_min = np.minimum(head_min, head)
        v = _x(env, ex, "max_limit_violation")
        viol_n += int((v > 0.2).sum())
        viol_max = max(viol_max, float(v.max()))
        fell |= head < 1.0
        flipped |= chest > 0.3
        newly = np.isnan(rolled_at) & (chest < -0.7)
        rolled_at[newly] = done / hz
        clear += _x(env, ex, "trunk_contact") < 0.5
        support += (_x(env, ex, "n_support") >= 3) & (_x(env, ex, "trunk_contact") < 0.5)
    env.set_policy(None, False)
    dz = _x(env, ex, "com_z") - z0
    dx = _x(env, ex, "com_x") - x0
    per10 = dz * (10.0 / seconds)
    out = {"policy": pj.get("name", ""), "stage": stage, "pose": pose, "bodies": env.n, "seconds": seconds,
           "distance_m_mean": float(dz.mean()), "distance_m_std": float(dz.std()),
           "distance_per_10s_mean": float(per10.mean()), "distance_per_10s_min": float(per10.min()),
           "distance_per_10s_max": float(per10.max()), "lateral_drift_m_mean": float(np.abs(dx).mean()),
           "energy_per_s_mean": float(_x(env, ex, "energy_total").mean() / seconds),
           "trunk_clear_frac_mean": float((clear / max(chunks, 1)).mean()),
           "hands_knees_frac_mean": float((support / max(chunks, 1)).mean()),
           "head_final_mean": float(_x(env, ex, "head_y").mean()), "head_min_mean": float(head_min.mean()),
           "limit_violation_sample_rate": viol_n / float(max(chunks, 1) * env.n), "limit_violation_worst_rad": viol_max}
    if stage == "roll":
        rolled = _x(env, ex, "chest_up") < -0.7
        out["roll_success_rate"] = float(rolled.mean())
        out["roll_time_s_mean"] = float(np.nanmean(rolled_at)) if np.isfinite(rolled_at).any() else None
    elif stage == "crawl":
        out["flip_rate"] = float(flipped.mean())
        out["fall_rate"] = float(flipped.mean())
    elif stage in ("stand", "walk"):
        out["fall_rate"] = float(fell.mean())
        out["upright_final_rate"] = float((_x(env, ex, "head_y") > 1.3).mean())
    return out


def stress_limits(env, seconds: float = 8.0, pose: str = "stand", hold_steps: int = 15, seed: int = 3) -> dict:
    """Random joint targets held for hold_steps control steps: how often any joint is >0.2 rad past its range."""
    rng = np.random.default_rng(seed)
    obs, ex = env.reset(pose, [seed + i for i in range(env.n)], 0.03)
    steps = int(round(seconds * env.info["physics_hz"] / env.info["action_repeat"]))
    a = rng.uniform(-1, 1, (env.n, env.info["act_dim"]))
    n_bad, worst, samples = 0, 0.0, 0
    for k in range(steps):
        if k % hold_steps == 0:
            a = rng.uniform(-1, 1, (env.n, env.info["act_dim"]))
        obs, ex = env.step(a)
        v = _x(env, ex, "max_limit_violation")
        n_bad += int((v > 0.2).sum())
        worst = max(worst, float(v.max()))
        samples += env.n
    return {"pose": pose, "seconds": seconds, "bodies": env.n, "violation_sample_rate": n_bad / float(samples),
            "worst_rad": worst}


def compare_python(env, pj: dict, steps: int = 60, seed: int = 7) -> float:
    """Closed-loop parity: Python-driven vs GDScript-driven rollout from the same seed. Returns max |obs diff|."""
    pol, theta, mean, std = CpgMlpPolicy.from_json(pj)
    dt = float(env.info["action_repeat"]) / float(env.info["physics_hz"])
    obs, _ = env.reset(pj.get("pose", "stand"), [seed] * env.n, 0.03)
    traj_py = []
    for k in range(steps):
        a = pol.act(theta, obs, k * dt, mean, std)
        obs, _ = env.step(a)
        traj_py.append(obs[0].copy())
    obs, _ = env.reset(pj.get("pose", "stand"), [seed] * env.n, 0.03)
    env.set_policy(pj, True)
    traj_gd = []
    for k in range(steps):
        obs, _ = env.run(int(env.info["action_repeat"]))
        traj_gd.append(obs[0].copy())
    env.set_policy(None, False)
    d = np.max(np.abs(np.array(traj_py) - np.array(traj_gd)), axis=1)
    compare_python.first_divergence = int(np.argmax(d > 1e-3)) if (d > 1e-3).any() else None
    compare_python.first_step_diff = float(d[0])
    return float(d.max())


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("policy", nargs="*", help="one or more policy JSON files (evaluated in one Godot session)")
    ap.add_argument("--seconds", type=float, default=10.0)
    ap.add_argument("--bodies", type=int, default=16)
    ap.add_argument("--stage", default=None)
    ap.add_argument("--json", default=None)
    ap.add_argument("--push-ns", type=float, default=0.0, help="shove every body's chest sideways (N*s) at --push-at s")
    ap.add_argument("--push-at", type=float, default=2.0)
    ap.add_argument("--compare-python", action="store_true")
    ap.add_argument("--stress-limits", action="store_true", help="also run the random-target joint limit stress test")
    o = ap.parse_args(argv)
    results = []
    with protocol.GodotArena(n=o.bodies) as env:
        for path in o.policy:
            pj = json.load(open(path))
            res = evaluate(env, pj, o.seconds, stage=o.stage, push_ns=o.push_ns, push_at=o.push_at)
            res["file"] = path
            if o.compare_python:
                res["closed_loop_max_obs_diff"] = compare_python(env, pj)
                res["closed_loop_first_step_diff"] = compare_python.first_step_diff
                res["closed_loop_first_divergence_step"] = compare_python.first_divergence
            results.append(res)
        if o.stress_limits:
            for pose in ("stand", "quadruped", "supine"):
                results.append({"stress_limits": stress_limits(env, pose=pose)})
    out = results[0] if len(results) == 1 else results
    print(json.dumps(out, indent=1))
    if o.json:
        with open(o.json, "w") as f:
            json.dump(out, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
