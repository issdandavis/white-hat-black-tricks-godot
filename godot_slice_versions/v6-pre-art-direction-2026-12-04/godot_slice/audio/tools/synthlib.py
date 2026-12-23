"""synthlib: small numpy/scipy synth + mixing toolkit used by the White Hat, Black Tricks
audio generators. Everything is procedural (no samples, no licences). 44.1 kHz stereo.

Loop trick: musical loops are written into a *circular* buffer (notes that run past the end
wrap to the start), then effects run on a 3x tiled copy and the middle copy is kept. Reverb
tails, delays and tape wobble therefore wrap seamlessly: the loop point is sample-exact.
"""
import os, subprocess, tempfile
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from scipy.signal import sosfilt, sosfilt_zi, butter, fftconvolve
from scipy.ndimage import maximum_filter1d, uniform_filter1d

SR = 44100
TAU = 2 * np.pi
_rng = np.random.default_rng(1337)


def rng(seed=None):
    return np.random.default_rng(seed) if seed is not None else _rng


def mtof(m):
    return 440.0 * 2.0 ** ((np.asarray(m, dtype=float) - 69.0) / 12.0)


def tarr(n):
    return np.arange(n) / SR


# ---------------------------------------------------------------- envelopes
def adsr(gate, a, d, s, r):
    """Gate length `gate` s, then a release of `r` s. Exponential decay/release."""
    ng, nr = int(gate * SR), int(r * SR)
    n = max(ng + nr, 8)
    t = tarr(n)
    a = max(a, 0.0008)
    dec = s + (1 - s) * np.exp(-(t - a) / max(d / 4.0, 1e-4))
    env = np.where(t < a, t / a, dec)
    if ng > 0:
        last = env[min(ng, n) - 1]
        tr = t[ng:] - gate
        env[ng:] = last * np.exp(-tr / max(r / 5.0, 1e-4))
    k = min(int(0.004 * SR), n)
    env[-k:] *= np.linspace(1, 0, k)
    return env


def perc_env(dur, tc, attack=0.0008):
    n = int(dur * SR)
    t = tarr(n)
    e = np.exp(-t / tc) * np.minimum(t / attack, 1.0)
    k = min(int(0.003 * SR), n)
    e[-k:] *= np.linspace(1, 0, k)
    return e


# ---------------------------------------------------------------- oscillators
def _phase(freq, n):
    f = np.broadcast_to(np.asarray(freq, dtype=float), (n,))
    return np.cumsum(f / SR), f / SR


def sine(freq, n, ph0=0.0):
    p, _ = _phase(freq, n)
    return np.sin(TAU * (p + ph0))


def tri(freq, n):
    p, _ = _phase(freq, n)
    return 2 * np.abs(2 * (p % 1.0) - 1) - 1


def _blep(p, dt):
    out = np.zeros_like(p)
    m = p < dt
    t = p[m] / dt[m]
    out[m] = 2 * t - t * t - 1
    m = p > 1 - dt
    t = (p[m] - 1) / dt[m]
    out[m] = t * t + 2 * t + 1
    return out


def saw(freq, n, ph0=0.0):
    p, dt = _phase(freq, n)
    p = (p + ph0) % 1.0
    return 2 * p - 1 - _blep(p, dt)


def square(freq, n, pw=0.5):
    p, dt = _phase(freq, n)
    p1 = p % 1.0
    p2 = (p + 1 - pw) % 1.0
    s1 = 2 * p1 - 1 - _blep(p1, dt)
    s2 = 2 * p2 - 1 - _blep(p2, dt)
    return (s1 - s2) * 0.5


def noise(n, seed=None):
    return rng(seed).standard_normal(n)


# ---------------------------------------------------------------- filters
def sos_filter(x, kind, fc, order=2, axis=0):
    fc = np.atleast_1d(fc)
    wn = fc / (SR / 2) if len(fc) > 1 else float(fc[0]) / (SR / 2)
    sos = butter(order, wn, btype=kind, output="sos")
    return sosfilt(sos, x, axis=axis)


def lp(x, fc, order=2):
    return sos_filter(x, "lowpass", min(fc, SR * 0.45), order)


def hp(x, fc, order=2):
    return sos_filter(x, "highpass", fc, order)


def bp(x, lo, hi, order=2):
    return sos_filter(x, "bandpass", [lo, min(hi, SR * 0.45)], order)


def _rbj_lp(fc, q):
    fc = float(np.clip(fc, 20, SR * 0.45))
    w = TAU * fc / SR
    al = np.sin(w) / (2 * q)
    c = np.cos(w)
    b0 = (1 - c) / 2
    b1 = 1 - c
    b2 = (1 - c) / 2
    a0 = 1 + al
    return [b0 / a0, b1 / a0, b2 / a0, 1.0, -2 * c / a0, (1 - al) / a0]


def tv_lowpass(x, fc, q=0.8, block=64, stages=1):
    """Resonant low-pass with a per-sample cutoff curve `fc` (applied block-wise)."""
    n = len(x)
    fc = np.broadcast_to(np.asarray(fc, dtype=float), (n,))
    for _ in range(stages):
        y = np.empty(n)
        zi = np.zeros((1, 2))
        for i in range(0, n, block):
            sos = np.array([_rbj_lp(fc[i], q)])
            y[i:i + block], zi = sosfilt(sos, x[i:i + block], zi=zi)
        x = y
    return x


def fft_noise(n, lo, hi, seed=None, slope=0.0):
    """Perfectly periodic (circular) band-limited noise of exactly n samples.
    slope: spectral tilt in dB/octave (negative = darker)."""
    r = rng(seed)
    spec = r.standard_normal(n // 2 + 1) + 1j * r.standard_normal(n // 2 + 1)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.ones_like(f)
    g[f < lo] = 0
    g[f > hi] = 0
    if slope:
        g *= (np.maximum(f, 1.0) / 1000.0) ** (slope / 6.02)
    # soft edges
    g = uniform_filter1d(g, 9)
    spec *= g
    x = np.fft.irfft(spec, n)
    return x / (np.std(x) + 1e-12)


# ---------------------------------------------------------------- stereo helpers
def pan(mono, p=0.0):
    """Equal-power pan, p in [-1, 1]. Returns (n,2)."""
    a = (p + 1) * np.pi / 4
    return np.stack([mono * np.cos(a), mono * np.sin(a)], axis=1)


def to_stereo(x):
    return np.stack([x, x], axis=1) if x.ndim == 1 else x


def haas(mono, ms=11.0, p=0.0):
    d = int(ms / 1000 * SR)
    r = np.concatenate([np.zeros(d), mono])[: len(mono)]
    return pan(mono, p) * 0.0 + np.stack([mono, r], axis=1)


def chorus(mono, depth_ms=3.0, rate=0.35, base_ms=14.0, ph=0.0):
    n = len(mono)
    t = tarr(n)
    d = (base_ms + depth_ms * np.sin(TAU * rate * t + ph)) / 1000 * SR
    idx = np.arange(n) - d
    return np.interp(idx, np.arange(n), mono, left=0.0)


def widen(mono, rate=0.3, depth=2.5):
    """Mono -> stereo with two opposite-phase chorus voices."""
    return np.stack([0.6 * mono + 0.6 * chorus(mono, depth, rate, 12, 0.0),
                     0.6 * mono + 0.6 * chorus(mono, depth, rate * 1.1, 16, np.pi)], axis=1)


# ---------------------------------------------------------------- effects
def make_ir(decay=2.0, predelay=0.015, damp=5000.0, seed=11, early=True):
    n = int((decay * 1.5 + predelay) * SR)
    t = tarr(n)
    r = np.random.default_rng(seed)
    ir = np.zeros((n, 2))
    for ch in range(2):
        x = r.standard_normal(n)
        env = np.exp(-6.9 * t / decay)
        x = x * env
        # darker tail over time: blend dry-ish noise with a low-passed copy
        xl = lp(x, damp, 2)
        xd = lp(x, damp * 0.35, 2)
        w = np.clip(t / decay, 0, 1)
        x = xl * (1 - w) + xd * w
        k = int(predelay * SR)
        x[:k] = 0
        x[k:k + int(0.004 * SR)] *= np.linspace(0, 1, int(0.004 * SR))
        ir[:, ch] = x
    ir /= np.sqrt(np.sum(ir ** 2) / 2) + 1e-12
    return ir


def reverb(x, decay=2.0, predelay=0.015, damp=5000.0, seed=11):
    x = to_stereo(x)
    ir = make_ir(decay, predelay, damp, seed)
    out = np.empty_like(x)
    for ch in range(2):
        # cross-feed so both channels get a bit of both IRs (wider, smoother)
        a = fftconvolve(x[:, ch], ir[:, ch])[: len(x)]
        b = fftconvolve(x[:, ch], ir[:, 1 - ch])[: len(x)]
        out[:, ch] = a * 0.8 + b * 0.2
    return out * 0.12   # IR is energy normalised: scale so send level ~ 1 is sensible


def delay_pp(x, time_s, fb=0.4, taps=8, damp=3500.0, pingpong=True):
    """Feedback delay via explicit taps (no recursion), optionally ping-pong."""
    x = to_stereo(x)
    mono = x.mean(axis=1)
    mono = hp(mono, 150)
    out = np.zeros_like(x)
    cur = mono
    d = int(time_s * SR)
    for k in range(1, taps + 1):
        cur = lp(np.concatenate([np.zeros(d), cur])[: len(x)], damp, 1) * fb
        ch = (k % 2) if pingpong else 0
        out[:, ch] += cur
        if not pingpong:
            out[:, 1] += cur
    return out


def sat(x, drive=1.5):
    return np.tanh(x * drive) / np.tanh(drive)


def tape_wobble(x, cycles_slow=2, cycles_fast=11, depth_ms=0.9):
    """Periodic pitch wobble. Cycle counts are per *loop* (one tile), so it is seamless."""
    n3 = len(x)
    L = n3 // 3
    t = np.arange(n3)
    d = depth_ms / 1000 * SR * (0.7 * np.sin(TAU * cycles_slow * t / L)
                                + 0.3 * np.sin(TAU * cycles_fast * t / L + 1.3))
    idx = t + d
    if x.ndim == 1:
        return np.interp(idx, t, x)
    return np.stack([np.interp(idx, t, x[:, c]) for c in range(x.shape[1])], axis=1)


def duck_curve(L, times_s, depth=0.5, release=0.18):
    """Circular sidechain-ish gain curve, 1.0 normally, dips at each time."""
    g = np.ones(L)
    n = int(release * 5 * SR)
    t = tarr(n)
    shape = 1 - depth * np.exp(-t / release)
    shape[:int(0.004 * SR)] = np.linspace(1, shape[int(0.004 * SR)], int(0.004 * SR))
    for ts in times_s:
        s = int(round(ts * SR)) % L
        idx = (s + np.arange(n)) % L
        g[idx] = np.minimum(g[idx], shape)
    return g


# ---------------------------------------------------------------- drums
def kick(dur=0.45, f0=125, f1=46, tc=0.11, body=0.3, click=0.25, gain=1.0):
    n = int(dur * SR)
    t = tarr(n)
    f = f1 + (f0 - f1) * np.exp(-t / 0.028)
    ph = np.cumsum(TAU * f / SR)
    y = np.sin(ph) * np.exp(-t / body) 
    y += click * hp(noise(n, 5), 1500) * np.exp(-t / 0.004)
    y *= np.minimum(t / 0.001, 1)
    return sat(y, 1.4) * gain


def snare(dur=0.32, tone=190, noise_tc=0.09, gain=1.0, bright=6500, seed=7):
    n = int(dur * SR)
    t = tarr(n)
    nz = bp(noise(n, seed), 1400, bright, 2) * np.exp(-t / noise_tc)
    tn = np.sin(TAU * (tone + 60 * np.exp(-t / 0.02)) * t) * np.exp(-t / 0.06)
    return sat(0.9 * nz + 0.55 * tn, 1.3) * gain


def hat(dur=0.07, tc=0.018, gain=1.0, seed=3, lo=7000):
    n = int(dur * SR)
    t = tarr(n)
    x = hp(noise(n, seed), lo, 2) * np.exp(-t / tc)
    return x * gain


def clap(gain=1.0, seed=4):
    n = int(0.3 * SR)
    t = tarr(n)
    nz = bp(noise(n, seed), 900, 3800, 2)
    e = np.zeros(n)
    for o in (0.0, 0.011, 0.023):
        k = int(o * SR)
        e[k:] += np.exp(-(t[: n - k]) / 0.006)
    e += 0.7 * np.exp(-t / 0.09)
    return nz * e * gain * 0.5


def rim(gain=1.0):
    n = int(0.08 * SR)
    t = tarr(n)
    y = np.sin(TAU * 1700 * t) * np.exp(-t / 0.006) + 0.6 * np.sin(TAU * 850 * t) * np.exp(-t / 0.012)
    y += 0.3 * hp(noise(n, 9), 3000) * np.exp(-t / 0.004)
    return y * gain


def bell(f, dur=2.5, tc=0.9, bright=1.0, gain=1.0):
    """Inharmonic FM-ish bell."""
    n = int(dur * SR)
    t = tarr(n)
    idx = 2.2 * bright * np.exp(-t / (tc * 0.5))
    y = np.sin(TAU * f * t + idx * np.sin(TAU * f * 3.5 * t))
    y += 0.4 * np.sin(TAU * f * 2.0 * t) * np.exp(-t / (tc * 0.6))
    y += 0.25 * np.sin(TAU * f * 5.04 * t) * np.exp(-t / (tc * 0.3))
    y *= np.exp(-t / tc) * np.minimum(t / 0.001, 1)
    k = int(0.01 * SR)
    y[-k:] *= np.linspace(1, 0, k)
    return y * gain


# ---------------------------------------------------------------- buffers / loops
class Layer:
    """Circular stereo buffer; add() wraps past the end."""

    def __init__(self, L):
        self.L = L
        self.buf = np.zeros((L, 2))

    def add(self, start_s, sig, p=0.0, gain=1.0):
        """sig mono -> panned by p; sig stereo (n,2) -> added as is."""
        sig = pan(sig, p) if sig.ndim == 1 else sig
        s = int(round(start_s * SR)) % self.L
        n = len(sig)
        i = 0
        while i < n:
            k = min(n - i, self.L - s)
            self.buf[s:s + k] += sig[i:i + k] * gain
            i += k
            s = (s + k) % self.L


def tile3(x):
    return np.concatenate([x, x, x], axis=0)


def mid(x):
    L = len(x) // 3
    return x[L:2 * L]


# ---------------------------------------------------------------- mastering
def lufs(x):
    return pyln.Meter(SR).integrated_loudness(x)


def limiter(x, ceiling_db=-1.0, lookahead_ms=4.0, release_ms=60.0, wrap=False):
    ceil = 10 ** (ceiling_db / 20)
    mode = "wrap" if wrap else "nearest"
    peak = np.max(np.abs(x), axis=1)
    la = max(int(lookahead_ms / 1000 * SR), 1)
    pk = maximum_filter1d(peak, 2 * la + 1, mode=mode)
    g = np.minimum(1.0, ceil / np.maximum(pk, 1e-9))
    g = uniform_filter1d(g, 2 * la + 1, mode=mode)  # smooth attack
    # release smoothing: gain can fall fast, rise slowly
    rel = int(release_ms / 1000 * SR)
    gs = np.minimum(g, uniform_filter1d(g, rel, mode=mode) + 0.0)
    g2 = np.minimum(g, gs)
    y = x * g2[:, None]
    return np.clip(y, -ceil, ceil)


def master(x, target_lufs=-14.0, ceiling_db=-1.0, wrap=False, passes=3):
    """Gain to target loudness, then limit. Iterate so the limiter's loss is compensated."""
    y = x.copy()
    for _ in range(passes):
        cur = lufs(limiter(y, ceiling_db, wrap=wrap))
        y = y * 10 ** ((target_lufs - cur) / 20)
    return limiter(y, ceiling_db, wrap=wrap)


def peak_norm(x, peak_db=-3.0):
    return x / (np.max(np.abs(x)) + 1e-12) * 10 ** (peak_db / 20)


def fade(x, fin=0.002, fout=0.01):
    x = x.copy()
    a, b = int(fin * SR), int(fout * SR)
    if a:
        x[:a] *= np.linspace(0, 1, a)[:, None] if x.ndim == 2 else np.linspace(0, 1, a)
    if b:
        x[-b:] *= np.linspace(1, 0, b)[:, None] if x.ndim == 2 else np.linspace(1, 0, b)
    return x


def trim_silence(x, thresh_db=-60.0, tail_s=0.02):
    a = np.max(np.abs(x), axis=1) if x.ndim == 2 else np.abs(x)
    idx = np.where(a > 10 ** (thresh_db / 20))[0]
    if len(idx) == 0:
        return x
    end = min(len(x), idx[-1] + int(tail_s * SR))
    return x[:end]


# ---------------------------------------------------------------- output
def write_ogg(path, x, quality=6):
    """Write float stereo/mono array as Ogg Vorbis (via ffmpeg libvorbis)."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    x = np.clip(x, -1, 1)
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, "t.wav")
        sf.write(w, x.astype(np.float32), SR, subtype="PCM_24")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-c:a", "libvorbis",
                        "-q:a", str(quality), path], check=True)
    info = sf.info(path)
    peak = float(np.max(np.abs(x)))
    print(f"  wrote {os.path.relpath(path)}  {len(x) / SR:6.2f}s  peak {20 * np.log10(peak + 1e-12):5.1f} dBFS"
          f"  {os.path.getsize(path) / 1024:6.0f} KB")
    return info
