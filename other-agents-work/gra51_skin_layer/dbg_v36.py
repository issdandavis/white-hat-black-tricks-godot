import numpy as np, sys
sys.path.insert(0,'.')
from solve2 import Samples
from fastlayer import SkinLayer, winding_batch
from fastsolve import outward_dirs
from skinclip import weld
D=np.load('data/jules_anim.npz')
who=sys.argv[1]; act=sys.argv[2]; fr=int(sys.argv[3]); cloths=sys.argv[4].split(',')
W_=who.capitalize()
D=np.load(f'data/{who}_anim.npz'); fi=fr-1
V=D[f'{W_}_Body|'+act][fi].astype(float); T=D[f'{W_}_Body|tris']
L=SkinLayer(V,T)
for c in cloths:
    C=D[c+'|'+act][fi].astype(float); TC=D[c+'|tris']
    inv,CW,TWc=weld(C,TC)
    fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
    cen=C[TC].mean(1)
    wp=winding_batch(cen+1.5e-4*fn,CW,TWc)
    nout=fn*np.where(np.abs(wp)>0.5,-1,1)[:,None]
    SP=Samples(C,TC,n=3) if len(sys.argv)<6 else Samples(C,TC,int(sys.argv[5]))
    P=SP.points(C)
    s,CP,fi_,N,d=L.signed(P,method='rim')
    ns=nout[SP.ti]
    viol=np.where(s<0.001)[0]
    ts=np.arange(0,0.0601,0.0005)
    res={}
    for nm,dirs in [('inward',-ns),('outward',ns)]:
        Q=(P[viol][:,None,:]+ts[None,:,None]*dirs[viol][:,None,:]).reshape(-1,3)
        sq=L.signed(Q,method='rim')[0].reshape(len(viol),len(ts))
        ok=sq>=0.0011
        # first t where ok and stays ok for next 2 samples
        dist=np.full(len(viol),np.nan)
        for a in range(len(viol)):
            for k in range(len(ts)):
                if ok[a,k] and ok[a,k:k+3].all():
                    dist[a]=ts[k]; break
        res[nm]=dist
        print(c,nm,'viol samples',len(viol),'dist mm pct',np.round(np.nanpercentile(dist*1000,[10,50,90,100]),1),'no exit within 60mm',np.isnan(dist).sum())
    # also exit along body outward dir
    od=outward_dirs(P,s,CP,N,N)
    Q=(P[viol][:,None,:]+ts[None,:,None]*od[viol][:,None,:]).reshape(-1,3)
    sq=L.signed(Q,method='rim')[0].reshape(len(viol),len(ts))
    ok=sq>=0.0011
    dist=np.full(len(viol),np.nan)
    for a in range(len(viol)):
        for k in range(len(ts)):
            if ok[a,k] and ok[a,k:k+3].all():
                dist[a]=ts[k]; break
    print(c,'body-exit-dir dist mm pct',np.round(np.nanpercentile(dist*1000,[10,50,90,100]),1),'no exit',np.isnan(dist).sum())
    np.savez(f'data/dbg_v36_{c}.npz',viol=viol,inward=res['inward'],outward=res['outward'],s=s[viol])
