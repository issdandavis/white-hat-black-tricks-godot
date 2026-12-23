import numpy as np, sys
sys.path.insert(0,'.')
from skinclip import weld
D=np.load('data/jules_anim.npz')
c='Jules_Hoodie'
C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
inv,CW,TW=weld(C,TC)
out=np.load('data/dbg_v44_Jules_Hoodie.npy',allow_pickle=True).item()
Z=np.load('data/dbg_v49.npz'); C1=Z['C1']
for t in [2234,2235,2239]:
    print('tri',t,'corners',TW[t])
    for v in TW[t]:
        inc=[ti for ti in out if v in TW[ti]]
        print('  corner',v,'actual move',np.round((C1-C)[np.where(inv==v)[0][0]]*1000,2),'incident overlapping tris:')
        for ti in inc:
            print('     tri',ti,'dmin',round(out[ti]['dmin']*1000,1),'dir',np.round(out[ti]['all'][0][1],2), 'vec', np.round(np.array(out[ti]['all'][0][1])*out[ti]['dmin']*1000,1))
