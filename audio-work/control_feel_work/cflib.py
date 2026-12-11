"""Helpers for the control-feel pack: load CC0 sources (Freesound previews, Kenney zips), slice, filter, resample, fades."""
import io, os, subprocess, zipfile
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, resample_poly

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
FS = os.path.join(HERE, "..", "third_party", "freesound_cc0")
KZ = os.path.join(HERE, "..", "third_party", "kenney")
KPACKS = {"impact": "kenney-impact-sounds.zip", "rpg": "kenney-rpg-audio.zip", "casino": "kenney-casino-audio.zip",
          "interface": "kenney-interface-sounds.zip", "ui": "kenney-ui-audio.zip"}
_cache = {}

def _decode(data_or_path, is_bytes=False):
    cmd = ["ffmpeg", "-v", "error", "-i", "pipe:0" if is_bytes else data_or_path, "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"]
    out = subprocess.run(cmd, input=data_or_path if is_bytes else None, capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).astype(np.float64).copy()

def fs(fid):
    key = ("fs", fid)
    if key not in _cache:
        _cache[key] = _decode(os.path.join(FS, f"fs{fid}.mp3"))
    return _cache[key]

def kenney(pack, name):
    key = ("k", pack, name)
    if key not in _cache:
        z = zipfile.ZipFile(os.path.join(KZ, KPACKS[pack]))
        path = [n for n in z.namelist() if n.endswith("/" + name + ".ogg") or n == name + ".ogg"][0]
        _cache[key] = _decode(z.read(path), True)
    return _cache[key]

def db(x): return 20 * np.log10(np.abs(x) + 1e-12)

def slice_(x, a, b=None):
    return x[int(round(a * SR)): (int(round(b * SR)) if b is not None else None)].copy()

def hp(x, fc, order=2):
    return sosfiltfilt(butter(order, fc, "highpass", fs=SR, output="sos"), x)

def lp(x, fc, order=2):
    return sosfiltfilt(butter(order, fc, "lowpass", fs=SR, output="sos"), x)

def speed(x, rate):
    """resample playback: rate>1 = faster and higher pitch"""
    if abs(rate - 1) < 1e-6: return x.copy()
    n = int(round(len(x) / rate))
    # band-limit before downsampling in time (i.e. rate<1 stretches) is not needed; for rate>1 apply mild lp
    if rate > 1:
        x = lp(x, SR / 2 / rate * 0.95, 4)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)

def env_db(x, ms=2.0):
    w = max(1, int(ms / 1000 * SR))
    n = len(x) // w
    e = np.array([np.sqrt(np.mean(x[i * w:(i + 1) * w] ** 2)) for i in range(n)])
    return 20 * np.log10(e / (e.max() + 1e-12) + 1e-9), w

def trim(x, head_db=-45, tail_db=-45, pre_ms=1.0, tail_ms=10.0):
    e, w = env_db(x, 1.0)
    idx = np.where(e > head_db)[0]
    if len(idx) == 0: return x
    s = max(0, idx[0] * w - int(pre_ms / 1000 * SR))
    t = np.where(e > tail_db)[0][-1]
    end = min(len(x), (t + 1) * w + int(tail_ms / 1000 * SR))
    return x[s:end].copy()

def fades(x, fin=0.001, fout=0.02):
    x = x.copy()
    a = min(int(fin * SR), len(x) // 4); b = min(int(fout * SR), len(x) // 2)
    if a > 0: x[:a] *= 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, a))
    if b > 0: x[-b:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return x

def peak_norm(x, peak_db=-3.0):
    return x / (np.abs(x).max() + 1e-12) * 10 ** (peak_db / 20)

def mix(parts, tail=0.0):
    """parts: list of (start_s, signal, gain)"""
    n = max(int(s * SR) + len(p) for s, p, g in parts) + int(tail * SR)
    out = np.zeros(n)
    for s, p, g in parts:
        i = int(s * SR); out[i:i + len(p)] += p * g
    return out

def stereo(x):
    return np.stack([x, x], 1) if x.ndim == 1 else x
