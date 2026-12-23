import sys, numpy as np, soundfile as sf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
out=sys.argv[1]; files=sys.argv[2:]
fig,axs=plt.subplots(len(files),2,figsize=(20,1.9*len(files)),squeeze=False,gridspec_kw={'width_ratios':[1,2]})
for (a,b),f in zip(axs,files):
    y,sr=sf.read(f); m=y.mean(1) if y.ndim>1 else y
    t=np.arange(len(m))/sr
    a.plot(t,m,lw=0.3); a.set_title(f.split('/')[-1],loc='left',fontsize=9)
    ff,tt,S=spectrogram(m,sr,nperseg=512,noverlap=384)
    b.pcolormesh(tt,ff/1000,10*np.log10(S+1e-12),shading='auto',vmin=-120,vmax=-45,cmap='magma'); b.set_ylim(0,16)
plt.tight_layout(); plt.savefig(out,dpi=70)
