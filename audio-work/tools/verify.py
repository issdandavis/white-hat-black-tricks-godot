"""QA for audio-work: length, loudness, peak, sample rate/channels, loop seam (loops only)."""
import glob, os, numpy as np, soundfile as sf, pyloudnorm as pyln
def LU(x, sr):
    if len(x) < int(0.5 * sr):   # too short for a loudness meter: pad with silence (reads lower than the real value)
        x = np.pad(x, ((0, int(0.5 * sr) - len(x)), (0, 0)))
    return pyln.Meter(sr).integrated_loudness(x)
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
bad = 0
for p in sorted(glob.glob(f"{A}/**/*.ogg", recursive=True)):
    x, sr = sf.read(p); info = sf.info(p)
    rel = os.path.relpath(p, A)
    seam = ""
    if "loop" in rel or "ambience" in rel or "music" in rel:
        step = np.percentile(np.max(np.abs(np.diff(x, axis=0)), axis=1), 99)
        seam = f"seam {np.max(np.abs(x[0]-x[-1]))/step:.2f}x"
    print(f"{rel:45s} {len(x)/sr:6.2f}s {sr}Hz {info.channels}ch LUFS {LU(x, sr):6.1f} peak {20*np.log10(np.abs(x).max()):5.1f} {seam}")
    if np.abs(x).max() > 0.89 or sr != 44100 or info.channels != 2: bad += 1
print("PROBLEMS (clipping near 0 dBFS, wrong rate or channels):", bad)
