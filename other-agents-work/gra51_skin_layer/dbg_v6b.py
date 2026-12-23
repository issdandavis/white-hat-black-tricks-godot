import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer
from skinclip import weld, vertex_normals
from scipy.spatial import cKDTree
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); vl=L.lab[L.inv]
for c in ['Jules_Hoodie','Jules_Jeans']:
    C=D[c+'|idle'][54].astype(float); TC=D[c+'|tris']
    F=ClosedField(C,TC); s,CP,dv=F.signed(V)
    invc,CW,TW=weld(C,TC); NC=vertex_normals(CW,TW)
    fn=np.cross(C[TC[:,1]]-C[TC[:,0]],C[TC[:,2]]-C[TC[:,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)
    fc=C[TC].mean(1)
    tree=cKDTree(fc)
    d,CP2,fi,reg=F.mesh.closest(C)  # dummy
    _,_,fi,_=F.mesh.closest(V)
    outer=np.zeros(len(TC),bool)
    # classify face: probe point slightly along face normal; if outside solid -> outer face? both sides of shell: a point just outside the material is outside solid for both outer and inner faces. Use garment interior: inner lining faces point toward body axis. Use distance to body? body doesn't include legs.
    # Use: cast from face centroid along normal; outer face: along normal goes away from garment. Determine by enclosed volume: face is outer if normal points away from the garment's central axis. Compute axis as centroid of cloth per z slice.
    # simpler: signed volume orientation; classify by comparing with radial direction from slice centroid
    cen_xy=C[:,:2].mean(0)
    rad=fc[:,:2]-cen_xy; rad/=np.linalg.norm(rad,axis=1,keepdims=True)
    outer=np.einsum('ij,ij->i',fn[:,:2],rad)>0
    inside=s<0
    for comp in [0,2]:
        m=inside&(vl==comp)
        o=outer[fi[m]]
        print(c,'comp',comp,'inside',m.sum(),'closest face outer',int(o.sum()),'inner',int((~o).sum()))
    print('  outer faces',outer.sum(),'of',len(TC))
