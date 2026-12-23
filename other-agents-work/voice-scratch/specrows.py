import sys, subprocess, numpy as np, soundfile as sf, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
path, out, rows = sys.argv[1], sys.argv[2], int(sys.argv[3])
fmax = float(sys.argv[4]) if len(sys.argv) > 4 else 22050
if path.endswith(".mp3"):
    subprocess.run(["ffmpeg","-y","-v","error","-i",path,"/tmp/_sr.wav"]); path="/tmp/_sr.wav"
x, sr = sf.read(path)
m = x.mean(1) if x.ndim == 2 else x
n = len(m); seg = n // rows + 1
fig, ax = plt.subplots(rows, 1, figsize=(16, 2.6 * rows))
ax = np.atleast_1d(ax)
for r in range(rows):
    s = m[r*seg:(r+1)*seg]
    ax[r].specgram(s, NFFT=1024, Fs=sr, noverlap=768, cmap="magma", vmin=-130, vmax=-20)
    ax[r].set_ylim(0, fmax)
    ax[r].set_xticks(np.arange(0, len(s)/sr + 0.1, 1))
    ax[r].set_xticklabels([f"{r*seg/sr + t:.0f}" for t in np.arange(0, len(s)/sr + 0.1, 1)], fontsize=6)
plt.tight_layout(); plt.savefig(out, dpi=75)
