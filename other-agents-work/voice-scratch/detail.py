import sys, numpy as np, soundfile as sf, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
files = sys.argv[2:]
fig, ax = plt.subplots(len(files), 2, figsize=(16, 2.4*len(files)), gridspec_kw={"width_ratios":[3,2]})
ax = np.atleast_2d(ax)
for r, f in enumerate(files):
    x, sr = sf.read(f); m = x.mean(1) if x.ndim==2 else x
    ax[r,0].specgram(m, NFFT=1024, Fs=sr, noverlap=896, cmap="magma", vmin=-130, vmax=-20); ax[r,0].set_ylim(0,22050)
    ax[r,0].set_title(f.split("audio-work/")[-1], fontsize=8)
    S = np.abs(np.fft.rfft(m*np.hanning(len(m))))**2; fr = np.fft.rfftfreq(len(m),1/sr)
    ax[r,1].semilogx(fr[1:], 10*np.log10(S[1:]/S.max()+1e-14), lw=0.5); ax[r,1].set_xlim(20,22050); ax[r,1].set_ylim(-120,0); ax[r,1].grid(alpha=.3)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=65)
