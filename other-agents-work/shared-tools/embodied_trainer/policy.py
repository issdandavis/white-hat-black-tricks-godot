"""CPG + MLP policy for embodied bodies (MIT, original). Numerically mirrors addon/embodied_body/body_policy.gd.

action = tanh(offset + amp * sin(2 pi f t + phase) + mlp(x)),  x = [clip((obs - mean) / std, +-clip), sin(2 pi f t), cos(2 pi f t)]
The flat parameter vector theta is what the evolution strategy optimises; to_json() writes "embodied-policy/1".
"""
from __future__ import annotations

import json
import math

import numpy as np

FORMAT = "embodied-policy/1"
FREQ_MIN, FREQ_MAX = 0.2, 3.0


class RunningNorm:
    """Running mean / std of observations (Welford over batches). std is floored so binary features stay sane."""

    def __init__(self, dim: int, std_floor: float = 0.05):
        self.n = 0.0
        self.mean = np.zeros(dim)
        self.m2 = np.zeros(dim)
        self.std_floor = std_floor

    def update(self, x: np.ndarray) -> None:
        x = np.asarray(x, dtype=np.float64).reshape(-1, self.mean.size)
        if x.size == 0:
            return
        bn = float(x.shape[0])
        bm = x.mean(0)
        bv = x.var(0)
        tot = self.n + bn
        d = bm - self.mean
        self.mean = self.mean + d * bn / tot
        self.m2 = self.m2 + bv * bn + d * d * self.n * bn / tot
        self.n = tot

    @property
    def std(self) -> np.ndarray:
        if self.n < 2:
            return np.ones_like(self.mean)
        return np.maximum(np.sqrt(self.m2 / self.n), self.std_floor)

    def state(self) -> dict:
        return {"n": self.n, "mean": self.mean.tolist(), "m2": self.m2.tolist(), "std_floor": self.std_floor}

    @classmethod
    def from_state(cls, d: dict) -> "RunningNorm":
        r = cls(len(d["mean"]), d.get("std_floor", 0.05))
        r.n, r.mean, r.m2 = float(d["n"]), np.asarray(d["mean"], float), np.asarray(d["m2"], float)
        return r


class CpgMlpPolicy:
    def __init__(self, obs_dim: int, act_dim: int, hidden=(32,), phase_inputs: bool = True, obs_clip: float = 5.0,
                 base_freq: float = 1.0):
        self.obs_dim, self.act_dim = int(obs_dim), int(act_dim)
        self.hidden = tuple(int(h) for h in hidden)
        self.phase_inputs = bool(phase_inputs)
        self.obs_clip = float(obs_clip)
        self.base_freq = float(base_freq)
        self.in_dim = self.obs_dim + (2 if self.phase_inputs else 0)
        sizes = [self.in_dim, *self.hidden, self.act_dim]
        self.layer_shapes = [(sizes[i + 1], sizes[i]) for i in range(len(sizes) - 1)]
        self.n_mlp = sum(o * i + o for o, i in self.layer_shapes)
        self.n_params = self.n_mlp + 3 * self.act_dim + 1

    # -- parameters ------------------------------------------------------------------------------------------------
    def init_theta(self, rng: np.random.Generator, offset: np.ndarray | None = None, amp: float = 0.2) -> np.ndarray:
        th = np.zeros(self.n_params)
        k = 0
        for li, (o, i) in enumerate(self.layer_shapes):
            last = li == len(self.layer_shapes) - 1
            w = np.zeros((o, i)) if last else rng.normal(0, 1.0 / math.sqrt(i), (o, i))
            th[k:k + o * i] = w.ravel()
            k += o * i + o
        a = self.act_dim
        th[k:k + a] = amp                                   # amp
        th[k + a:k + 2 * a] = rng.uniform(-math.pi, math.pi, a)  # phase
        if offset is not None:
            th[k + 2 * a:k + 3 * a] = np.arctanh(np.clip(offset, -0.95, 0.95))
        th[k + 3 * a] = 0.0                                 # log frequency multiplier
        return th

    def unpack(self, theta: np.ndarray):
        """theta (P,) or (N, P) -> layers [(W (N,o,i), b (N,o))], amp, phase, offset (N, act), freq (N,)."""
        th = np.atleast_2d(np.asarray(theta, dtype=np.float64))
        n = th.shape[0]
        k = 0
        layers = []
        for o, i in self.layer_shapes:
            W = th[:, k:k + o * i].reshape(n, o, i)
            k += o * i
            b = th[:, k:k + o]
            k += o
            layers.append((W, b))
        a = self.act_dim
        amp, phase, offset = th[:, k:k + a], th[:, k + a:k + 2 * a], th[:, k + 2 * a:k + 3 * a]
        freq = np.clip(self.base_freq * np.exp(th[:, k + 3 * a]), FREQ_MIN, FREQ_MAX)
        return layers, amp, phase, offset, freq

    # -- forward ---------------------------------------------------------------------------------------------------
    def act(self, theta: np.ndarray, obs: np.ndarray, t, mean: np.ndarray, std: np.ndarray) -> np.ndarray:
        """Batched forward: theta (N, P) or (P,), obs (N, obs_dim), t scalar or (N,). Returns (N, act_dim)."""
        layers, amp, phase, offset, freq = self.unpack(theta)
        obs = np.atleast_2d(np.asarray(obs, dtype=np.float64))
        n = obs.shape[0]
        if layers[0][0].shape[0] == 1 and n > 1:
            layers = [(np.broadcast_to(W, (n,) + W.shape[1:]), np.broadcast_to(b, (n,) + b.shape[1:])) for W, b in layers]
            amp, phase, offset, freq = [np.broadcast_to(v, (n,) + v.shape[1:]) for v in (amp, phase, offset, freq)]
        t = np.broadcast_to(np.asarray(t, dtype=np.float64), (n,))
        w = 2.0 * math.pi * freq * t
        x = np.clip((obs - mean) * (1.0 / np.maximum(std, 1e-6)), -self.obs_clip, self.obs_clip)
        if self.phase_inputs:
            x = np.concatenate([x, np.sin(w)[:, None], np.cos(w)[:, None]], axis=1)
        for li, (W, b) in enumerate(layers):
            x = np.einsum("noi,ni->no", W, x) + b
            if li < len(layers) - 1:
                x = np.tanh(x)
        return np.tanh(offset + amp * np.sin(w[:, None] + phase) + x)

    # -- io ----------------------------------------------------------------------------------------------------------
    def to_json(self, theta: np.ndarray, mean: np.ndarray, std: np.ndarray, name: str = "", stage: str = "",
                pose: str = "stand", meta: dict | None = None) -> dict:
        layers, amp, phase, offset, freq = self.unpack(theta)
        L = []
        for li, (W, b) in enumerate(layers):
            L.append({"W": W[0].tolist(), "b": b[0].tolist(), "act": "linear" if li == len(layers) - 1 else "tanh"})
        return {"format": FORMAT, "name": name, "stage": stage, "pose": pose, "obs_dim": self.obs_dim, "act_dim": self.act_dim,
                "hidden": list(self.hidden), "phase_inputs": self.phase_inputs, "obs_clip": self.obs_clip,
                "obs_mean": np.asarray(mean, float).tolist(), "obs_std": np.maximum(np.asarray(std, float), 1e-6).tolist(),
                "layers": L, "cpg": {"freq_hz": float(freq[0]), "amp": amp[0].tolist(), "phase": phase[0].tolist(),
                                     "offset": offset[0].tolist()},
                "base_freq": self.base_freq, "theta": np.asarray(theta, float).ravel().tolist(), "meta": meta or {}}

    @classmethod
    def from_json(cls, d: dict):
        """Returns (policy, theta, mean, std). Needs the "theta" field written by to_json."""
        if d.get("format") != FORMAT:
            raise ValueError("unsupported policy format %r" % d.get("format"))
        p = cls(d["obs_dim"], d["act_dim"], d.get("hidden", [32]), d.get("phase_inputs", True), d.get("obs_clip", 5.0),
                d.get("base_freq", 1.0))
        theta = np.asarray(d["theta"], float)
        if theta.size != p.n_params:
            raise ValueError("theta has %d params, policy needs %d" % (theta.size, p.n_params))
        return p, theta, np.asarray(d["obs_mean"], float), np.asarray(d["obs_std"], float)


def load_policy(path: str):
    with open(path) as f:
        return CpgMlpPolicy.from_json(json.load(f))
