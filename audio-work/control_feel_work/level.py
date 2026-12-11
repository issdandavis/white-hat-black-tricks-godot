import numpy as np
from scipy.signal import resample_poly
from loud import ungated, mom_max
def true_peak(x):
    if x.ndim == 1: x = np.stack([x, x], 1)
    y = resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.abs(y).max() + 1e-12)
def level(x, target_lufs, ceil_tp=-1.5, max_clip_db=1.5):
    """Level to target ungated K-weighted loudness; limit true peak to ceil_tp with gentle tanh soft-clip
    if the required reduction is small (<= makeup_limit_db of overshoot before clipping)."""
    g = target_lufs - ungated(x)
    tp0 = true_peak(x)
    clipped = 0.0
    if g + tp0 > ceil_tp + max_clip_db:          # limit how hard we push into the soft clipper
        g = ceil_tp + max_clip_db - tp0
    y = x * 10 ** (g / 20)
    tp = true_peak(y)
    if tp > ceil_tp:
        over = tp - ceil_tp
        # soft clip: scale so that tanh knee starts at ceil-6 dB
        thr = 10 ** ((ceil_tp - 6) / 20); c = 10 ** (ceil_tp / 20)
        a = np.abs(y)
        m = a > thr
        y2 = y.copy()
        y2[m] = np.sign(y[m]) * (thr + (c - thr) * np.tanh((a[m] - thr) / (c - thr)))
        y = y2
        clipped = over
        # re-check and hard safety
        tp = true_peak(y)
        if tp > ceil_tp:
            y = y * 10 ** ((ceil_tp - tp) / 20)
    return y, clipped
