import sys, time; sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark'); sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark/v2')
from sklib import *
from fast import fast_flatten
from scipy.signal import spectrogram
src = fast_flatten(sys.modules['sklib'], hp(load(845524), 60), 0.3, 0.7, 6)
S_ = src.mean(1)
hop = 441
f,t,P = spectrogram(S_, SR, nperseg=2048, noverlap=2048-hop)
edges = np.geomspace(80, 18000, 25)
B = np.array([P[(f>=edges[i])&(f<edges[i+1])].sum(0) for i in range(len(edges)-1)])
Lb = 10*np.log10(B+1e-14)
Lb = Lb - Lb.mean(0, keepdims=True)
def fr(sec): return int(round(sec*SR/hop))
def specdist(a, b, n):
    return np.mean(np.abs(Lb[:, a:a+n]-Lb[:, b:b+n]))
def rms(a,b):
    x = S_[a*hop:b*hop]; return 20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
res = []
X = 0.20
NF = fr(X)
for s in np.arange(4.00, 5.40, 0.01):
  for e in np.arange(s+1.5, 7.78, 0.01):
    if e + X > 7.80: continue
    # wrap xfade: end of loop = blend of continuation src[e:e+X] into pre-start src[s-X:s]
    d = specdist(fr(e), fr(s-X), NF) + 0.5*abs(rms(fr(e),fr(e)+NF) - rms(fr(s)-NF, fr(s)))
    # also the loop start region should be similar texture to loop end
    res.append((d, round(s,2), round(e,2), round(e-s,2)))
res.sort()
seen=set()
for r in res:
    key=(round(r[3],1))
    print(tuple(round(float(v),2) for v in r))
    if len(seen)>400: break
    seen.add(len(seen))
    if len(seen)>=30: break
