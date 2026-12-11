"""previews/scenes_preview.mp3: best three scenes back to back (couch, cafe, hearing), fades, mastered to -16 LUFS."""
import os, sys, numpy as np, soundfile as sf, pyloudnorm as pyln, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from synthlib import SR
A = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ids = ["moving_day_couch", "cafe_counter", "the_hearing"]
parts = []
for i in ids:
    x, sr = sf.read(f"{A}/scenes/{i}/{i}_full.ogg"); assert sr == SR
    n = int(.25 * SR); x[:n] *= np.linspace(0, 1, n)[:, None]; n = int(1.5 * SR); x[-n:] *= np.linspace(1, 0, n)[:, None]
    parts += [x, np.zeros((int(1.6 * SR), 2))]
y = np.concatenate(parts[:-1]); m = pyln.Meter(SR); y *= 10 ** ((-16 - m.integrated_loudness(y)) / 20)
tmp = f"{A}/previews/_sp.wav"; sf.write(tmp, y, SR, subtype="PCM_24")
out = f"{A}/previews/scenes_preview.mp3"; adj = 0.0
for _ in range(3):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", f"volume={adj}dB,alimiter=limit=0.84:level=disabled:attack=5:release=60", "-c:a", "libmp3lame", "-b:a", "192k", out], check=True)
    d = subprocess.run(["ffmpeg", "-i", out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    I = float(d.split("I:")[-1].split("LUFS")[0]); P = float(d.split("Peak:")[-1].split("dBFS")[0])
    print("lufs", I, "peak", P)
    if abs(I + 16) < .15: break
    adj += -16 - I
os.remove(tmp)
