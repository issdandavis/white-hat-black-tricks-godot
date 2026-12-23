"""QA: durations, loudness, peaks, clipping and loop-seam continuity of the decoded .ogg files."""
import glob, os, numpy as np, soundfile as sf, pyloudnorm as pyln
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LOOPS = {"music": ["campus_day", "campusos_tension", "night_town"], "ambience": None}
bad = 0
print(f"{'file':44s} {'dur':>6s} {'LUFS':>6s} {'peak':>6s} {'seam':>7s}")
for sub in ("music", "sfx", "ambience"):
    for p in sorted(glob.glob(f"{A}/{sub}/*.ogg")):
        x, sr = sf.read(p)
        name = os.path.basename(p)[:-4]
        pk = 20 * np.log10(np.max(np.abs(x)) + 1e-12)
        try:
            l = pyln.Meter(sr).integrated_loudness(x if len(x) > sr * 0.5 else np.pad(x, ((0, sr), (0, 0)) if x.ndim == 2 else (0, sr)))
        except Exception:
            l = float("nan")
        seam = ""
        is_loop = sub == "ambience" or name in LOOPS["music"]
        if is_loop:
            xx = x if x.ndim == 2 else np.stack([x, x], 1)
            step = np.percentile(np.max(np.abs(np.diff(xx, axis=0)), axis=1), 99)
            j = np.max(np.abs(xx[0] - xx[-1]))
            seam = f"{j / max(step, 1e-9):.2f}x"
            if j > 2.0 * step: bad += 1; seam += " !!"
        if pk > -0.5: bad += 1
        print(f"{sub + '/' + name:44s} {len(x) / sr:6.2f} {l:6.1f} {pk:6.1f} {seam:>7s}")
print("PROBLEMS:", bad)
