import subprocess, numpy as np, glob, sys
from scipy.signal import find_peaks
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
def find(pack,pats):
    r=[]
    for pat in pats: r+=sorted(glob.glob(f"kn/{pack}/**/{pat}",recursive=True))
    return r
ps=sys.argv[1:] or find("kenney-interface-sounds",["click_001.ogg","select_00[1-5].ogg","tick_00*.ogg","confirmation_00*.ogg","back_00*.ogg","pluck_00*.ogg","toggle_00*.ogg","glass_00[1-3].ogg"])+find("kenney-ui-audio",["click*.ogg","rollover*.ogg"])+find("kenney-casino-audio",["chip-lay*.ogg","chips-collide*.ogg","chips-stack*.ogg"])
for p in ps:
    x,sr=load(p)
    n=len(x)
    # split into halves to see pitch movement
    out=[]
    for seg in ([x] if n<int(0.12*sr) else [x[:n//2], x[n//2:]]):
        N=1<<16
        X=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),N)); f=np.fft.rfftfreq(N,1/sr)
        pk,_=find_peaks(20*np.log10(X+1e-9),prominence=8,distance=20)
        pk=sorted(pk,key=lambda i:-X[i])[:4]
        out.append(",".join(f"{f[i]:.0f}" for i in sorted(pk)))
    print(f"{p.split('/')[-1]:28s} {n/sr:6.3f}s  peaks: "+"  |  ".join(out))
