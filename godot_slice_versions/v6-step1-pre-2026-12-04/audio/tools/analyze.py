import sys, numpy as np, soundfile as sf, pyloudnorm as pyln
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
p=sys.argv[1]; x,sr=sf.read(p); m=x.mean(axis=1) if x.ndim>1 else x
meter=pyln.Meter(sr)
print("LUFS",meter.integrated_loudness(x),"peak",20*np.log10(np.abs(x).max()),"rms",20*np.log10(np.sqrt((x**2).mean())))
# short-term
st=[meter.integrated_loudness(x[i:i+sr*3]) for i in range(0,len(x)-sr*3,sr*3)]
print("3s loudness:",np.round(st,1))
# band energy
f,t,S=spectrogram(m,sr,nperseg=4096)
bands=[(20,60),(60,150),(150,400),(400,1000),(1000,3000),(3000,8000),(8000,20000)]
tot=S.sum()
print("band share %:",[round(100*S[(f>=a)&(f<b)].sum()/tot,1) for a,b in bands])
fig,ax=plt.subplots(figsize=(12,4))
f,t,S=spectrogram(m,sr,nperseg=2048,noverlap=1536)
ax.pcolormesh(t,f,10*np.log10(S+1e-12),vmin=-110,vmax=-30,shading="auto");ax.set_ylim(0,12000)
plt.tight_layout();plt.savefig(sys.argv[2] if len(sys.argv)>2 else "/tmp/spec.png",dpi=70)
