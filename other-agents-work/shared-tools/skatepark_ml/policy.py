"""MLPathBender-compatible 11 -> 32 -> 32 -> 10 tanh policy (NumPy) for the skatepark kit.

MIT License (original work for White Hat, Black Tricks).

The JSON schema and inference math mirror Graphy 2's ``ml_path_bender.gd`` exactly:

    x_i  = (in_i - input_mean_i) / input_std_i
    h1_j = tanh(b1_j + sum_i x_i  * W1[i][j])
    h2_j = tanh(b2_j + sum_i h1_i * W2[i][j])
    y_j  = tanh(b3_j + sum_i h2_i * W3[i][j]) * output_scale_j

so any policy exported by :func:`export_policy` loads in ``MLPathBender`` with zero
GDScript changes.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np

INPUT_NAMES = [
    "lateral_path_err", "heading_err", "path_curvature", "ground_pitch", "ground_roll",
    "bump_delta_L", "bump_delta_R", "speed", "phase_sin", "phase_cos", "is_skate",
]
OUTPUT_NAMES = [
    "pelvis_y_bend", "pelvis_pitch_bend", "pelvis_roll_bend", "spine_yaw_bend", "spine_lean_bend",
    "l_knee_extra", "r_knee_extra", "l_arm_balance", "r_arm_balance", "board_carve_roll",
]
OUT_INDEX = {n: i for i, n in enumerate(OUTPUT_NAMES)}
ARCHITECTURE = [11, 32, 32, 10]
# Same residual bounds as Graphy 2's trainer so magnitudes stay inside what the
# controller's per-output multipliers (0.6 pelvis, 0.22 spine, 0.35 knee, 0.28 arm) expect.
OUT_SCALE = np.array([0.16, 0.35, 0.35, 0.55, 0.45, 0.65, 0.65, 0.70, 0.70, 0.42], dtype=np.float64)
REQUIRED_KEYS = ["input_mean", "input_std", "output_scale", "W1", "b1", "W2", "b2", "W3", "b3"]


class NumpyMLP:
    """11 -> 32 -> 32 -> 10 tanh MLP trained with Adam on normalized MSE."""

    def __init__(self, seed: int = 7):
        d_in, h1, h2, d_out = ARCHITECTURE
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

    def forward(self, x: np.ndarray):
        a1 = np.tanh(x @ self.W1 + self.b1)
        a2 = np.tanh(a1 @ self.W2 + self.b2)
        z3 = a2 @ self.W3 + self.b3
        return np.tanh(z3) * OUT_SCALE, (x, a1, a2, z3)

    def predict(self, x: np.ndarray) -> np.ndarray:
        return self.forward(x)[0]

    def step(self, x: np.ndarray, y_true: np.ndarray, lr: float = 3e-3, wd: float = 1e-5) -> float:
        y_pred, (x, a1, a2, z3) = self.forward(x)
        n = x.shape[0]
        diff = (y_pred - y_true) / OUT_SCALE
        loss = float(np.mean(diff ** 2))
        dy = (2.0 / diff.size) * diff / OUT_SCALE
        dz3 = dy * OUT_SCALE * (1.0 - np.tanh(z3) ** 2)
        g = {
            "W3": a2.T @ dz3 + wd * self.W3,
            "b3": dz3.sum(axis=0),
        }
        da2 = dz3 @ self.W3.T
        dz2 = da2 * (1.0 - a2 ** 2)
        g["W2"] = a1.T @ dz2 + wd * self.W2
        g["b2"] = dz2.sum(axis=0)
        da1 = dz2 @ self.W2.T
        dz1 = da1 * (1.0 - a1 ** 2)
        g["W1"] = x.T @ dz1 + wd * self.W1
        g["b1"] = dz1.sum(axis=0)
        self.t += 1
        b1, b2, eps = 0.9, 0.999, 1e-8
        for k in self.params:
            self.m[k] = b1 * self.m[k] + (1 - b1) * g[k]
            self.v[k] = b2 * self.v[k] + (1 - b2) * g[k] ** 2
            mh = self.m[k] / (1 - b1 ** self.t)
            vh = self.v[k] / (1 - b2 ** self.t)
            setattr(self, k, getattr(self, k) - lr * mh / (np.sqrt(vh) + eps))
        return loss


def gdscript_reference_forward(policy: dict[str, Any], inputs) -> dict[str, float]:
    """Scalar re-implementation of ml_path_bender.gd::predict (loop order preserved).

    Used by tests and the evaluator so metrics reflect what Godot computes, not a
    vectorised shortcut. Returns zeros when inputs are malformed, like the GDScript
    guard ``inputs.size() != 11``.
    """
    zero = {n: 0.0 for n in OUTPUT_NAMES}
    if len(inputs) != 11:
        return zero
    f = lambda v: float(np.float32(v))  # PackedFloat32Array stores float32
    mean = policy["input_mean"]; std = policy["input_std"]; scale = policy["output_scale"]
    x = [f(f(f(inputs[i]) - f(mean[i])) / f(std[i])) for i in range(11)]
    h1 = []
    for j in range(32):
        acc = f(policy["b1"][j])
        for i in range(11):
            acc = f(acc + f(x[i] * f(policy["W1"][i][j])))
        h1.append(f(math.tanh(acc)))
    h2 = []
    for j in range(32):
        acc = f(policy["b2"][j])
        for i in range(32):
            acc = f(acc + f(h1[i] * f(policy["W2"][i][j])))
        h2.append(f(math.tanh(acc)))
    y = []
    for j in range(10):
        acc = f(policy["b3"][j])
        for i in range(32):
            acc = f(acc + f(h2[i] * f(policy["W3"][i][j])))
        y.append(f(f(math.tanh(acc)) * f(scale[j])))
    return dict(zip(OUTPUT_NAMES, y))


def validate_policy_schema(policy: dict[str, Any]) -> list[str]:
    """Return a list of schema problems (empty == drop-in compatible)."""
    errs: list[str] = []
    for k in REQUIRED_KEYS:
        if k not in policy:
            errs.append(f"missing key {k}")
    if errs:
        return errs
    if list(policy.get("architecture", ARCHITECTURE)) != ARCHITECTURE:
        errs.append("architecture must be [11, 32, 32, 10]")
    if policy.get("activation", "tanh") != "tanh":
        errs.append("activation must be tanh")
    if list(policy.get("inputs", INPUT_NAMES)) != INPUT_NAMES:
        errs.append("input feature names/order differ from MLPathBender contract")
    if list(policy.get("outputs", OUTPUT_NAMES)) != OUTPUT_NAMES:
        errs.append("output names/order differ from MLPathBender contract")
    shapes = {"input_mean": (11,), "input_std": (11,), "output_scale": (10,),
              "b1": (32,), "b2": (32,), "b3": (10,), "W1": (11, 32), "W2": (32, 32), "W3": (32, 10)}
    for k, shp in shapes.items():
        a = np.asarray(policy[k], dtype=np.float64)
        if a.shape != shp:
            errs.append(f"{k} shape {a.shape} != {shp}")
        elif not np.all(np.isfinite(a)):
            errs.append(f"{k} has non-finite values")
    if not errs and np.any(np.asarray(policy["input_std"]) <= 0):
        errs.append("input_std must be > 0")
    return errs


def load_policy(path: str | Path) -> dict[str, Any]:
    p = json.loads(Path(path).read_text(encoding="utf-8"))
    errs = validate_policy_schema(p)
    if errs:
        raise ValueError(f"policy {path} is not MLPathBender-compatible: {errs}")
    return p


class PolicyRunner:
    """Fast batched NumPy inference of an exported policy dict (float64)."""

    def __init__(self, policy: dict[str, Any]):
        self.mean = np.asarray(policy["input_mean"], dtype=np.float64)
        self.std = np.asarray(policy["input_std"], dtype=np.float64)
        self.scale = np.asarray(policy["output_scale"], dtype=np.float64)
        self.W1 = np.asarray(policy["W1"]); self.b1 = np.asarray(policy["b1"])
        self.W2 = np.asarray(policy["W2"]); self.b2 = np.asarray(policy["b2"])
        self.W3 = np.asarray(policy["W3"]); self.b3 = np.asarray(policy["b3"])

    def __call__(self, x: np.ndarray) -> np.ndarray:
        x = np.atleast_2d(np.asarray(x, dtype=np.float64))
        xn = (x - self.mean) / self.std
        h1 = np.tanh(xn @ self.W1 + self.b1)
        h2 = np.tanh(h1 @ self.W2 + self.b2)
        return np.tanh(h2 @ self.W3 + self.b3) * self.scale


def _r(a: np.ndarray, nd: int = 6):
    return np.round(np.asarray(a, dtype=np.float64), nd).tolist()


def export_policy(mlp: NumpyMLP, mean: np.ndarray, std: np.ndarray, path: str | Path,
                  extra: dict[str, Any] | None = None) -> dict[str, Any]:
    """Write the policy in Graphy 2's exact key order/schema."""
    policy: dict[str, Any] = {
        "architecture": ARCHITECTURE,
        "activation": "tanh",
        "inputs": list(INPUT_NAMES),
        "outputs": list(OUTPUT_NAMES),
        "input_mean": _r(mean),
        "input_std": _r(std),
        "output_scale": _r(OUT_SCALE),
        "W1": _r(mlp.W1), "b1": _r(mlp.b1),
        "W2": _r(mlp.W2), "b2": _r(mlp.b2),
        "W3": _r(mlp.W3), "b3": _r(mlp.b3),
    }
    if extra:
        policy.update(extra)
    errs = validate_policy_schema(policy)
    if errs:
        raise ValueError(errs)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(policy, separators=(",", ":")), encoding="utf-8")
    return policy
