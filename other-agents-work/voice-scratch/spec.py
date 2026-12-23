import sys,soundfile as sf,numpy as np,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fs=sys.argv[2:]
fig,ax=plt.subplots(len(fs),1,figsize=(10,2.1*len(fs)))
ax=np.atleast_1d(ax)
for a,f in zip(ax,fs):
    x,sr=sf.read(f);x=x[:,0]
    a.specgram(x,NFFT=1024,Fs=sr,noverlap=900,cmap="magma",vmin=-120);a.set_ylim(0,6000);a.set_title(f.split('audio-work/')[-1],fontsize=8)
plt.tight_layout();plt.savefig(sys.argv[1],dpi=70)
