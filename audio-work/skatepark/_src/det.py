import sys, numpy as np, soundfile as sf
from scipy.signal import spectrogram
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
# usage: det.py out.png id t0 t1 [id t0 t1 ...]
out=sys.argv[1]; a=sys.argv[2:]
segs=[a[i:i+3] for i in range(0,len(a),3)]
fig,axs=plt.subplots(len(segs),2,figsize=(24,2.6*len(segs)),squeeze=False,gridspec_kw={'width_ratios':[1,2]})
for (axw,axs_), (i,t0,t1) in zip(axs,segs):
    x,sr=sf.read(f'{i}.wav'); x=x.mean(1) if x.ndim>1 else x
    t0=float(t0); t1=float(t1); s=x[int(t0*sr):int(t1*sr)]
    tt=np.arange(len(s))/sr+t0
    axw.plot(tt,s,lw=0.3); axw.set_xlim(t0,t1); axw.set_title(f'{i} {t0}-{t1}',loc='left',fontsize=9)
    f,t,S=spectrogram(s,sr,nperseg=1024,noverlap=768)
    axs_.pcolormesh(t+t0,f/1000,10*np.log10(S+1e-12),shading='auto',vmin=-120,vmax=-45,cmap='magma')
    axs_.set_ylim(0,16)
    dur=t1-t0; step=0.1 if dur<=3 else (0.25 if dur<=8 else 1)
    for ax in (axw,axs_): ax.set_xticks(np.arange(np.ceil(t0/step)*step,t1,step)); ax.tick_params(labelsize=7)
plt.tight_layout(); plt.savefig(out,dpi=75)
