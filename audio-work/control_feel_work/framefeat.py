import sys, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
p=sys.argv[1]; x,sr=load(p)
if len(sys.argv)>2 and sys.argv[2]=="hp":
    x=sosfiltfilt(butter(3,120,'high',fs=sr,output='sos'),x)
w=int(0.05*sr)
rows=[]
for a in range(0,len(x)-w,w):
    s=x[a:a+w].astype(float); s=s-s.mean()
    e=20*np.log10(np.sqrt(np.mean(s**2))+1e-9)
    F=np.fft.rfft(s*np.hanning(w),2*w); ac=np.fft.irfft(F*np.conj(F))[:w]; ac/=ac[0]+1e-12
    lo,hi=int(sr/450),int(sr/75)
    k=lo+np.argmax(ac[lo:hi]); h=ac[k]; f0=sr/k
    X=np.abs(np.fft.rfft(s*np.hanning(w)))**2; fr=np.fft.rfftfreq(w,1/sr)
    cen=np.sum(fr*X)/X.sum()
    flat=np.exp(np.mean(np.log(X[(fr>300)&(fr<8000)]+1e-12)))/np.mean(X[(fr>300)&(fr<8000)]+1e-12)
    rows.append((a/sr,e,h,f0,cen,flat))
emax=max(r[1] for r in rows)
print(p.split('/')[-1]," t    lvl(rel)  harm  f0    centroid  flatness")
for t,e,h,f0,cen,flat in rows:
    if e-emax<-35: continue
    print(f"   {t:5.2f}  {e-emax:6.1f}   {h:.2f}  {f0:4.0f}  {cen:6.0f}   {flat:.2f}")
