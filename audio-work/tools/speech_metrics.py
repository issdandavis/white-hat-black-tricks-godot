"""Objective 'does it behave like speech?' metrics: syllable rate, voiced fraction, f0 range, pitch jumps per second,
and join steps (single-sample jumps). Usage: python3 speech_metrics.py file...  (prints one row each + group means)"""
import sys, glob, numpy as np, soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import find_peaks, resample_poly

def mono(p):
    x, sr = sf.read(p); x = x.mean(1) if x.ndim == 2 else x
    return x, sr

def f0_track(x, sr, hop=0.010, win=0.046):
    h, w = int(hop * sr), int(win * sr)
    lo, hi = int(sr / 400), int(sr / 70)
    f = []
    for i in range(0, len(x) - w, h):
        s = x[i:i + w] * np.hanning(w)
        if np.sqrt(np.mean(s ** 2)) < 0.01:
            f.append(np.nan); continue
        c = np.correlate(s, s, "full")[w - 1:]
        k = np.argmax(c[lo:hi]) + lo
        f.append(sr / k if c[k] > 0.45 * c[0] else np.nan)
    return np.array(f)

def metrics(p):
    x, sr = mono(p)
    f = f0_track(x, sr)
    v = ~np.isnan(f)
    st = 12 * np.log2(f[v] / np.nanmedian(f)) if v.sum() > 5 else np.array([0.0])
    # pitch jumps: adjacent voiced frames (10 ms apart) differing by > 3.5 semitones
    jumps = 0
    for i in range(1, len(f)):
        if v[i] and v[i - 1] and abs(12 * np.log2(f[i] / f[i - 1])) > 3.5:
            jumps += 1
    # syllable rate: peaks of 25 ms-smoothed envelope in dB, prominence 5 dB
    env = np.sqrt(np.maximum(uniform_filter1d(x ** 2, int(0.025 * sr)), 0))
    e = 20 * np.log10(env + 1e-6)
    thr = np.percentile(e, 95) - 30
    pk, _ = find_peaks(e, prominence=5.0, distance=int(0.09 * sr), height=thr)
    active = (e > thr).sum() / sr
    # joins: single-sample steps relative to local sample-diff scale
    d = np.abs(np.diff(x))
    loc = uniform_filter1d(d, int(0.004 * sr)) + 1e-5
    steps = int(((d / loc) > 25).sum())
    return dict(dur=len(x) / sr, syl=len(pk) / max(active, 0.2), voiced=v.mean(), f0=float(np.nanmedian(f)) if v.any() else 0,
                span=float(np.percentile(st, 90) - np.percentile(st, 10)), jumps=jumps / (len(x) / sr), steps=steps)

if __name__ == "__main__":
    rows = []
    for p in sys.argv[1:]:
        m = metrics(p); rows.append(m)
        print(f"{p.split('audio-work/')[-1]:50s} {m['dur']:5.2f}s syl/s {m['syl']:4.1f} voiced {m['voiced']:.2f} f0 {m['f0']:5.0f} span {m['span']:4.1f}st jumps/s {m['jumps']:4.1f} steps {m['steps']:3d}")
    if len(rows) > 1:
        print("MEAN: " + " ".join(f"{k} {np.mean([r[k] for r in rows]):.2f}" for k in rows[0]))
