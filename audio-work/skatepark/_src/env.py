import sys, numpy as np, soundfile as sf
from scipy.signal import welch
i=sys.argv[1]; t0=float(sys.argv[2]); t1=float(sys.argv[3]); w=float(sys.argv[4]) if len(sys.argv)>4 else 0.25
x,sr=sf.read(f'{i}.wav'); st=x if x.ndim>1 else x[:,None]; m=st.mean(1)
out=[]
t=t0
while t<t1:
    s=m[int(t*sr):int((t+w)*sr)]
    if len(s)<64: break
    f,P=welch(s,sr,nperseg=min(2048,len(s)))
    e=lambda lo,hi: 10*np.log10(P[(f>=lo)&(f<hi)].sum()+1e-14)
    out.append(f"{t:.2f}:{20*np.log10(np.sqrt(np.mean(s**2))+1e-12):.0f}/{np.sum(f*P)/P.sum()/100:.0f}")
    t+=w
print(i, ' '.join(out))
