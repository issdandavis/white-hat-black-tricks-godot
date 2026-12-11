import sys, subprocess, numpy as np
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
p=sys.argv[1]; a=float(sys.argv[2]); b=float(sys.argv[3]); ms=float(sys.argv[4]) if len(sys.argv)>4 else 10
x,sr=load(p); x=x[int(a*sr):int(b*sr)]
w=int(ms/1000*sr); n=len(x)//w
env=np.array([np.sqrt(np.mean(x[i*w:(i+1)*w]**2)) for i in range(n)])
db=20*np.log10(env/env.max()+1e-7)
bars=" .:-=+*#%@"
s="".join(bars[int(np.clip((d+60)/60,0,1)*9)] for d in db)
per=int(1000/ms)  # chars per second
print(p.split('/')[-1], f"{a}-{b}s")
for i in range(0,len(s),per):
    print(f"  {a+i/per:6.2f} {s[i:i+per]}")
