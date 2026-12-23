import sys; sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark'); sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark/v2')
from sklib import *
from fast import fast_flatten
from scipy.signal import spectrogram
src = fast_flatten(sys.modules['sklib'], hp(load(845524), 60), 0.3, 0.7, 6)
S_ = src.mean(1); hop=441
f,t,P = spectrogram(S_, SR, nperseg=2048, noverlap=2048-hop)
edges = np.geomspace(80, 18000, 25)
B = np.array([P[(f>=edges[i])&(f<edges[i+1])].sum(0) for i in range(len(edges)-1)])
Lb = 10*np.log10(B+1e-14); Lb = Lb - Lb.mean(0, keepdims=True)
def fr(x): return int(round(x*SR/hop))
def sd(a,b,n): return np.mean(np.abs(Lb[:, a:a+n]-Lb[:, b:b+n]))
def rms(a,b):
    x=S_[a*hop:b*hop]; return 20*np.log10(np.sqrt(np.mean(x**2))+1e-12)
for X in [0.2, 0.3]:
  NF=fr(X); best={}
  for s in np.arange(3.9, 6.0, 0.01):
    for e in np.arange(s+1.5, 7.80-X, 0.01):
      L=round(e-s,2)
      d = sd(fr(e), fr(s-X), NF) + 0.5*abs(rms(fr(e),fr(e)+NF)-rms(fr(s)-NF, fr(s)))
      k = round(L*2)/2
      if k not in best or d<best[k][0]: best[k]=(d, round(s,2), round(e,2), L)
  print('X',X)
  for k in sorted(best): print(' len~',k, tuple(round(float(v),2) for v in best[k]))
