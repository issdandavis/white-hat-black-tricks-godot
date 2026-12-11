import sys, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
for p in sys.argv[1:]:
    x,sr=load(p); w=int(0.04*sr)
    res=[]
    for a in range(0,len(x)-w,w):
        s=x[a:a+w].astype(float); s-=s.mean()
        e=np.sqrt(np.mean(s**2))
        F=np.fft.rfft(s*np.hanning(w),2*w); ac=np.fft.irfft(F*np.conj(F))[:w]; ac/=ac[0]+1e-12
        h=ac[int(sr/400):int(sr/80)].max()
        res.append((e,h))
    E=np.array([r[0] for r in res]); H=np.array([r[1] for r in res])
    thr=E.max()*10**(-20/20)
    act=E>thr
    # string of h per 40ms: 0-9 scaled h, '.' if inactive
    s="".join(("." if not a else str(min(9,int(h*10)))) for e,h,a in zip(E,H,act))
    print(p.split('/')[-1], f"active frames {act.sum()}, median harmonicity(active) {np.median(H[act]):.2f}, frac voiced(h>0.5) {np.mean(H[act]>0.5):.2f}")
    for i in range(0,len(s),50): print(f"  {i*0.04:5.2f} {s[i:i+50]}")
