"""Count 'click-like' events: very short (<1.5 ms) broadband bursts well above the surrounding high-band level.
Real plosives/fricatives are longer (>5 ms) and shaped; joins/steps are single-sample-scale. Reports events per second."""
import sys, numpy as np, soundfile as sf, subprocess
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import maximum_filter1d, median_filter

def load(p):
    if p.endswith(".mp3"):
        subprocess.run(["ffmpeg","-y","-v","error","-i",p,"/tmp/_cd.wav"]); p="/tmp/_cd.wav"
    x, sr = sf.read(p); return (x.mean(1) if x.ndim==2 else x), sr

def events(x, sr, thr_db=14.0):
    sos = butter(4, 5000/(sr/2), "high", output="sos")
    h = sosfiltfilt(sos, x)
    a = np.abs(h)
    short = maximum_filter1d(a, int(0.0015*sr))            # 1.5 ms peak
    # neighbourhood level: median of |h| over +-15 ms excluding the event itself approx via big window median of short
    ctx = median_filter(short[::8], size=int(0.030*sr/8)|1, mode="nearest")
    ctx = np.repeat(ctx, 8)[:len(a)]
    ratio = 20*np.log10((short+1e-9)/(ctx+1e-6))
    # event = local maximum of ratio above threshold, and low overall level excluded
    ok = (ratio > thr_db) & (short > 0.004)
    idx = np.flatnonzero(ok)
    ev = []
    last = -10**9
    for i in idx:
        if i - last > int(0.010*sr):
            ev.append((i/sr, float(ratio[i]), float(short[i])))
        last = i
    return ev

if __name__ == "__main__":
    for p in sys.argv[1:]:
        x, sr = load(p)
        ev = events(x, sr)
        dur = len(x)/sr
        print(f"{p.split('audio-work/')[-1]:55s} {dur:6.1f}s  clicks {len(ev):3d}  = {len(ev)/dur:5.2f}/s   first: " + ", ".join(f"{t:.2f}s({r:.0f}dB)" for t,r,_ in ev[:5]))
