"""OpenAI-style evolution strategy (Salimans et al. 2017) with antithetic sampling, centred ranks, Adam and weight
decay. numpy only (MIT, original)."""
from __future__ import annotations

import numpy as np


def centered_ranks(x: np.ndarray) -> np.ndarray:
    """Map values to ranks scaled into [-0.5, 0.5] (ties get distinct ranks in a stable order)."""
    x = np.asarray(x, dtype=np.float64).ravel()
    r = np.empty(x.size)
    r[np.argsort(x, kind="stable")] = np.arange(x.size)
    return r / max(x.size - 1, 1) - 0.5


class Adam:
    def __init__(self, n: int, lr: float = 0.02, b1: float = 0.9, b2: float = 0.999, eps: float = 1e-8):
        self.lr, self.b1, self.b2, self.eps = lr, b1, b2, eps
        self.m = np.zeros(n)
        self.v = np.zeros(n)
        self.t = 0

    def step(self, g: np.ndarray) -> np.ndarray:
        """Returns the update to ADD (ascent on g)."""
        self.t += 1
        self.m = self.b1 * self.m + (1 - self.b1) * g
        self.v = self.b2 * self.v + (1 - self.b2) * g * g
        mh = self.m / (1 - self.b1 ** self.t)
        vh = self.v / (1 - self.b2 ** self.t)
        return self.lr * mh / (np.sqrt(vh) + self.eps)


class OpenAIES:
    """theta' = theta + Adam(grad), grad = sum_i (r(theta + s e_i) - r(theta - s e_i)) e_i / (2 n s) on centred ranks."""

    def __init__(self, theta0: np.ndarray, pairs: int, sigma: float = 0.05, lr: float = 0.02, weight_decay: float = 0.005,
                 seed: int = 0):
        self.theta = np.asarray(theta0, dtype=np.float64).copy()
        self.pairs, self.sigma, self.weight_decay = int(pairs), float(sigma), float(weight_decay)
        self.opt = Adam(self.theta.size, lr)
        self.rng = np.random.default_rng(seed)
        self.gen = 0
        self._eps: np.ndarray | None = None

    def ask(self) -> np.ndarray:
        """Returns (2*pairs, P) candidate parameters: [theta + s e_1.., theta - s e_1..]."""
        self._eps = self.rng.standard_normal((self.pairs, self.theta.size))
        return np.concatenate([self.theta + self.sigma * self._eps, self.theta - self.sigma * self._eps])

    def tell(self, fitness: np.ndarray) -> dict:
        f = np.asarray(fitness, dtype=np.float64).ravel()
        if self._eps is None or f.size != 2 * self.pairs:
            raise ValueError("tell() needs the %d fitness values for the last ask()" % (2 * self.pairs))
        r = centered_ranks(f)
        rp, rn = r[: self.pairs], r[self.pairs:]
        g = ((rp - rn)[:, None] * self._eps).sum(0) / (2 * self.pairs * self.sigma)
        g -= self.weight_decay * self.theta
        step = self.opt.step(g)
        self.theta = self.theta + step
        self.gen += 1
        self._eps = None
        return {"grad_norm": float(np.linalg.norm(g)), "step_norm": float(np.linalg.norm(step)), "f_mean": float(f.mean()),
                "f_max": float(f.max())}

    def state(self) -> dict:
        return {"theta": self.theta, "m": self.opt.m, "v": self.opt.v, "t": self.opt.t, "gen": self.gen,
                "pairs": self.pairs, "sigma": self.sigma, "lr": self.opt.lr, "weight_decay": self.weight_decay,
                "rng": self.rng.bit_generator.state}

    def load_state(self, s: dict) -> None:
        self.theta = np.asarray(s["theta"], float).copy()
        self.opt.m, self.opt.v, self.opt.t = np.asarray(s["m"], float), np.asarray(s["v"], float), int(s["t"])
        self.gen = int(s["gen"])
        self.sigma, self.opt.lr, self.weight_decay = float(s["sigma"]), float(s["lr"]), float(s["weight_decay"])
        self.rng.bit_generator.state = s["rng"]
