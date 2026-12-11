import subprocess, numpy as np, sys
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
for p in sys.argv[1:]:
    x,sr=load(p); w=int(0.025*sr); h=int(0.0125*sr)
    s=[]
    for a in range(0,max(1,len(x)-w),h):
        seg=x[a:a+w]
        if np.sqrt(np.mean(seg**2))<np.sqrt(np.mean(x**2))*0.05: s.append("."); continue
        N=1<<14; X=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),N)); f=np.fft.rfftfreq(N,1/sr)
        s.append(f"{int(f[np.argmax(X)])}")
    print(p.split('/')[-1].ljust(26), " ".join(v.rjust(5) for v in s))
