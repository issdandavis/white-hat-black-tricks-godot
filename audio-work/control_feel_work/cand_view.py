import sys, os, numpy as np
from scipy.signal import spectrogram
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from cflib import *
from cflib import _decode
# args: out.png source:a:b ...   source = fs<ID> or k:<pack>:<name>   env HP=<hz>
HP=float(os.environ.get('HP','0'))
items=[]
for a in sys.argv[2:]:
    parts=a.split(":")
    if parts[0]=="f":
        x=_decode(parts[1]); s,e=float(parts[2]),float(parts[3]); name=parts[1].split("/")[-1]
    elif parts[0]=="k":
        x=kenney(parts[1],parts[2]); s,e=float(parts[3]),float(parts[4]); name=parts[2]
    else:
        x=fs(int(parts[0][2:])); s,e=float(parts[1]),float(parts[2]); name=parts[0]
    seg=slice_(x,s,e)
    if HP: seg=hp(seg,HP,4)
    items.append((f"{name} {s}-{e}", seg))
fig,axs=plt.subplots(len(items),2,figsize=(16,1.9*len(items)),squeeze=False)
for i,(n,x) in enumerate(items):
    t=np.arange(len(x))/SR; axs[i][0].plot(t,x,lw=0.3); axs[i][0].set_title(n,fontsize=8)
    f,tt,S=spectrogram(x,SR,nperseg=512,noverlap=448)
    D=10*np.log10(S+1e-12); D-=D.max()
    axs[i][1].pcolormesh(tt,f,D,vmin=-70,vmax=0,cmap="magma",shading="auto"); axs[i][1].set_ylim(0,8000)
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=55)
