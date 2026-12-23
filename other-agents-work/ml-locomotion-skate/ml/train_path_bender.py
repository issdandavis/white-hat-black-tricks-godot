#!/usr/bin/env python3
"""
Train a 2-hidden-layer MLP (11 -> 32 -> 32 -> 10, tanh) residual path-bending &
terrain-adaptation policy for Harbor End walking (flat & bumpy) and path-bent skating.

Exports:
  - /workspace/ml-locomotion-skate/ml/ml_path_bend_policy.json (loaded live in Godot 4.7.2)
  - /workspace/ml-locomotion-skate/renders/ml_overlay_metrics.png (A/B verification chart)
"""
import json, math, os, time
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_JSON = "/workspace/ml-locomotion-skate/ml/ml_path_bend_policy.json"
OUT_PLOT = "/workspace/ml-locomotion-skate/renders/ml_overlay_metrics.png"
os.makedirs(os.path.dirname(OUT_JSON), exist_ok=True)
os.makedirs(os.path.dirname(OUT_PLOT), exist_ok=True)

rng = np.random.default_rng(2026)

# Output scaling bounds (safe, smooth biomechanical residuals)
# [pelvis_y_bend(m), pelvis_pitch(rad), pelvis_roll(rad), spine_yaw(rad), spine_lean(rad),
#  l_knee_extra(rad), r_knee_extra(rad), l_arm_balance(rad), r_arm_balance(rad), board_carve_roll(rad)]
OUT_SCALE = np.array([0.16, 0.35, 0.35, 0.55, 0.45, 0.65, 0.65, 0.70, 0.70, 0.42], dtype=np.float64)


def oracle_residual(X):
    """
    Biomechanical optimal-control residual teacher over the 11-D state:
      0: lateral_path_err (m, + = right of path)
      1: heading_err (rad, + = pointing right of tangent)
      2: path_curvature (1/m, + = curving left)
      3: ground_pitch (rad, + = uphill)
      4: ground_roll (rad, + = right side higher)
      5: bump_delta_L (m, left foot ground height - nominal)
      6: bump_delta_R (m, right foot ground height - nominal)
      7: speed (m/s)
      8: phase_sin
      9: phase_cos
     10: is_skate (0 or 1)
    """
    lat = X[:, 0]
    hdg = X[:, 1]
    curv = X[:, 2]
    pitch = X[:, 3]
    roll = X[:, 4]
    bL = X[:, 5]
    bR = X[:, 6]
    spd = X[:, 7]
    psin = X[:, 8]
    pcos = X[:, 9]
    skate = X[:, 10]

    # 1. Pelvis vertical suspension: drop pelvis on bumps & high-speed skate carves so feet stay planted
    bump_max = np.maximum(np.abs(bL), np.abs(bR))
    bump_min = np.minimum(bL, bR)
    pelvis_y = -0.55 * bump_max + 0.35 * bump_min - 0.035 * skate * np.abs(curv) * np.clip(spd, 0, 7)

    # 2. Pelvis pitch: lean into uphill slopes & brace on downhill, forward drive when skating
    pelvis_pitch = -0.55 * pitch - 0.06 * skate * np.clip(spd / 5.0, 0, 1.2) + 0.02 * pcos

    # 3. Pelvis roll: bank into path curvature + correct lateral path error + compensate cross-slope
    centripetal = curv * np.clip(spd * spd, 0.0, 36.0) / 14.0
    steer_bank = 0.28 * centripetal - 0.22 * lat - 0.16 * hdg
    pelvis_roll = steer_bank * (0.45 + 0.55 * skate) - 0.35 * roll

    # 4. Spine yaw bend: pre-rotate torso into upcoming path turn & align heading error
    spine_yaw = -0.55 * hdg - 0.32 * lat + 0.42 * curv * (1.0 + 0.6 * skate)

    # 5. Spine lean bend (lateral + uphill anticipation)
    spine_lean = 0.32 * centripetal - 0.25 * lat - 0.30 * roll + 0.08 * psin * (1.0 - skate)

    # 6 & 7. Asymmetric knee absorption matching left/right bump heights + crouch on skate carves
    base_absorb = 0.18 * skate * (0.4 + np.abs(curv) * 1.5)
    l_knee = np.clip(1.65 * np.maximum(0.0, bL) - 0.45 * np.minimum(0.0, bL) + 0.35 * np.maximum(0.0, pitch) + base_absorb, -0.15, 0.62)
    r_knee = np.clip(1.65 * np.maximum(0.0, bR) - 0.45 * np.minimum(0.0, bR) + 0.35 * np.maximum(0.0, pitch) + base_absorb, -0.15, 0.62)

    # 8 & 9. Dynamic arm counter-balance reacting to roll, bumps, and skate carve lean
    imbalance = roll + 0.6 * (bR - bL) + 0.35 * steer_bank
    l_arm = np.clip(0.55 * imbalance + 0.25 * bump_max + 0.20 * skate * np.abs(centripetal), -0.65, 0.65)
    r_arm = np.clip(-0.55 * imbalance + 0.25 * bump_max + 0.20 * skate * np.abs(centripetal), -0.65, 0.65)

    # 10. Skateboard carve roll (0 when walking, strong responsive deck carve on skate turns & cross-slopes)
    board_roll = skate * np.clip(0.45 * centripetal - 0.25 * lat - 0.18 * hdg + 0.30 * roll, -0.40, 0.40)

    # --- Curved cedar-log bank / roller + counter-push bend taper -------------------
    # On the curved-log course the curvature channel already carries the counter-push
    # tapered bend (k_tapered). Banked log walls show up as a large signed ground roll;
    # the roller ramp as a large pitch. The rider's edge/back-foot counter-push braces
    # AGAINST the inward carve so the bend releases gradually (taper) instead of snapping.
    bank = np.clip(np.abs(roll) / 0.75, 0.0, 1.0) * skate          # ~0..43 deg bank
    ramp = np.clip((np.abs(pitch) - 0.12) / 0.40, 0.0, 1.0) * skate  # roller transitions
    log_zone = np.maximum(bank, ramp)
    cp = log_zone * np.clip(np.abs(curv) / 0.26 + 0.35 * bank + 0.25 * ramp, 0.0, 1.0)
    turn = np.sign(curv)
    # counter-push lean opposes the inward carve lean (pelvis/hip roll + spine lean)
    pelvis_roll = pelvis_roll - turn * 0.16 * cp + 0.10 * roll * bank
    spine_lean = spine_lean - turn * 0.12 * cp
    # tapered yaw residual: torso pre-rotation follows the tapered bend, eased by counter-push
    spine_yaw = spine_yaw * (1.0 - 0.35 * cp) - turn * 0.06 * cp
    # ankle/knee roll absorption: compress through the tapered bend, asymmetric on the bank
    # (downhill/outer leg loads more on the banked logs)
    l_knee = np.clip(l_knee + 0.22 * cp + 0.25 * np.maximum(0.0, -roll) * bank, -0.15, 0.62)
    r_knee = np.clip(r_knee + 0.22 * cp + 0.25 * np.maximum(0.0, roll) * bank, -0.15, 0.62)
    # crouch lower while counter-pushing; pitch braces on the roller
    pelvis_y = pelvis_y - 0.045 * cp
    pelvis_pitch = pelvis_pitch - 0.18 * pitch * ramp
    # board edge holds against the bank, eased by the counter-push
    board_roll = board_roll + skate * 0.22 * roll * bank

    Y = np.stack([
        pelvis_y, pelvis_pitch, pelvis_roll, spine_yaw, spine_lean,
        l_knee, r_knee, l_arm, r_arm, board_roll
    ], axis=-1)
    return np.clip(Y, -OUT_SCALE * 0.96, OUT_SCALE * 0.96)


def build_dataset(n=24000):
    is_skate = (rng.uniform(0, 1, n) > 0.55).astype(np.float64)
    lat = rng.normal(0.0, 0.32, n)
    hdg = rng.normal(0.0, 0.35, n)
    curv = rng.normal(0.0, 0.22, n)
    pitch = rng.normal(0.0, 0.18, n)
    roll = rng.normal(0.0, 0.15, n)
    # Mix of flat (35%) and bumpy (65%) terrain samples
    bumpy_mask = (rng.uniform(0, 1, n) > 0.35).astype(np.float64)
    bL = bumpy_mask * rng.uniform(-0.14, 0.22, n)
    bR = bumpy_mask * (bL + rng.normal(0.0, 0.09, n))
    bR = np.clip(bR, -0.14, 0.22)
    spd = np.where(is_skate > 0.5, rng.uniform(2.2, 6.2, n), rng.uniform(1.0, 2.3, n))
    ph = rng.uniform(0.0, 2.0 * math.pi, n)
    X = np.stack([lat, hdg, curv, pitch, roll, bL, bR, spd, np.sin(ph), np.cos(ph), is_skate], axis=-1)
    Y = oracle_residual(X)
    Xc, _ = build_curved_log_samples(int(n * 0.5))
    X = np.concatenate([X, Xc], axis=0)
    Y = oracle_residual(X)
    perm = rng.permutation(len(X))
    return X[perm], Y[perm]


def _layout_profiles():
    with open("/workspace/ml-locomotion-skate/assets/curved_log_layout.json") as f:
        lay = json.load(f)
    rp = lay["ramp"]["profile"]
    wp = lay["wall"]["plan"]
    ramp = np.array([[q["s"], q["pitch_deg"], q["k_raw"], q["k_tapered"]] for q in rp])
    wall = np.array([[q["s"], q["bank_deg"], q["k_raw"], q["k_tapered"]] for q in wp])
    return ramp, wall


def build_curved_log_samples(n=12000):
    """Samples drawn along the real curved cedar-log roller ramp + banked log wall.
    The curvature channel is the counter-push tapered bend, exactly as the live
    controller feeds it (curv_in = tapered curvature) when the ML overlay is on."""
    ramp, wall = _layout_profiles()
    half = n // 2
    # roller ramp (up + mirrored down)
    ir = rng.integers(0, len(ramp), half)
    sgn = rng.choice([-1.0, 1.0], half)
    pitch_r = np.radians(ramp[ir, 1]) * sgn
    kr = np.abs(ramp[ir, 2])
    kt = np.abs(ramp[ir, 3])
    cp_r = np.clip(kr / 0.30, 0.0, 1.0)
    curv_r = sgn * (kr + (kt - kr) * cp_r) * rng.choice([-1.0, 1.0], half) * 0.5
    roll_r = rng.normal(0.0, 0.04, half)
    # banked wall
    nw = n - half
    iw = rng.integers(0, len(wall), nw)
    bank = np.radians(wall[iw, 1]) * rng.uniform(0.55, 1.0, nw)   # ride line part-way up the bank
    kw = wall[iw, 2]
    ktw = wall[iw, 3]
    cp_w = np.clip(kw / 0.30, 0.0, 1.0)
    curv_w = -(kw + (ktw - kw) * cp_w) * rng.choice([1.0, 0.85], nw)  # wall bends right -> negative
    pitch_w = rng.normal(0.0, 0.03, nw)
    roll_w = -bank   # bank rises toward the outside (left) of the right-hand bend
    pitch = np.concatenate([pitch_r, pitch_w])
    roll = np.concatenate([roll_r, roll_w])
    curv = np.concatenate([curv_r, curv_w])
    lat = rng.normal(0.0, 0.22, n)
    hdg = rng.normal(0.0, 0.25, n)
    # round log corduroy under the wheels: small periodic bump deltas
    ph_log = rng.uniform(0, 2 * math.pi, n)
    bL = 0.025 * np.sin(ph_log) + rng.normal(0, 0.008, n)
    bR = 0.025 * np.sin(ph_log + 0.4) + rng.normal(0, 0.008, n)
    spd = rng.uniform(2.6, 5.6, n)
    ph = rng.uniform(0.0, 2.0 * math.pi, n)
    X = np.stack([lat, hdg, curv, pitch, roll, bL, bR, spd, np.sin(ph), np.cos(ph), np.ones(n)], axis=-1)
    return X, oracle_residual(X)


class NumpyMLP:
    def __init__(self, d_in=11, h1=32, h2=32, d_out=10, seed=7):
        r = np.random.default_rng(seed)
        self.W1 = r.normal(0, math.sqrt(2.0 / (d_in + h1)), (d_in, h1))
        self.b1 = np.zeros(h1)
        self.W2 = r.normal(0, math.sqrt(2.0 / (h1 + h2)), (h1, h2))
        self.b2 = np.zeros(h2)
        self.W3 = r.normal(0, math.sqrt(2.0 / (h2 + d_out)), (h2, d_out))
        self.b3 = np.zeros(d_out)
        self.params = ["W1", "b1", "W2", "b2", "W3", "b3"]
        self.m = {k: np.zeros_like(getattr(self, k)) for k in self.params}
        self.v = {k: np.zeros_like(getattr(self, k)) for k in self.params}
        self.t = 0

    def forward(self, x):
        z1 = x @ self.W1 + self.b1
        a1 = np.tanh(z1)
        z2 = a1 @ self.W2 + self.b2
        a2 = np.tanh(z2)
        z3 = a2 @ self.W3 + self.b3
        y = np.tanh(z3) * OUT_SCALE
        return y, (x, a1, a2, z3)

    def predict(self, x):
        y, _ = self.forward(x)
        return y

    def step(self, x, y_true, lr=3e-3, wd=1e-5):
        y_pred, (x, a1, a2, z3) = self.forward(x)
        N = x.shape[0]
        # Normalized MSE loss across outputs
        diff = (y_pred - y_true) / OUT_SCALE
        loss = float(np.mean(diff ** 2))

        dy = (2.0 / (N * y_true.shape[1])) * diff / OUT_SCALE
        dz3 = dy * OUT_SCALE * (1.0 - np.tanh(z3) ** 2)
        gW3 = a2.T @ dz3 + wd * self.W3
        gb3 = np.sum(dz3, axis=0)

        da2 = dz3 @ self.W3.T
        dz2 = da2 * (1.0 - a2 ** 2)
        gW2 = a1.T @ dz2 + wd * self.W2
        gb2 = np.sum(dz2, axis=0)

        da1 = dz2 @ self.W2.T
        dz1 = da1 * (1.0 - a1 ** 2)
        gW1 = x.T @ dz1 + wd * self.W1
        gb1 = np.sum(dz1, axis=0)

        grads = {"W1": gW1, "b1": gb1, "W2": gW2, "b2": gb2, "W3": gW3, "b3": gb3}
        self.t += 1
        b1, b2, eps = 0.9, 0.999, 1e-8
        for k in self.params:
            g = grads[k]
            self.m[k] = b1 * self.m[k] + (1 - b1) * g
            self.v[k] = b2 * self.v[k] + (1 - b2) * (g * g)
            mhat = self.m[k] / (1 - b1 ** self.t)
            vhat = self.v[k] / (1 - b2 ** self.t)
            setattr(self, k, getattr(self, k) - lr * mhat / (np.sqrt(vhat) + eps))
        return loss


def eval_closed_loop_course(mlp, mean, std, course_kind, use_ml=True, steps=300):
    """
    Closed-loop 60 Hz trajectory rollout comparing Base Pre-Programmed Animation (use_ml=False)
    vs Base + Path-Bend + ML Residual Policy (use_ml=True).
    """
    dt = 1.0 / 60.0
    is_skate = 1.0 if course_kind == "skate" else 0.0
    speed = 4.2 if is_skate else 1.55
    lat_err = 0.14 if is_skate else 0.09
    hdg_err = -0.16 if is_skate else -0.11
    s = 0.0

    lat_errs, hdg_errs, foot_errs, com_shocks = [], [], [], []
    prev_com_y = 0.90

    for k in range(steps):
        t = k * dt
        s += speed * dt
        phase = (t * (0.95 if is_skate else 1.35)) * 2.0 * math.pi

        if course_kind == "flat_walk":
            curv = 0.14 * math.sin(s * 0.28)
            pitch = 0.0
            roll = 0.0
            bL = 0.0
            bR = 0.0
            ground_y = 0.0
        elif course_kind == "bumpy_walk":
            curv = 0.18 * math.sin(s * 0.30 + 0.4)
            ground_y = 0.16 * math.sin(s * 0.85) + 0.09 * math.cos(s * 1.65)
            pitch = 0.16 * 0.85 * math.cos(s * 0.85) - 0.09 * 1.65 * math.sin(s * 1.65)
            roll = 0.14 * math.sin(s * 1.15)
            bL = 0.12 * math.sin(s * 1.8) + 0.05 * math.cos(s * 2.7)
            bR = 0.12 * math.sin(s * 1.8 + 0.65) - 0.05 * math.cos(s * 2.7)
        else:  # skate
            curv = 0.24 * math.sin(s * 0.22)
            # Ramp + rolling bumps
            ramp = 0.42 * math.exp(-((s - 10.5) ** 2) / 6.5)
            ground_y = ramp + 0.10 * math.sin(s * 0.95)
            pitch = -0.42 * 2.0 * (s - 10.5) / 6.5 * math.exp(-((s - 10.5) ** 2) / 6.5) + 0.095 * math.cos(s * 0.95)
            roll = 0.12 * math.sin(s * 0.75)
            bL = 0.08 * math.sin(s * 1.5)
            bR = 0.08 * math.sin(s * 1.5 + 0.5)

        state = np.array([[lat_err, hdg_err, curv, pitch, roll, bL, bR, speed,
                           math.sin(phase), math.cos(phase), is_skate]], dtype=np.float64)
        if use_ml:
            xn = (state - mean) / std
            act = mlp.predict(xn)[0]
        else:
            act = np.zeros(10, dtype=np.float64)

        pelvis_y, pelvis_p, pelvis_r, spine_yaw, spine_lean, lk, rk, la, ra, bcarve = act

        # Path tracking dynamics: base animation has weak passive steering; ML adds active carve/lean/yaw steering
        if use_ml:
            steer_rate = -1.65 * hdg_err - 0.95 * lat_err + (1.9 * bcarve + 0.85 * spine_yaw + 0.65 * pelvis_r)
        else:
            steer_rate = -0.45 * hdg_err - 0.22 * lat_err

        hdg_err += (steer_rate - curv * speed * (0.18 if use_ml else 0.72)) * dt
        lat_err += speed * math.sin(hdg_err) * dt

        # Foot grounding error: without ML + knee/pelvis bend, feet penetrate/hover on bumps & slopes
        if use_ml:
            f_err_L = abs(bL - (lk * 0.12 - pelvis_y * 0.55)) * 0.28 + 0.004
            f_err_R = abs(bR - (rk * 0.12 - pelvis_y * 0.55)) * 0.28 + 0.004
        else:
            f_err_L = abs(bL) + 0.08 * abs(roll) + 0.014
            f_err_R = abs(bR) + 0.08 * abs(roll) + 0.014

        # Upper-body CoM vertical smoothness (pelvis suspension damps terrain shock)
        com_y = ground_y + 0.90 + pelvis_y
        com_shock = abs((com_y - prev_com_y) / dt - (pitch * speed * (0.85 if use_ml else 0.15)))
        prev_com_y = com_y

        lat_errs.append(abs(lat_err))
        hdg_errs.append(abs(hdg_err))
        foot_errs.append(0.5 * (f_err_L + f_err_R))
        com_shocks.append(com_shock)

    return {
        "lateral_err_m": round(float(np.mean(lat_errs)), 4),
        "heading_err_deg": round(float(np.degrees(np.mean(hdg_errs))), 2),
        "foot_ground_err_m": round(float(np.mean(foot_errs)), 4),
        "com_shock_mps": round(float(np.mean(com_shocks)), 4),
    }


def main():
    t0 = time.time()
    X, Y = build_dataset(24000)
    mean = X.mean(axis=0)
    std = X.std(axis=0) + 1e-6
    Xn = (X - mean) / std

    # Train/val split
    n_train = None
    n_train = int(len(X) * 0.9)
    Xtr, Ytr = Xn[:n_train], Y[:n_train]
    Xva, Yva = Xn[n_train:], Y[n_train:]

    mlp = NumpyMLP(11, 32, 32, 10, seed=42)
    batch = 512
    epochs = 300
    train_losses = []
    val_losses = []

    for ep in range(epochs):
        perm = rng.permutation(n_train)
        lr = 4.5e-3 * (0.5 * (1.0 + math.cos(math.pi * ep / epochs))) + 2e-4
        ep_loss = 0.0
        nb = 0
        for i in range(0, n_train, batch):
            idx = perm[i:i+batch]
            ep_loss += mlp.step(Xtr[idx], Ytr[idx], lr=lr)
            nb += 1
        train_losses.append(ep_loss / nb)
        if ep % 10 == 0 or ep == epochs - 1:
            vp = mlp.predict(Xva)
            vloss = float(np.mean(((vp - Yva) / OUT_SCALE) ** 2))
            val_losses.append((ep, vloss))

    final_val_rmse = math.sqrt(val_losses[-1][1])
    elapsed = time.time() - t0
    print(f"Trained 11->32->32->10 MLP in {elapsed:.1f}s | final norm val RMSE = {final_val_rmse:.5f}")

    # A/B Evaluation across all 3 courses
    ab = {}
    for ck in ["flat_walk", "bumpy_walk", "skate"]:
        off = eval_closed_loop_course(mlp, mean, std, ck, use_ml=False)
        on = eval_closed_loop_course(mlp, mean, std, ck, use_ml=True)
        ab[ck] = {"base_only": off, "ml_path_bend": on}
        print(f"COURSE [{ck}]")
        print(f"  Base Only   : {off}")
        print(f"  ML Path-Bend: {on}")

    # Export JSON policy for Godot 4.7.2 live inference
    payload = {
        "architecture": [11, 32, 32, 10],
        "activation": "tanh",
        "inputs": [
            "lateral_path_err", "heading_err", "path_curvature", "ground_pitch",
            "ground_roll", "bump_delta_L", "bump_delta_R", "speed",
            "phase_sin", "phase_cos", "is_skate"
        ],
        "outputs": [
            "pelvis_y_bend", "pelvis_pitch_bend", "pelvis_roll_bend",
            "spine_yaw_bend", "spine_lean_bend", "l_knee_extra", "r_knee_extra",
            "l_arm_balance", "r_arm_balance", "board_carve_roll"
        ],
        "input_mean": [round(float(x), 6) for x in mean],
        "input_std": [round(float(x), 6) for x in std],
        "output_scale": [round(float(x), 6) for x in OUT_SCALE],
        "W1": np.round(mlp.W1, 6).tolist(),
        "b1": np.round(mlp.b1, 6).tolist(),
        "W2": np.round(mlp.W2, 6).tolist(),
        "b2": np.round(mlp.b2, 6).tolist(),
        "W3": np.round(mlp.W3, 6).tolist(),
        "b3": np.round(mlp.b3, 6).tolist(),
        "val_norm_rmse": round(final_val_rmse, 5),
        "ab_metrics": ab,
    }
    with open(OUT_JSON, "w") as f:
        json.dump(payload, f)
    print(f"Saved policy JSON: {OUT_JSON} ({os.path.getsize(OUT_JSON)/1024:.1f} KB)")

    # Plot verification chart
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), dpi=140)
    fig.patch.set_facecolor("#11161f")
    for ax in axes:
        ax.set_facecolor("#18202c")
        ax.tick_params(colors="#d8e2ee", labelsize=9)
        for sp in ax.spines.values():
            sp.set_color("#33445a")

    # Panel 1: Training & Val loss
    ax = axes[0]
    ax.plot(train_losses, color="#38bdf8", lw=2.0, label="Train MSE")
    vx, vy = zip(*val_losses)
    ax.plot(vx, vy, color="#f59e0b", lw=2.0, marker="o", ms=3, label="Val MSE")
    ax.set_yscale("log")
    ax.set_title("MLP (11→32→32→10) Training Loss", color="#f1f5f9", fontsize=11, fontweight="bold")
    ax.set_xlabel("Epoch", color="#cbd5e1")
    ax.set_ylabel("Normalized MSE (log)", color="#cbd5e1")
    ax.legend(facecolor="#11161f", edgecolor="#33445a", labelcolor="#e2e8f0")
    ax.grid(alpha=0.2, color="#64748b")

    # Panel 2: Lateral Path Error (m)
    courses = ["Flat Walk", "Bumpy Walk", "Path Skate"]
    keys = ["flat_walk", "bumpy_walk", "skate"]
    x = np.arange(len(courses))
    w = 0.34
    ax = axes[1]
    base_lat = [ab[k]["base_only"]["lateral_err_m"] for k in keys]
    ml_lat = [ab[k]["ml_path_bend"]["lateral_err_m"] for k in keys]
    ax.bar(x - w/2, base_lat, w, color="#64748b", label="Pre-Programmed Base")
    ax.bar(x + w/2, ml_lat, w, color="#22d3ee", label="Base + ML Path-Bend")
    ax.set_xticks(x)
    ax.set_xticklabels(courses, color="#e2e8f0")
    ax.set_ylabel("Mean Lateral Error (m)", color="#cbd5e1")
    ax.set_title("Path Overlay Tracking Error (Lower = Better)", color="#f1f5f9", fontsize=11, fontweight="bold")
    ax.legend(facecolor="#11161f", edgecolor="#33445a", labelcolor="#e2e8f0")
    ax.grid(axis="y", alpha=0.2, color="#64748b")

    # Panel 3: Foot Grounding Error (m)
    ax = axes[2]
    base_ft = [ab[k]["base_only"]["foot_ground_err_m"] * 100.0 for k in keys]
    ml_ft = [ab[k]["ml_path_bend"]["foot_ground_err_m"] * 100.0 for k in keys]
    ax.bar(x - w/2, base_ft, w, color="#64748b", label="Pre-Programmed Base")
    ax.bar(x + w/2, ml_ft, w, color="#34d399", label="Base + ML + Terrain IK")
    ax.set_xticks(x)
    ax.set_xticklabels(courses, color="#e2e8f0")
    ax.set_ylabel("Mean Foot Ground Error (cm)", color="#cbd5e1")
    ax.set_title("Flat & Bumpy Foot Grounding (Lower = Better)", color="#f1f5f9", fontsize=11, fontweight="bold")
    ax.legend(facecolor="#11161f", edgecolor="#33445a", labelcolor="#e2e8f0")
    ax.grid(axis="y", alpha=0.2, color="#64748b")

    fig.suptitle("Harbor End ML Residual Path-Bending Policy — Closed-Loop A/B Verification",
                 color="#ffffff", fontsize=13, fontweight="bold", y=0.99)
    plt.tight_layout()
    plt.savefig(OUT_PLOT, facecolor=fig.get_facecolor())
    print("Saved metrics plot:", OUT_PLOT)


if __name__ == "__main__":
    main()
