import sys, subprocess, numpy as np
from scipy.signal import find_peaks
def load(p):
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","44100","-ac","1","-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(out,dtype=np.float32).copy(),44100
p=sys.argv[1]; mind=float(sys.argv[2]); prom=float(sys.argv[3])
x,sr=load(p); w=int(0.01*sr)
env=np.array([np.sqrt(np.mean(x[i:i+w]**2)) for i in range(0,len(x)-w,w)])
db=20*np.log10(env+1e-7)
pk,_=find_peaks(db,distance=int(mind/0.01),prominence=prom)
for q in pk:
    # noise floor: 10th percentile of 0.3s before
    seg=db[max(0,q-30):q] if q>3 else db[:3]
    floor=np.percentile(seg,20) if len(seg) else db.min()
    # decay length: time until env drops within 6 dB of floor after peak
    j=q
    while j<len(db)-1 and db[j]>floor+6: j+=1
    # onset: go back until within 3dB of floor
    k=q
    while k>0 and db[k]>floor+3 and q-k<20: k-=1
    print(f"peak {q*0.01:6.2f}  onset {k*0.01:6.2f}  lvl {db[q]:6.1f}  floor {floor:6.1f}  snr {db[q]-floor:5.1f}  decay_to {j*0.01:6.2f} ({(j-k)*0.01:.2f}s)")
