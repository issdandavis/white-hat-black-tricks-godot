import sys, subprocess, numpy as np
from scipy.signal import welch, butter, sosfiltfilt
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
for p in sys.argv[1:]:
    x,sr=load(p)
    f,P=welch(x,sr,nperseg=4096)
    bands=[(20,150),(150,500),(500,1500),(1500,4000),(4000,8000),(8000,16000)]
    tot=P.sum()
    b=" ".join(f"{lo//1000 if lo>=1000 else lo}-{hi//1000 if hi>=1000 else hi}:{'%.0f'%(100*P[(f>=lo)&(f<hi)].sum()/tot)}" for lo,hi in bands)
    # harmonicity proxy: autocorr peak in 80-400 Hz lag range on voiced band
    y=sosfiltfilt(butter(4,[80,3000],'band',fs=sr,output='sos'),x)
    y=y[:sr*10]; n=len(y); F=np.fft.rfft(y,2*n); ac=np.fft.irfft(F*np.conj(F))[:n]; ac/=ac[0]+1e-12
    lo,hi=int(sr/400),int(sr/80)
    h=ac[lo:hi].max() if hi<len(ac) else 0
    print(f"{p.split('/')[-1]:28s} harm={h:.2f}  centroid={np.sum(f*P)/tot:6.0f}Hz  {b}")
