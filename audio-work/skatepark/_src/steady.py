import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
# prints per 0.25s: level dB rel max, and HF ratio (>2kHz / total) 
i=sys.argv[1]; x,sr=sf.read(f'fs{i}.wav'); x=x.mean(1) if x.ndim>1 else x
hf=sosfilt(butter(4,2000,'hp',fs=sr,output='sos'),x)
w=int(float(__import__("os").environ.get("W","0.25"))*sr); n=len(x)//w
lev=np.array([20*np.log10(np.sqrt(np.mean(x[k*w:(k+1)*w]**2))+1e-9) for k in range(n)])
rat=np.array([10*np.log10((np.mean(hf[k*w:(k+1)*w]**2)+1e-12)/(np.mean(x[k*w:(k+1)*w]**2)+1e-12)) for k in range(n)])
lev-=lev.max()
print('t   ', ' '.join('%4.1f'%(k*w/sr) for k in range(0,n,2)))
print('lvl ', ' '.join('%4d'%lev[k] for k in range(0,n,2)))
print('hf  ', ' '.join('%4d'%rat[k] for k in range(0,n,2)))
