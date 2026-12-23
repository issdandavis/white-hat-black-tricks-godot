import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer
from skinclip import weld
from scipy.spatial import cKDTree

def outer_faces(C, TC):
    """closed thin shell: outer wall faces have normals pointing away from the opposite wall."""
    fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.maximum(np.linalg.norm(fn,axis=1,keepdims=True),1e-20)
    fc=C[TC].mean(1)
    tr=cKDTree(fc)
    # look inward (opposite to normal) for the opposite wall at ~3 mm; and outward for opposite wall
    res=np.zeros(len(TC),bool)
    for sign,flag in [(-1,True),(1,False)]:
        pass
    din, jin = tr.query(fc - fn*0.003, k=1)
    dout, jout = tr.query(fc + fn*0.003, k=1)
    # outer face: opposite wall is on the -normal side (inside material), so din small
    return din < dout, fn, fc

if __name__=='__main__':
    D=np.load('data/jules_anim.npz')
    V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
    L=SkinLayer(V,T); vl=L.lab[L.inv]
    for c in ['Jules_Hoodie','Jules_Jeans']:
        C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
        o,fn,fc=outer_faces(C,TC)
        F=ClosedField(C,TC); s,CP,dv=F.signed(V)
        _,_,fi,_=F.mesh.closest(V)
        inside=s<0
        print(c,'outer faces',o.sum(),'/',len(TC))
        for comp in [0,2]:
            m=inside&(vl==comp)
            print('  comp',comp,'inside',int(m.sum()),'closest face outer',int(o[fi[m]].sum()),'inner',int((~o[fi[m]]).sum()))
