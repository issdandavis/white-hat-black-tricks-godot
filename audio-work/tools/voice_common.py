"""Shared helpers for the voice tools (make_voices.py, make_crowd.py, make_spoken.py)."""
import os
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy.signal import resample_poly
from synthlib import SR, limiter, write_ogg

A = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MODEL_DIR = os.path.join(A, "third_party", "kokoro-onnx")
SCRATCH = os.environ.get("VOICE_SCRATCH", "/workspace/voice-scratch")
os.makedirs(SCRATCH, exist_ok=True)


def measure_lufs(x):
    """Loudness of a mono/stereo clip. Clips under 0.5 s are looped (not padded with silence) so the meter can read them."""
    y = x if x.ndim == 2 else np.stack([x, x], 1)
    if len(y) < int(1.0 * SR):
        reps = int(np.ceil(1.0 * SR / len(y)))
        y = np.tile(y, (reps, 1))
    return pyln.Meter(SR).integrated_loudness(y)


def to_stereo44(x24, sr_in=24000):
    if sr_in != SR:
        g = np.gcd(sr_in, SR)
        x24 = resample_poly(x24, SR // g, sr_in // g)
    return np.stack([x24, x24], 1)


def level_clip(x, target=-18.0, ceiling_db=-1.5):
    """Set integrated loudness to target (looped-meter for tiny clips), then catch peaks with a limiter."""
    cur = measure_lufs(x)
    y = x * 10 ** ((target - cur) / 20)
    pk = np.max(np.abs(y))
    if pk > 10 ** (ceiling_db / 20):
        y = limiter(y, ceiling_db, lookahead_ms=3.0, release_ms=40.0)
    return y


def fade_edges(x, fin=0.004, fout=0.012):
    x = x.copy()
    a, b = int(fin * SR), int(fout * SR)
    x[:a] *= np.linspace(0, 1, a)[:, None]
    x[-b:] *= np.linspace(1, 0, b)[:, None]
    return x
