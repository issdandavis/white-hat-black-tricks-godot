"""Normalized LMS, exactly as in the design doc.

    w <- w + mu * e * x / (eps + ||x||^2),   e = y - y_hat,   y_hat = w^T x
    0 < mu < 2,  eps > 0 small.
"""
from __future__ import annotations


def dot(a, b):
    return sum(p * q for p, q in zip(a, b))


def predict(w, x):
    return dot(w, x)


def nlms_step(w, x, y, mu=0.5, eps=1e-6):
    if not 0 < mu < 2:
        raise ValueError("mu must satisfy 0 < mu < 2")
    if eps <= 0:
        raise ValueError("eps must be > 0")
    e = y - predict(w, x)
    scale = mu * e / (eps + dot(x, x))
    return [wi + scale * xi for wi, xi in zip(w, x)], e


def lms_step(w, x, y, eta):
    """Plain fixed-step LMS (for comparison): converges in the mean only if 0 < eta < 2/lambda_max."""
    e = y - predict(w, x)
    return [wi + eta * e * xi for wi, xi in zip(w, x)], e


def train(w, samples, mu=0.5, eps=1e-6, epochs=1):
    """samples: iterable of (x, y). Returns new weights (input untouched)."""
    w = list(w)
    for _ in range(epochs):
        for x, y in samples:
            w, _e = nlms_step(w, x, y, mu, eps)
    return w
