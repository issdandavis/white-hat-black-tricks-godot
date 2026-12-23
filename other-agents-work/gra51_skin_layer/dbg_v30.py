import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T)
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    inv,CW,TW=weld(C,TC)
    SP=Samples(C,TC,3); P=SP.points(C)
    s,CP,fi,N,d=L.signed(P,method='rim')
    od=outward_dirs(P,s,CP,N,N)
    fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
    cen=C[TC].mean(1)
    wp=winding_batch(cen+1.5e-4*fn,CW,TW)
    nout=fn*np.where(np.abs(wp)>0.5,-1,1)[:,None]
    ins=np.where(s< -0.001)[0]
    ts=np.arange(-0.04,0.0401,0.0005)
    res={}
    for name,dirs in [('exit',od),('cloth+n',nout[SP.ti]),('cloth-n',-nout[SP.ti])]:
        Q=(P[ins][:,None,:]+ts[None,:,None]*dirs[ins][:,None,:]).reshape(-1,3)
        sq=L.signed(Q,method='rim')[0].reshape(len(ins),len(ts))
        inside=sq<0
        # from t=0 walk positive and negative until outside
        i0=np.argmin(np.abs(ts))
        dp=np.full(len(ins),np.nan); dm=np.full(len(ins),np.nan)
        for a in range(len(ins)):
            k=i0
            while k<len(ts) and inside[a,k]: k+=1
            if k<len(ts): dp[a]=ts[k]
            k=i0
            while k>=0 and inside[a,k]: k-=1
            if k>=0: dm[a]=-ts[k]
        res[name]=(dp,dm)
        print(c,name,'inside samples',len(ins),'exit dist +dir mm pct',np.round(np.nanpercentile(dp*1000,[10,50,90]),1),' -dir',np.round(np.nanpercentile(dm*1000,[10,50,90]),1), 'nan',np.isnan(dp).sum(),np.isnan(dm).sum())
    # best of +-cloth normal vs exit
    be=np.minimum(res['exit'][0],res['exit'][1])
    bn=np.minimum(np.minimum(res['cloth+n'][0],res['cloth+n'][1]),np.minimum(res['cloth-n'][0],res['cloth-n'][1]))
    print('  min exit distance along exit dir pct',np.round(np.nanpercentile(be*1000,[10,50,90]),1),' along cloth normal pct',np.round(np.nanpercentile(bn*1000,[10,50,90]),1))
