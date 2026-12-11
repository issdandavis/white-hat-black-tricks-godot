import numpy as np, soundfile as sf, pyloudnorm as pyln, subprocess
_m = {}
def kw(x, sr=44100):
    m = _m.setdefault(sr, pyln.Meter(sr)); y = np.array(x, dtype=float)
    if y.ndim == 1: y = np.stack([y, y], 1)
    for f in m._filters.values(): y = f.apply_filter(y)
    return y
def mom_max(x, sr=44100):
    """max 400 ms momentary loudness (LUFS); files shorter than 400 ms are zero-padded (so short SFX read lower)"""
    y = kw(x, sr); p = np.mean(y ** 2, axis=1); w = int(0.4 * sr)
    if len(p) < w: p = np.concatenate([p, np.zeros(w - len(p))])
    c = np.concatenate([[0], np.cumsum(p)]); s = (c[w:] - c[:-w]) / w
    return -0.691 + 10 * np.log10(s.max() + 1e-15)
def gated(x, sr=44100):
    m = _m.setdefault(sr, pyln.Meter(sr))
    y = np.array(x, dtype=float)
    if y.ndim == 1: y = np.stack([y, y], 1)
    pad = np.concatenate([y, np.zeros((max(0, int(0.45 * sr) - len(y) + 1), 2))])
    return m.integrated_loudness(pad)

def ungated(x, sr=44100):
    """K-weighted mean-square loudness over the file's own length (no padding, no gating).
    For SFX shorter than 400 ms this is the loudness of the event itself."""
    y = kw(x, sr)
    return -0.691 + 10 * np.log10(np.mean(np.mean(y ** 2, axis=1)) + 1e-15)
