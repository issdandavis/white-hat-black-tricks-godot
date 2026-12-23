import sys, numpy as np, soundfile as sf
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.signal import spectrogram
SR=44100
out=sys.argv[1]; files=sys.argv[2:]
fig,axs=plt.subplots(len(files),2,figsize=(20,2.6*len(files)),squeeze=False)
for (a,b),f in zip(axs,files):
    y,sr=sf.read(f); m=y.mean(1); n=len(m)
    z=np.concatenate([m[-SR:], m[:SR]])  # 1 s before seam + 1 s after
    t=np.arange(len(z))/SR-1
    a.plot(t,z,lw=0.3); a.axvline(0,color='r',lw=0.6); a.set_title(f.split('/')[-1]+' seam (red)',loc='left',fontsize=9)
    ff,tt,S=spectrogram(z,SR,nperseg=1024,noverlap=896)
    b.pcolormesh(tt-1,ff/1000,10*np.log10(S+1e-12),shading='auto',vmin=-120,vmax=-45,cmap='magma'); b.axvline(0,color='c',lw=0.6); b.set_ylim(0,16)
plt.tight_layout(); plt.savefig(out,dpi=75)
