import numpy as np
from cflib import *
def sweep(x, seg=0.04):
    w=int(seg*SR); n=len(x)//w; c=[];db=[]
    for i in range(n):
        s=x[i*w:(i+1)*w]*np.hanning(w)
        X=np.abs(np.fft.rfft(s))**2; f=np.fft.rfftfreq(w,1/SR)
        m=f>120
        c.append(np.sum(f[m]*X[m])/X[m].sum()); db.append(10*np.log10(np.sum(X[m])+1e-12))
    db=np.array(db); db-=db.max(); c=np.array(c)
    act=db>-30
    if act.sum()>2:
        t=np.arange(n)[act]*seg; slope=np.polyfit(t,np.log2(c[act]),1)[0]  # octaves per second
    else: slope=0
    return slope, " ".join(f"{v:.1f}" for v in np.log10(c[act])), "".join(str(min(9,int((d+60)/6))) if d>-60 else "." for d in db[act])
