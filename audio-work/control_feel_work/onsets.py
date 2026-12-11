import sys, subprocess, numpy as np, soundfile as sf, io
def load(p):
    out = subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(), 44100
for p in sys.argv[1:]:
    x,sr = load(p)
    hop=int(0.02*sr); n=len(x)//hop
    env=np.array([np.sqrt(np.mean(x[i*hop:(i+1)*hop]**2)) for i in range(n)])
    db=20*np.log10(env+1e-7); pk=db.max()
    # ascii envelope per 20ms, 50 chars = 1s
    bars=" .:-=+*#%@"
    s="".join(bars[int(np.clip((d-pk+60)/60,0,1)*9)] for d in db)
    print(p.split('/')[-1], f"{len(x)/sr:.2f}s peak_rms {pk:.1f}")
    for i in range(0,len(s),50):
        print(f"  {i*0.02:5.2f} {s[i:i+50]}")
