import sys, numpy as np, soundfile as sf
from scipy.signal import spectrogram
SR=44100
def load(p):
    y,sr=sf.read(p); return y
def metrics(y, label):
    m = y.mean(1); n=len(m)
    # sample-step at wrap
    d = np.abs(np.diff(m)); wrap = abs(m[0]-m[-1])
    # 5ms level profile around whole loop incl wrap: tile 3x
    z = np.concatenate([m, m, m])
    hop=int(0.005*SR)
    e = np.array([20*np.log10(np.sqrt(np.mean(z[i:i+hop]**2))+1e-12) for i in range(0, len(z)-hop, hop)])
    dl = np.abs(np.diff(e))
    # spectral flux 10ms on tiled
    hop2=int(0.01*SR)
    f,t,S = spectrogram(z, SR, nperseg=1024, noverlap=1024-hop2)
    Lb = 10*np.log10(S+1e-12)
    # band-normalize? use raw
    flux = np.sqrt(np.sum(np.diff(Lb, axis=1)**2, axis=0))
    # per-frame: time of frame difference i -> between t[i] and t[i+1]
    tt = t[1:]
    # spectral level jump over 50ms windows across time
    # locate worst events inside 2nd repetition (to include wrap once at its start and end)
    L = n/SR
    inmid = (tt > L-0.0) & (tt < 2*L)  # covers wrap at 2L too
    idx = np.argsort(flux)[::-1]
    top = []
    for i in idx:
        if L-0.3 < tt[i] < 2*L+0.3:
            top.append((round(float(tt[i] % L if tt[i] < 2*L else 0.0),2), round(float(flux[i]),0)))
        if len(top)>=4: break
    # wrap-specific flux: frames whose window spans the wrap
    wi = [i for i in range(len(tt)) if abs(tt[i]-2*L) < 0.012 or abs(tt[i]-L) < 0.012]
    wflux = max(flux[i] for i in wi)
    return dict(label=label, dur=round(L,3), wrap_step=round(float(wrap),5), median_step=round(float(np.median(d)),5), p999_step=round(float(np.percentile(d,99.9)),5),
                lvl_jump_max_5ms=round(float(dl.max()),1), lvl_jump_p99_5ms=round(float(np.percentile(dl,99)),1),
                flux_median=round(float(np.median(flux)),0), flux_p99=round(float(np.percentile(flux,99)),0), flux_max=round(float(flux.max()),0), wrap_flux=round(float(wflux),0), top_flux=top)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        print(metrics(load(p), p.split('/')[-1]))
