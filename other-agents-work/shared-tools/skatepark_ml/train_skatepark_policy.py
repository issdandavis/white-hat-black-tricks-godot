#!/usr/bin/env python3
"""Train the skatepark 11 -> 32 -> 32 -> 10 MLPathBender policy (pure NumPy, deterministic).

MIT License (original work for White Hat, Black Tricks).

Usage (from /workspace/shared-tools):
    python3 -m skatepark_ml.train_skatepark_policy [--epochs 400] [--out PATH]

Writes artifacts/ml_path_bend_policy_skatepark.json in Graphy 2's exact schema.
Never writes inside /workspace/ml-locomotion-skate/.
"""
from __future__ import annotations

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np

try:
    from .policy import NumpyMLP, export_policy, PolicyRunner
    from .teacher import skatepark_teacher
    from .courses import make_courses
except ImportError:  # run as a script
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from skatepark_ml.policy import NumpyMLP, export_policy, PolicyRunner
    from skatepark_ml.teacher import skatepark_teacher
    from skatepark_ml.courses import make_courses

HERE = Path(__file__).resolve().parent
DEFAULT_OUT = HERE / "artifacts" / "ml_path_bend_policy_skatepark.json"
GRAPHY_LAYOUT = Path("/workspace/ml-locomotion-skate/assets/curved_log_layout.json")  # read-only


def _phase(rng, n):
    ph = rng.uniform(0, 2 * math.pi, n)
    return np.sin(ph), np.cos(ph)


def build_dataset(n: int = 30000, seed: int = 2026):
    rng = np.random.default_rng(seed)
    parts = []

    def pack(lat, hdg, curv, pitch, roll, bL, bR, spd, skate):
        ps, pc = _phase(rng, len(lat))
        return np.stack([lat, hdg, curv, pitch, roll, bL, bR, spd, ps, pc, skate], axis=-1)

    # 1. general skate + a little walking so the walk branch stays sane
    m = n
    skate = (rng.uniform(0, 1, m) > 0.15).astype(float)
    bumpy = rng.uniform(0, 1, m) > 0.35
    bL = np.where(bumpy, rng.uniform(-0.14, 0.22, m), 0.0)
    bR = np.where(bumpy, np.clip(bL + rng.normal(0, 0.08, m), -0.14, 0.22), 0.0)
    parts.append(pack(rng.normal(0, 0.30, m), rng.normal(0, 0.32, m), rng.normal(0, 0.24, m),
                      rng.normal(0, 0.20, m), rng.normal(0, 0.18, m), bL, bR,
                      np.where(skate > 0.5, rng.uniform(2.0, 6.5, m), rng.uniform(1.0, 2.3, m)), skate))

    # 2. on-course rollouts: sample the four skatepark courses densely with tracking-error noise
    for c in make_courses().values():
        s = rng.uniform(0, c.length_m, n // 3)
        p = c.sample(s)
        k = len(s)
        parts.append(pack(rng.normal(0, 0.25, k), rng.normal(0, 0.25, k), p["curv"], p["pitch"], p["roll"],
                          p["bump_l"], p["bump_r"], np.full(k, c.speed) + rng.normal(0, 0.4, k), np.ones(k)))

    # 3. banked walls / bowls: large signed bank correlated with curvature (outside higher)
    k = n // 2
    curv = rng.uniform(-0.40, 0.40, k)
    bank = np.clip(rng.uniform(0.15, 0.85, k) * np.where(np.abs(curv) > 0.04, 1.0, 0.6), 0, 0.85)
    roll = np.clip(np.arcsin(np.clip(bank * np.sign(curv + 1e-9), -0.85, 0.85)), -0.6, 0.6)
    parts.append(pack(rng.normal(0, 0.22, k), rng.normal(0, 0.25, k), curv, rng.normal(0, 0.12, k), roll,
                      rng.normal(0, 0.012, k), rng.normal(0, 0.012, k), rng.uniform(2.6, 6.2, k), np.ones(k)))

    # 4. coping lips / transitions: steep pitch both signs with small periodic bump deltas
    k = n // 3
    ph = rng.uniform(0, 2 * math.pi, k)
    parts.append(pack(rng.normal(0, 0.22, k), rng.normal(0, 0.25, k), rng.normal(0, 0.12, k),
                      rng.uniform(-0.6, 0.6, k), rng.normal(0, 0.08, k),
                      0.03 * np.sin(ph) + rng.normal(0, 0.01, k), 0.03 * np.sin(ph + 0.4) + rng.normal(0, 0.01, k),
                      rng.uniform(2.5, 5.8, k), np.ones(k)))

    # 5. trick landing: descending approach (pitch < 0) and touchdown slap (pitch > 0 + symmetric bumps)
    k = n // 3
    half = k // 2
    pitch_d = rng.uniform(-0.55, -0.02, half)
    desc = pack(rng.normal(0, 0.2, half), rng.normal(0, 0.2, half), rng.normal(0, 0.06, half), pitch_d,
                rng.normal(0, 0.05, half), rng.normal(0, 0.01, half), rng.normal(0, 0.01, half),
                rng.uniform(3.0, 6.0, half), np.ones(half))
    kk = k - half
    slap = rng.uniform(0.0, 0.08, kk)
    touch = pack(rng.normal(0, 0.3, kk), rng.normal(0, 0.3, kk), rng.normal(0, 0.06, kk), rng.uniform(0.02, 0.35, kk),
                 rng.normal(0, 0.05, kk), slap, slap * rng.uniform(0.8, 1.0, kk), rng.uniform(3.0, 6.0, kk), np.ones(kk))
    parts += [desc, touch]

    # 6. Graphy 2's curved cedar-log ramp + banked wall profiles (read-only), if present
    if GRAPHY_LAYOUT.exists():
        lay = json.loads(GRAPHY_LAYOUT.read_text())
        rp = np.array([[q["pitch_deg"], q["k_raw"], q["k_tapered"]] for q in lay["ramp"]["profile"]])
        wp = np.array([[q["bank_deg"], q["k_raw"], q["k_tapered"]] for q in lay["wall"]["plan"]])
        k = n // 3
        h = k // 2
        ir = rng.integers(0, len(rp), h)
        sg = rng.choice([-1.0, 1.0], h)
        ramp = pack(rng.normal(0, 0.22, h), rng.normal(0, 0.25, h), sg * rp[ir, 2] * rng.choice([-1, 1], h) * 0.5,
                    np.radians(rp[ir, 0]) * sg, rng.normal(0, 0.04, h), 0.025 * np.sin(rng.uniform(0, 6.28, h)),
                    0.025 * np.sin(rng.uniform(0, 6.28, h)), rng.uniform(2.6, 5.6, h), np.ones(h))
        iw = rng.integers(0, len(wp), k - h)
        bank = np.radians(wp[iw, 0]) * rng.uniform(0.55, 1.0, k - h)
        wall = pack(rng.normal(0, 0.22, k - h), rng.normal(0, 0.25, k - h), -wp[iw, 2], rng.normal(0, 0.03, k - h),
                    -np.clip(bank, 0, 0.6), 0.025 * np.sin(rng.uniform(0, 6.28, k - h)),
                    0.025 * np.sin(rng.uniform(0, 6.28, k - h)), rng.uniform(2.6, 5.6, k - h), np.ones(k - h))
        parts += [ramp, wall]

    X = np.concatenate(parts, axis=0)
    Y = skatepark_teacher(X)
    perm = rng.permutation(len(X))
    return X[perm], Y[perm]


def train(epochs: int = 400, seed: int = 42, n: int = 30000, verbose: bool = True):
    X, Y = build_dataset(n)
    mean = X.mean(axis=0)
    std = X.std(axis=0) + 1e-6
    Xn = (X - mean) / std
    nt = int(len(X) * 0.9)
    Xtr, Ytr, Xva, Yva = Xn[:nt], Y[:nt], Xn[nt:], Y[nt:]
    mlp = NumpyMLP(seed=seed)
    rng = np.random.default_rng(seed)
    bs = 512
    hist = []
    for ep in range(epochs):
        lr = 3e-3 * (0.15 + 0.85 * 0.5 * (1 + math.cos(math.pi * ep / epochs)))
        idx = rng.permutation(nt)
        for i in range(0, nt, bs):
            b = idx[i:i + bs]
            mlp.step(Xtr[b], Ytr[b], lr=lr)
        if ep % 25 == 0 or ep == epochs - 1:
            from .policy import OUT_SCALE
            vl = float(np.sqrt(np.mean(((mlp.predict(Xva) - Yva) / OUT_SCALE) ** 2)))
            hist.append((ep, vl))
            if verbose:
                print(f"epoch {ep:4d}  val_norm_rmse {vl:.5f}")
    from .policy import OUT_SCALE
    rmse = float(np.sqrt(np.mean(((mlp.predict(Xva) - Yva) / OUT_SCALE) ** 2)))
    per_out = np.sqrt(np.mean((mlp.predict(Xva) - Yva) ** 2, axis=0))
    return mlp, mean, std, rmse, per_out, len(X), hist


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--epochs", type=int, default=400)
    ap.add_argument("--samples", type=int, default=30000)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    if str(a.out.resolve()).startswith("/workspace/ml-locomotion-skate"):
        raise SystemExit("refusing to write inside Graphy 2's folder")
    t0 = time.time()
    mlp, mean, std, rmse, per_out, n_total, hist = train(a.epochs, a.seed, a.samples, not a.quiet)
    from .policy import OUTPUT_NAMES
    export_policy(mlp, mean, std, a.out, extra={
        "val_norm_rmse": round(rmse, 5),
        "val_rmse_per_output": {k: round(float(v), 5) for k, v in zip(OUTPUT_NAMES, per_out)},
        "trained_by": "codet skatepark_ml/train_skatepark_policy.py",
        "training_samples": int(n_total),
        "license": "MIT (original)",
    })
    print(f"saved {a.out}  samples={n_total}  val_norm_rmse={rmse:.5f}  {time.time() - t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
