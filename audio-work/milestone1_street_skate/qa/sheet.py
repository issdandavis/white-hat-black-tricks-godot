import sys; sys.path.insert(0,'.')
from m1lib import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
items = [a.split(':') for a in sys.argv[2:]]
fig, axs = plt.subplots(len(items), 2, figsize=(18, 2.6*len(items)), gridspec_kw={'width_ratios':[3,1]})
if len(items)==1: axs=[axs]
for ax,(i,t0,t1) in zip(axs, items):
    t0=float(t0); t1=float(t1)
    x = read_any(i) if not i.isdigit() else load(int(i))
    s = x[int(t0*SR):int(t1*SR)]; m = mono(s)
    f,t,S = spectrogram(m, SR, nperseg=1024, noverlap=768)
    ax[0].pcolormesh(t+t0, f, 10*np.log10(S+1e-12), shading='auto', vmin=-120, vmax=-40, cmap='magma')
    ax[0].set_ylim(0, 12000); ax[0].set_title(f'{i} {t0}-{t1}', fontsize=9)
    ax[0].set_xticks(np.arange(np.floor(t0*2)/2, t1, 0.5 if t1-t0<12 else 2))
    fr,_,PP = spectrogram(m, SR, nperseg=4096); P=PP.mean(1)
    ax[1].semilogx(fr, 10*np.log10(P+1e-14)); ax[1].set_xlim(30,16000); ax[1].grid(True)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=70)
