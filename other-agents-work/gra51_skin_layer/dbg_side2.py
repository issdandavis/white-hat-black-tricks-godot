import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer, winding_batch
from fastgeom import TriMesh, overlap_pairs
from skinclip import weld
from dbg_sides import outer_faces
D=np.load('data/jules_anim.npz')
S=np.load('data/solved_v6s0_jules_idle_55.npz')
V0=S['V0']; V=S['V']; T=S['T']
L=SkinLayer(V0,T); vl=L.lab[L.inv]
mv=V-V0
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    o,fn,fc=outer_faces(C,TC)
    outerT=TC[o]
    invc,CW,TWo=weld(C,outerT)
    F=ClosedField(C,TC)
    s0,CP0,dv0=F.signed(V0); s1=F.signed(V)[0]
    w0=winding_batch(V0,CW,TWo); w1=winding_batch(V,CW,TWo)
    ins0=s0<0
    for comp in [0,2]:
        m=ins0&(vl==comp)
        if not m.any(): continue
        print(c,'comp',comp,'verts inside cloth before',m.sum(),
              '| inside outer-surface (garment interior) before',int((np.abs(w0[m])>0.5).sum()),'after',int((np.abs(w1[m])>0.5).sum()),
              '| still inside cloth solid after',int((s1[m]<0).sum()))
        d=mv[m]; print('    mean displacement mm',(d.mean(0)*1000).round(2),'mean |d| mm',round(np.linalg.norm(d,axis=1).mean()*1000,2),
              'mean push dir before',dv0[m].mean(0).round(2), 'mean move along push', round(np.einsum('ij,ij->i',d,dv0[m]).mean()*1000,2))
    # overlap pairs after: which side
    a,b=overlap_pairs(TriMesh(V,T),TriMesh(C,TC))
    print('  pairs after',len(a))
