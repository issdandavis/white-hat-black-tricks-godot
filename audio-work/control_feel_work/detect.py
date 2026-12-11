import sys, subprocess, numpy as np
from scipy.signal import butter, sosfiltfilt
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
p=sys.argv[1]; thr_db=float(sys.argv[2]) if len(sys.argv)>2 else -25; mingap=float(sys.argv[3]) if len(sys.argv)>3 else 0.15
x,sr=load(p)
w=int(0.005*sr)
env=np.array([np.sqrt(np.mean(x[i:i+w]**2)) for i in range(0,len(x)-w,w)])
db=20*np.log10(env/env.max()+1e-9)
# onset: rise of > 8 dB relative to min of previous 60ms and above threshold
ons=[]
for i in range(3,len(db)):
    prev=db[max(0,i-12):i].min()
    if db[i]-prev>7 and db[i]>thr_db and (not ons or (i-ons[-1])*0.005>mingap):
        ons.append(i)
print(p.split('/')[-1], len(ons),"onsets")
print(" ".join(f"{o*0.005:.3f}" for o in ons))
