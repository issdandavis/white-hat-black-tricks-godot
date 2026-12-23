import numpy as np, soundfile as sf
from scipy.signal import resample_poly, stft
x, sr = sf.read('scenes/tribute_room/_src/friend_jam_raw.wav'); m = x.mean(1)
y = resample_poly(m, 1, 2); s2 = sr//2
f, t, Z = stft(y, s2, nperseg=8192, noverlap=4096)
mag = np.abs(Z)
sel = (f>70)&(f<1000)
pk = f[sel][np.argmax(mag[sel],axis=0)]
midi = 69+12*np.log2(pk/440.0)
print('median tuning offset (semitones):', np.median(midi - np.round(midi)))
chroma = np.zeros(12)
for i,fi in enumerate(f):
    if fi<70 or fi>2000: continue
    md = 69+12*np.log2(fi/440.0)
    chroma[int(np.round(md))%12] += mag[i].sum()
names=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
chroma/=chroma.max()
print('global chroma:', {names[i]: round(float(chroma[i]),2) for i in np.argsort(-chroma)})
maj=np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); mi=np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
sc=[]
for k in range(12):
    sc.append((round(float(np.corrcoef(np.roll(maj,k),chroma)[0,1]),3), names[k]+' maj'))
    sc.append((round(float(np.corrcoef(np.roll(mi,k),chroma)[0,1]),3), names[k]+' min'))
print(sorted(sc, reverse=True)[:4])
hop=256
fr=[]
for i in range(0,len(m)-1024,hop):
    fr.append(np.abs(np.fft.rfft(m[i:i+1024]*np.hanning(1024))))
fr=np.array(fr)
flux=np.maximum(0,np.diff(np.log1p(fr),axis=0)).sum(1)
flux-=flux.mean()
ac=np.correlate(flux,flux,'full')[len(flux)-1:]
fps=sr/hop
lags=[(float(ac[int(round(60*fps/bpm))]), bpm) for bpm in range(60,181)]
print('tempo candidates', sorted(lags, reverse=True)[:6])
