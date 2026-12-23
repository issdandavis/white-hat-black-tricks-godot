import sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
for i in sys.argv[1:]:
    x,sr=sf.read(f'{i}.wav'); x=x.mean(1) if x.ndim>1 else x
    hop=int(sr*0.01); n=len(x)//hop
    e=np.array([np.sqrt(np.mean(x[k*hop:(k+1)*hop]**2))+1e-9 for k in range(n)])
    db=20*np.log10(e); db-=db.max()
    # onset: rise > 6 dB over 30ms
    on=[]
    for k in range(3,n):
        if db[k]-db[k-3]>7 and (not on or k-on[-1]>12):
            on.append(k)
    print(i, 'dur %.1f'%(len(x)/sr), 'onsets:', ' '.join('%.2f'% (k*0.01) for k in on))
    # coarse envelope every 0.25s
    q=25; env=' '.join('%d'%db[k:k+q].max() for k in range(0,n,q))
    print('   env250ms:', env)
