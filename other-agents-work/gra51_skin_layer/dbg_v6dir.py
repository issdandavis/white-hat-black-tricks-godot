import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer, winding_batch
from skinclip import weld, vertex_normals
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); vl=L.lab[L.inv]
invB,VW,TW=weld(V,T); NB=vertex_normals(VW,TW)[invB]
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    F=ClosedField(C,TC); s,CP,dv=F.signed(V)
    inside=s<0
    # cloth outer vs inner: compare with garment... use cloth vertex normals? cloth normal orientation
    invc,CW,TW_=weld(C,TC); NC=vertex_normals(CW,TW_) 
    # normal at closest cloth face
    fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
    d,CP2,fi,reg=F.mesh.closest(V)
    # is closest face an outer face? determine outer faces of the shell by ... use garment: cast? simpler: outer face normal points away from garment interior -> compare face normal with direction from body? 
    dot_n = np.einsum('ij,ij->i', dv, fn[fi])
    dot_b = np.einsum('ij,ij->i', dv, NB)
    for comp in [0,2]:
        m=inside&(vl==comp)
        print(c,'hand comp',comp,'inside verts',m.sum(),'push dir aligns with closest cloth face normal (+ = along face normal):', np.bincount((dot_n[m]>0).astype(int),minlength=2),
              'push dir vs body normal (+ = outward from hand):', np.bincount((dot_b[m]>0).astype(int),minlength=2), 'depth mm', np.round(s[m]*1000,2).min() if m.any() else None)
