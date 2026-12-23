import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); vl=L.lab[L.inv]
inv,VW,TW=weld(V,T)
edges=np.unique(np.sort(np.vstack([TW[:,[0,1]],TW[:,[1,2]],TW[:,[2,0]]]),axis=1),axis=0)
ln=np.linalg.norm(VW[edges[:,0]]-VW[edges[:,1]],axis=1)
print('body edge mm pct',np.percentile(ln*1000,[50,90,99,100]).round(1))
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    F=ClosedField(C,TC); s=F.signed(VW)[0]
    a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
    bt=np.unique(a)
    hv=np.unique(T[bt])
    sv=F.signed(V[hv])[0]
    print(c,'overlapping body tris',len(bt),'their verts',len(hv),'verts inside cloth',int((sv<0).sum()), 'verts s mm pct',np.percentile(sv*1000,[0,25,50,75,100]).round(2))
    # edges of overlapping tris: both endpoints outside?
    tw=inv[T[bt]]
    both_out=0; any_in=0
    for t in tw:
        ss=s[t]
        if (ss>=0).all(): both_out+=1
        else: any_in+=1
    print('   overlapping body tris with all 3 corners outside cloth solid:',both_out,' with some corner inside:',any_in)
    # cloth triangles involved: are they long?
    ct=np.unique(b)
    el=np.linalg.norm(C[TC[ct][:,1]]-C[TC[ct][:,0]],axis=1)
    print('   overlapping cloth tris',len(ct),'edge mm median',round(np.median(el)*1000,1))
