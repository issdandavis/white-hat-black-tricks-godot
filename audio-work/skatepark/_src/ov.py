import sys, numpy as np, soundfile as sf
from scipy.signal import spectrogram
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
ids=sys.argv[2:]; out=sys.argv[1]
fig,axs=plt.subplots(len(ids),1,figsize=(22,2.2*len(ids)),squeeze=False)
for ax,i in zip(axs[:,0],ids):
    x,sr=sf.read(f'{i}.wav'); x=x.mean(1) if x.ndim>1 else x
    f,t,S=spectrogram(x,sr,nperseg=1024,noverlap=512)
    ax.pcolormesh(t,f/1000,10*np.log10(S+1e-12),shading='auto',vmin=-110,vmax=-40,cmap='magma')
    ax.set_ylim(0,16); ax.set_title(f'{i}  {len(x)/sr:.1f}s',loc='left',fontsize=9)
    step = 1 if len(x)/sr<45 else 5
    ax.set_xticks(np.arange(0,len(x)/sr,step))
plt.tight_layout(); plt.savefig(out,dpi=70)
