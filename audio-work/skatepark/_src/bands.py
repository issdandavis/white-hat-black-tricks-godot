import sys, numpy as np, soundfile as sf
from scipy.signal import welch
bands=[(20,80),(80,200),(200,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]
for a in sys.argv[1:]:
    i,t0,t1=a.split(':'); x,sr=sf.read(f'{i}.wav'); x=x.mean(1) if x.ndim>1 else x
    s=x[int(float(t0)*sr):int(float(t1)*sr)]
    f,P=welch(s,sr,nperseg=8192); tot=P.sum()
    c=np.sum(f*P)/tot
    print(f'{a:22s} rms={20*np.log10(np.sqrt(np.mean(s**2))+1e-12):6.1f}dB cen={c:5.0f} ', ' '.join(f'{lo}:{10*np.log10(P[(f>=lo)&(f<hi)].sum()/tot+1e-12):5.1f}' for lo,hi in bands))
