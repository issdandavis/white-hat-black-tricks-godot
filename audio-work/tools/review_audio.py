"""Objective review of audio files: decode, format, level, true peak, DC, clicks, HF content, stereo/phase.
Usage: python3 review_audio.py file [file ...]   (prints one row per file + flags)"""
import sys, os, subprocess, numpy as np, soundfile as sf, pyloudnorm as pyln
from scipy.signal import resample_poly, butter, sosfilt

def load(path):
    if path.endswith(".mp3"):
        tmp = "/tmp/_rv.wav"
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, tmp], capture_output=True, text=True)
        err = r.stderr.strip()
        x, sr = sf.read(tmp)
        return x, sr, err
    x, sr = sf.read(path)
    return x, sr, ""

def true_peak_db(x):
    y = resample_poly(x, 4, 1, axis=0)
    return 20 * np.log10(np.max(np.abs(y)) + 1e-12)

def lufs(x, sr):
    y = x if x.ndim == 2 else np.stack([x, x], 1)
    if len(y) < int(1.0 * sr):
        y = np.tile(y, (int(np.ceil(1.0 * sr / len(y))), 1))
    return pyln.Meter(sr).integrated_loudness(y)

def click_score(x, sr):
    """Max |second difference| relative to local RMS-of-second-difference (a click = isolated spike)."""
    m = x.mean(1) if x.ndim == 2 else x
    d2 = np.abs(np.diff(m, 2))
    w = int(0.02 * sr)
    from scipy.ndimage import uniform_filter1d
    loc = np.sqrt(np.maximum(uniform_filter1d(d2 ** 2, w * 2 + 1, mode="nearest"), 0)) + 1e-9
    r = d2 / loc
    # ignore the first/last 2 ms (checked separately)
    e = int(0.002 * sr)
    r = r[e:-e]
    i = int(np.argmax(r)) + e
    return float(r.max()), i / sr

def review(path):
    x, sr, err = load(path)
    info = {}
    ch = 1 if x.ndim == 1 else x.shape[1]
    m = x if x.ndim == 1 else x
    info["sr"], info["ch"], info["dur"] = sr, ch, len(x) / sr
    info["err"] = err
    info["peak"] = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
    info["tp"] = true_peak_db(x)
    info["clip"] = int((np.abs(x) > 0.999).sum())
    info["dc"] = float(np.abs(x.mean(0)).max())
    info["lufs"] = lufs(x, sr)
    info["edge_in"] = float(np.abs(x[0]).max())
    info["edge_out"] = float(np.abs(x[-1]).max())
    cs, ct = click_score(x, sr)
    info["click"], info["click_t"] = cs, ct
    mono = x.mean(1) if ch == 2 else x
    spec = np.abs(np.fft.rfft(mono * np.hanning(len(mono)))) ** 2
    f = np.fft.rfftfreq(len(mono), 1 / sr)
    tot = spec.sum() + 1e-20
    info["hf10"] = 10 * np.log10(spec[f > 10000].sum() / tot + 1e-20)
    info["hf16"] = 10 * np.log10(spec[f > 16000].sum() / tot + 1e-20)
    if ch == 2:
        l, r_ = x[:, 0], x[:, 1]
        info["corr"] = float(np.corrcoef(l, r_)[0, 1]) if l.std() > 0 and r_.std() > 0 else 1.0
        sidem = (l - r_) / 2
        info["side_db"] = 10 * np.log10((sidem ** 2).mean() / ((l + r_) ** 2 / 4).mean().clip(1e-20) + 1e-20)
        info["mono_lufs_delta"] = lufs(np.stack([mono, mono], 1), sr) - info["lufs"]
    return info

def fmt(p, i):
    flags = []
    if i["err"]: flags.append("DECODE-ERR")
    if i["sr"] != 44100: flags.append("SR")
    if i["ch"] != 2: flags.append("CH")
    if i["tp"] > -1.0: flags.append("TP>-1")
    if i["clip"]: flags.append("CLIP")
    if i["dc"] > 0.005: flags.append("DC")
    if i["edge_in"] > 0.01: flags.append("START-CLICK")
    if i["edge_out"] > 0.01: flags.append("END-CLICK")
    if i["click"] > 40: flags.append("CLICK?")
    if i.get("corr", 1) < 0.2: flags.append("PHASE?")
    if i.get("mono_lufs_delta", 0) < -1.5: flags.append("MONO-LOSS")
    return (f"{os.path.relpath(p):50s} {i['dur']:6.2f}s {i['sr']} {i['ch']}ch LUFS {i['lufs']:6.1f} peak {i['peak']:5.1f} TP {i['tp']:5.1f} "
            f"dc {i['dc']:.4f} edge {i['edge_in']:.3f}/{i['edge_out']:.3f} click {i['click']:5.1f}@{i['click_t']:.2f}s hf10 {i['hf10']:6.1f} hf16 {i['hf16']:6.1f} "
            f"corr {i.get('corr', 1):.2f} side {i.get('side_db', -99):6.1f}dB monoΔ {i.get('mono_lufs_delta', 0):+.1f}  " + " ".join(flags))

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(fmt(p, review(p)))
