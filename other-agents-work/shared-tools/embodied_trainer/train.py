#!/usr/bin/env python3
"""Train an embodied-body policy with OpenAI-ES against one headless Godot process (MIT, original).

  python3 train.py --stage crawl --gens 300 --bodies 49 --out runs/crawl
  python3 train.py --stage crawl --gens 100 --out runs/crawl --resume          # continue later
  python3 train.py --stage walk --init-from runs/stand/policy_best.json --out runs/walk

Each generation: all bodies start from the same seeded pose (common random numbers); bodies 0..2p-1 run the antithetic
perturbations, the last body runs the current mean policy (the "centre", logged as the training curve).
Writes <out>/log.csv, checkpoint.json (resumable), policy_latest.json, policy_best.json, curve.png.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import signal
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from curriculum import STAGES, Tracker  # noqa: E402
from es import OpenAIES  # noqa: E402
from policy import CpgMlpPolicy, RunningNorm  # noqa: E402
import protocol  # noqa: E402

LOG_FIELDS = ["gen", "wall_s", "center_R", "pop_mean_R", "pop_max_R", "center_progress_m", "center_fell", "pop_progress_mean",
              "center_extra", "grad_norm", "step_norm", "sigma"]


def control_dt(info: dict) -> float:
    return float(info["action_repeat"]) / float(info["physics_hz"])


def rollout(env, policy: CpgMlpPolicy, thetas: np.ndarray, stage, seed, norm: RunningNorm, sample_every: int = 4,
            seconds: float | None = None, push_ns: float = 0.0, push_every: float = 2.0):
    """Run one episode for every body (thetas row i -> body i). Returns (returns, stats, obs_samples)."""
    secs = seconds or stage.seconds
    dt = control_dt(env.info)
    n_steps = int(round(secs / dt))
    seeds = [int(seed)] * env.n if np.isscalar(seed) else [int(x) for x in seed]
    obs, ex = env.reset(stage.pose, seeds, stage.noise)
    tr = Tracker(stage, env.info["extra_names"], ex, n_steps)
    mean, std = norm.mean.copy(), norm.std.copy()
    samples = []
    prng = np.random.default_rng(int(seeds[0]) + 17)
    push_steps = set(int(round(t / dt)) for t in np.arange(1.0, secs, push_every)) if push_ns > 0 else set()
    for k in range(n_steps):
        if k in push_steps:      # same shove for every body this generation (common random numbers)
            ang = prng.uniform(0, 2 * np.pi)
            mag = push_ns * prng.uniform(0.5, 1.0)
            env.call({"cmd": "push", "impulse": [mag * np.cos(ang), 0.0, mag * np.sin(ang)], "part": 1})
        if k % sample_every == 0:
            samples.append(obs[tr.alive])
        a = policy.act(thetas, obs, k * dt, mean, std)
        obs, ex = env.step(a)
        if not tr.step(ex).any():
            break
    R, st = tr.returns(secs)
    return R, st, (np.concatenate(samples) if samples else np.zeros((0, obs.shape[1])))


def save_json(path: str, obj) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f)
    os.replace(tmp, path)


def _jsonable(o):
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, dict):
        return {k: _jsonable(v) for k, v in o.items()}
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    return o


def plot_curve(log_path: str, out_png: str, title: str) -> str | None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    rows = list(csv.DictReader(open(log_path)))
    if not rows:
        return None
    g = [int(r["gen"]) for r in rows]
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
    ax[0].plot(g, [float(r["center_R"]) for r in rows], label="centre policy")
    ax[0].plot(g, [float(r["pop_mean_R"]) for r in rows], label="population mean", alpha=0.7)
    ax[0].set_xlabel("generation"); ax[0].set_ylabel("episode return"); ax[0].legend(); ax[0].set_title(title)
    ax[1].plot(g, [float(r["center_progress_m"]) for r in rows], label="centre forward progress (m)")
    ax[1].plot(g, [float(r["center_extra"]) for r in rows], label="stage metric", alpha=0.7)
    ax[1].set_xlabel("generation"); ax[1].legend()
    fig.tight_layout(); fig.savefig(out_png, dpi=90); plt.close(fig)
    return out_png


def stage_metric(stage_name: str, st: dict, i: int) -> float:
    if stage_name == "roll":
        return float(st["rolled"][i])
    if stage_name == "crawl":
        return float(st["clear_frac"][i])
    return float(st["alive_frac"][i])


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=sorted(STAGES), required=True)
    ap.add_argument("--gens", type=int, default=100)
    ap.add_argument("--bodies", type=int, default=49, help="odd: 2*pairs perturbations + 1 centre")
    ap.add_argument("--sigma", type=float, default=0.05)
    ap.add_argument("--lr", type=float, default=0.03)
    ap.add_argument("--hidden", type=int, default=32)
    ap.add_argument("--seconds", type=float, default=None, help="episode length (default per stage)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--init-from", default=None, help="policy JSON to start from (e.g. a previous stage)")
    ap.add_argument("--max-minutes", type=float, default=None, help="stop cleanly after this much wall time")
    ap.add_argument("--checkpoint-every", type=int, default=10)
    ap.add_argument("--center-evals", type=int, default=1,
                    help="extra copies of the centre policy on other seeds; best policy = best mean centre return")
    ap.add_argument("--init-amp", type=float, default=0.2, help="initial CPG amplitude (0 = start from the still pose)")
    ap.add_argument("--target-margin", type=float, default=0.05, help="must match EmbodiedBody.target_margin")
    ap.add_argument("--push-ns", type=float, default=0.0, help="random shoves (N*s on the torso) during episodes")
    ap.add_argument("--push-every", type=float, default=2.0)
    ap.add_argument("--puppet", type=float, default=0.0,
                    help="TRAINING ASSIST: upward trunk force (N) that fades linearly to 0 by --puppet-fade of the gens")
    ap.add_argument("--puppet-fade", type=float, default=0.6)
    ap.add_argument("--set-lr", type=float, default=None, help="override the learning rate after --resume")
    ap.add_argument("--stage-param", action="append", default=[], metavar="KEY=VALUE",
                    help="override a stage reward parameter, e.g. --stage-param alive_w=6 (repeatable)")
    ap.add_argument("--dispersion-goal", default=None,
                    help="warm-start the CPG from motion_packs: Dispersion goal (crawl, walk, stand, getup, ...)")
    ap.add_argument("--seed-pack", default="all", help="comma-separated motion packs to jack in (default all)")
    ap.add_argument("--seed-clip", default=None, help="reference clip id (default: top Dispersion ridge clip)")
    ap.add_argument("--seed-amp", type=float, default=0.5, help="scale on the fitted mocap CPG amplitudes")
    ap.add_argument("--seed-offset-blend", type=float, default=0.0,
                    help="0 = CPG centred on the stage start pose, 1 = centred on the mocap mean pose")
    ap.add_argument("--seed-freq", type=float, default=None, help="override the fitted gait frequency (Hz)")
    ap.add_argument("--active-tendons", action="store_true", help="add 4 policy outputs for tendon-group tones (Jolt only)")
    o = ap.parse_args(argv)

    stage = STAGES[o.stage]
    if o.stage_param:
        import dataclasses
        params = dict(stage.params)
        for kv in o.stage_param:
            k, _, v = kv.partition("=")
            params[k.strip()] = float(v)
        stage = dataclasses.replace(stage, params=params)
    os.makedirs(o.out, exist_ok=True)
    K = max(1, o.center_evals)
    pairs = max(1, (o.bodies - K) // 2)
    n = 2 * pairs + K
    env = protocol.GodotArena(n=n, log_path=os.path.join(o.out, "godot.log")).start()
    stop = {"flag": False}
    signal.signal(signal.SIGTERM, lambda *a: stop.update(flag=True))
    try:
        info = env.info
        tg_n = int(info.get("tendon_group_count", 0)) if o.active_tendons else 0
        act_dim = info["act_dim"] + tg_n
        policy = CpgMlpPolicy(info["obs_dim"], act_dim, (o.hidden,))
        lo, hi = np.array(info["lo"]), np.array(info["hi"])
        m = np.minimum(o.target_margin, 0.25 * (hi - lo))
        pose_a = np.clip(2 * (np.array(info["poses"][stage.pose]) - lo - m) / (hi - lo - 2 * m) - 1, -1, 1)
        if tg_n > 0:
            pose_a = np.concatenate([pose_a, np.zeros(tg_n)])
        ck_path = os.path.join(o.out, "checkpoint.json")
        log_path = os.path.join(o.out, "log.csv")
        best = {"R": -1e18}
        wall0 = 0.0
        if o.resume and os.path.exists(ck_path):
            ck = json.load(open(ck_path))
            es = OpenAIES(np.asarray(ck["es"]["theta"]), pairs, o.sigma, o.lr, seed=o.seed)
            es.load_state(ck["es"])
            if o.set_lr:
                es.lr = o.set_lr
                if hasattr(es, "opt") and hasattr(es.opt, "lr"):
                    es.opt.lr = o.set_lr
            norm = RunningNorm.from_state(ck["norm"])
            best = ck.get("best", best)
            wall0 = float(ck.get("wall_s", 0.0))
            print("resumed %s at gen %d" % (o.out, es.gen), flush=True)
        else:
            rng = np.random.default_rng(o.seed)
            norm = RunningNorm(info["obs_dim"])
            if o.init_from:
                p2, theta0, m0, s0 = CpgMlpPolicy.from_json(json.load(open(o.init_from)))
                if p2.n_params != policy.n_params:
                    raise SystemExit("init policy shape differs")
                norm.mean, norm.m2, norm.n = m0.copy(), (s0 ** 2) * 1000.0, 1000.0
            else:
                theta0 = policy.init_theta(rng, pose_a, amp=o.init_amp)
            if o.dispersion_goal:
                import warmstart
                packs = "all" if o.seed_pack == "all" else [x.strip() for x in o.seed_pack.split(",") if x.strip()]
                theta0, fit = warmstart.warm_start_theta(
                    policy, theta0, info, stage.pose, o.dispersion_goal, packs=packs, clip_id=o.seed_clip,
                    amp_scale=o.seed_amp, offset_blend=o.seed_offset_blend, freq=o.seed_freq,
                    margin=o.target_margin, control_dt=control_dt(info))
                warm_meta = {"goal": o.dispersion_goal, "packs": o.seed_pack, "clip": fit.clip_id, "ridge_seeds": fit.seeds,
                             "freq_hz": round(fit.freq_hz, 3), "amp_scale": o.seed_amp,
                             "offset_blend": o.seed_offset_blend, "fit_r2_mean": round(float(np.mean(fit.r2)), 3)}
                save_json(os.path.join(o.out, "warm_start.json"), warm_meta)
                print("warm start from %s (goal %s, f %.2f Hz, ridge %s)" % (fit.clip_id, o.dispersion_goal, fit.freq_hz,
                                                                            fit.seeds), flush=True)
            es = OpenAIES(theta0, pairs, o.sigma, o.lr, seed=o.seed)
            with open(log_path, "w", newline="") as f:
                csv.writer(f).writerow(LOG_FIELDS)
        t0 = time.time()
        meta_base = {"stage": stage.name, "pose": stage.pose, "physics_hz": info["physics_hz"], "action_repeat": info["action_repeat"],
                     "engine": info["engine"], "godot": info["godot"], "trainer": "OpenAI-ES (antithetic, centred ranks, Adam)",
                     "dof_names": info["dof_names"]}
        if os.path.exists(os.path.join(o.out, "warm_start.json")):
            meta_base["warm_start"] = json.load(open(os.path.join(o.out, "warm_start.json")))
        end_gen = es.gen + o.gens
        while es.gen < end_gen and not stop["flag"]:
            if o.max_minutes and (time.time() - t0) / 60.0 > o.max_minutes:
                print("time budget reached", flush=True)
                break
            cands = es.ask()
            thetas = np.vstack([cands] + [es.theta[None]] * K)
            seed = int(es.rng.integers(1 << 30))
            seeds = [seed] * (2 * pairs + 1) + [seed + 7919 * j for j in range(1, K)]
            if o.puppet > 0:
                frac = (es.gen - (end_gen - o.gens)) / max(1.0, o.gens * o.puppet_fade)
                env.call({"cmd": "configure", "props": {"puppet_assist": float(max(0.0, o.puppet * (1.0 - frac)))}})
            R, st, samples = rollout(env, policy, thetas, stage, seeds, norm, seconds=o.seconds, push_ns=o.push_ns,
                                     push_every=o.push_every)
            centre_theta = es.theta.copy()
            centre_norm = (norm.mean.copy(), norm.std.copy())
            norm.update(samples[:: max(1, len(samples) // 2000)])
            inf = es.tell(R[:2 * pairs])
            c = 2 * pairs
            Rc = float(R[c:].mean())
            R = R[:c + 1].copy()
            R[c] = Rc
            row = [es.gen, round(wall0 + time.time() - t0, 1), round(float(R[c]), 4), round(float(R[:c].mean()), 4),
                   round(float(R[:c].max()), 4), round(float(st["progress_m"][c]), 4), int(st["fell"][c]),
                   round(float(st["progress_m"][:c].mean()), 4), round(stage_metric(stage.name, st, c), 4),
                   round(inf["grad_norm"], 3), round(inf["step_norm"], 4), es.sigma]
            with open(log_path, "a", newline="") as f:
                csv.writer(f).writerow(row)
            if es.gen % 5 == 0 or es.gen == 1:
                print("gen %4d  centre R %.3f  pop %.3f/%.3f  progress %.2fm  metric %.2f  %.0fs" % (
                    es.gen, R[c], R[:c].mean(), R[:c].max(), st["progress_m"][c], stage_metric(stage.name, st, c),
                    time.time() - t0), flush=True)
            if R[c] > best["R"]:
                best = {"R": float(R[c]), "gen": es.gen - 1}
                save_json(os.path.join(o.out, "policy_best.json"), policy.to_json(
                    centre_theta, centre_norm[0], centre_norm[1], name=stage.name, stage=stage.name, pose=stage.pose,
                    meta=dict(meta_base, gen=es.gen - 1, train_return=float(R[c]))))
            if es.gen % o.checkpoint_every == 0 or es.gen >= end_gen:
                save_json(ck_path, _jsonable({"es": es.state(), "norm": norm.state(), "best": best, "stage": stage.name,
                                              "wall_s": wall0 + time.time() - t0, "bodies": n}))
                save_json(os.path.join(o.out, "policy_latest.json"), policy.to_json(
                    es.theta, norm.mean, norm.std, name=stage.name, stage=stage.name, pose=stage.pose,
                    meta=dict(meta_base, gen=es.gen)))
        save_json(ck_path, _jsonable({"es": es.state(), "norm": norm.state(), "best": best, "stage": stage.name,
                                      "wall_s": wall0 + time.time() - t0, "bodies": n}))
        save_json(os.path.join(o.out, "policy_latest.json"), policy.to_json(
            es.theta, norm.mean, norm.std, name=stage.name, stage=stage.name, pose=stage.pose, meta=dict(meta_base, gen=es.gen)))
        plot_curve(log_path, os.path.join(o.out, "curve.png"), "stage %s" % stage.name)
        print("done: gen %d, best centre R %.3f (gen %s), %.1f min" % (es.gen, best["R"], best.get("gen"), (time.time() - t0) / 60), flush=True)
    finally:
        env.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
