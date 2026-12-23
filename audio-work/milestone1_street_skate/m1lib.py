"""Helpers for the skatepark audio pack (MELON DIABLO). 44.1 kHz, float arrays shaped (n, 2)."""
import numpy as np, soundfile as sf, subprocess, os, json
from scipy.signal import butter, sosfiltfilt, resample_poly
SR = 44100
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_src")

def load(i):
    x, sr = sf.read(os.path.join(SRC, f"fs{i}.wav"), dtype="float64")
    if x.ndim == 1: x = np.stack([x, x], 1)
    if sr != SR: x = resample_poly(x, SR, sr, axis=0)
    return x

def seg(i, t0, t1):
    x = load(i); return x[int(round(t0*SR)):int(round(t1*SR))].copy()

def mono(x): return x.mean(1)

def db(x): return 20*np.log10(np.sqrt(np.mean(x**2)) + 1e-12)

def gain_db(x, g): return x * 10**(g/20)

def hp(x, f, order=4): return sosfiltfilt(butter(order, f, 'high', fs=SR, output='sos'), x, axis=0)
def lp(x, f, order=4): return sosfiltfilt(butter(order, f, 'low', fs=SR, output='sos'), x, axis=0)
def bp(x, lo, hi, order=4): return sosfiltfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x, axis=0)

def peak_eq(x, f0, gdb, q=1.0):
    """RBJ peaking EQ."""
    A = 10**(gdb/40); w = 2*np.pi*f0/SR; al = np.sin(w)/(2*q)
    b = [1+al*A, -2*np.cos(w), 1-al*A]; a = [1+al/A, -2*np.cos(w), 1-al/A]
    from scipy.signal import lfilter
    return lfilter(np.array(b)/a[0], np.array(a)/a[0], x, axis=0)

def shelf(x, f0, gdb, kind='high'):
    A = 10**(gdb/40); w = 2*np.pi*f0/SR; al = np.sin(w)/2*np.sqrt(2)
    c = np.cos(w); s2 = 2*np.sqrt(A)*al
    if kind == 'high':
        b = [A*((A+1)+(A-1)*c+s2), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-s2)]
        a = [(A+1)-(A-1)*c+s2, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-s2]
    else:
        b = [A*((A+1)-(A-1)*c+s2), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-s2)]
        a = [(A+1)+(A-1)*c+s2, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-s2]
    from scipy.signal import lfilter
    return lfilter(np.array(b)/a[0], np.array(a)/a[0], x, axis=0)

def fade(x, fin=0.002, fout=0.01):
    x = x.copy(); n = len(x)
    a = int(fin*SR); b = int(fout*SR)
    if a > 0: x[:a] *= np.linspace(0, 1, a)[:, None]
    if b > 0: x[n-b:] *= np.linspace(1, 0, b)[:, None]
    return x

def trim_onset(x, thresh_db=-45, pre=0.0015):
    """Cut leading audio quieter than thresh_db below the peak, leaving `pre` seconds."""
    m = np.abs(mono(x)); pk = m.max()
    idx = np.argmax(m > pk * 10**(thresh_db/20))
    s = max(0, idx - int(pre*SR))
    return x[s:]

def trim_tail(x, thresh_db=-55, post=0.01):
    m = np.abs(mono(x)); pk = m.max()
    idx = len(m) - np.argmax((m > pk * 10**(thresh_db/20))[::-1])
    return x[:min(len(x), idx + int(post*SR))]

def env_follow(x, win=0.05):
    m = mono(x)**2; w = int(win*SR)
    k = np.ones(w)/w
    return np.sqrt(np.convolve(m, k, 'same')) + 1e-9

def flatten(x, win=0.4, amount=0.8, max_db=9):
    """Slow gain ride that evens out pass-by swells (keeps texture)."""
    e = env_follow(x, win)
    g = (np.median(e) / e) ** amount
    g = np.clip(g, 10**(-max_db/20), 10**(max_db/20))
    return x * g[:, None]

def xloop(x, L, X):
    """Seamless loop of L samples from x (needs len >= L+X).
    out = x[X : X+L]; the last X samples crossfade x[L+X ... ] into x[0:X] (equal power),
    so out[-1] flows into x[X] = out[0]."""
    assert len(x) >= L + X, (len(x), L, X)
    out = x[X:X+L].copy()
    t = np.linspace(0, 1, X, endpoint=False)
    fo = np.cos(t*np.pi/2)[:, None]; fi = np.sin(t*np.pi/2)[:, None]
    out[L-X:] = x[L:L+X]*fo + x[0:X]*fi
    return out

def xfade_concat(pieces, X):
    """Join pieces with equal-power crossfades of X samples."""
    out = pieces[0].copy()
    t = np.linspace(0, 1, X, endpoint=False)
    fo = np.cos(t*np.pi/2)[:, None]; fi = np.sin(t*np.pi/2)[:, None]
    for p in pieces[1:]:
        tail = out[-X:]*fo + p[:X]*fi
        out = np.concatenate([out[:-X], tail, p[X:]])
    return out

def place(buf, x, t, g_db=0.0):
    s = int(round(t*SR)); e = min(len(buf), s + len(x))
    if e > s: buf[s:e] += gain_db(x[:e-s], g_db)
    return buf

def write_ogg(path, x, q=6):
    tmp = path + ".tmp.wav"
    sf.write(tmp, np.clip(x, -1, 1), SR, subtype='FLOAT')
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:a", "libvorbis", "-q:a", str(q), "-ar", "44100", "-ac", "2", path], check=True)
    os.remove(tmp)

def read_any(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "2", "-ar", "44100", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)

def lufs(x):
    import pyloudnorm as pyln
    m = pyln.Meter(SR)
    y = x
    if len(y) < int(0.45*SR):   # short one-shots: repeat so the 400 ms gate has material
        reps = int(np.ceil(0.45*SR/len(y))) + 1
        y = np.tile(x, (reps, 1))
    return float(m.integrated_loudness(y))

def true_peak(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    lines = r.splitlines(); tp = None; I = None
    for k, l in enumerate(lines):
        if 'True peak' in l:
            for l2 in lines[k+1:k+3]:
                if 'Peak:' in l2: tp = float(l2.split()[-2])
        if l.strip().startswith('I:') and 'LUFS' in l: I = float(l.split()[1])
    return I, tp

def normalize_lufs(x, target, tp_ceiling=-1.6):
    """Gain to target LUFS, then soft-limit if true peak would exceed ceiling (4x oversampled estimate)."""
    x = gain_db(x, target - lufs(x))
    up = resample_poly(x, 4, 1, axis=0)
    tp = 20*np.log10(np.abs(up).max() + 1e-12)
    if tp > tp_ceiling:
        # gentle look-ahead peak limiting on oversampled? do simple: tanh soft clip scaled
        c = 10**(tp_ceiling/20)
        drive = np.abs(up).max()/c
        # soft knee limiter: leave below 0.8c untouched
        thr = 0.75*c
        a = np.abs(x); s = np.sign(x)
        over = a > thr
        a2 = a.copy()
        a2[over] = thr + (c - thr) * np.tanh((a[over] - thr) / (c - thr))
        x = s * a2
        x = gain_db(x, target - lufs(x)) if abs(lufs(x) - target) > 0.3 else x
    return x

def flatten(x, win=0.4, amount=0.8, max_db=9):
    """Same as skatepark flatten, but the moving average uses uniform_filter1d (O(n))."""
    from scipy.ndimage import uniform_filter1d
    m = mono(x)**2
    e = np.sqrt(uniform_filter1d(m, int(win*SR), mode='nearest')) + 1e-9
    g = (np.median(e) / e) ** amount
    g = np.clip(g, 10**(-max_db/20), 10**(max_db/20))
    return x * g[:, None]
