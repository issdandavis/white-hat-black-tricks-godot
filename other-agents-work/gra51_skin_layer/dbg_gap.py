import numpy as np, sys
sys.path.insert(0,'.')
from solve5 import ClosedField
from fastlayer import SkinLayer
from dbg_sides import outer_faces
from fastlayer import winding_batch
from skinclip import weld
D=np.load('data/jules_anim.npz')
V=D['Jules_Body|idle'][54].astype(float); T=D['Jules_Body|tris']
L=SkinLayer(V,T); vl=L.lab[L.inv]
H=D['Jules_Hoodie|idle'][54].astype(float); TH=D['Jules_Hoodie|tris']
J=D['Jules_Jeans|idle'][54].astype(float); TJ=D['Jules_Jeans|tris']
o,fn,fc=outer_faces(H,TH)
invh,CW,TWo=weld(H,TH[o])
# jeans verts: are they inside hoodie outer surface? and distance to hoodie outer
w=winding_batch(J,CW,TWo)
Fo=ClosedField(H,TH[o])
d=Fo.mesh.closest(J)[0]
print('jeans verts',len(J),'inside hoodie outer surface',int((np.abs(w)>0.5).sum()))
m=np.abs(w)>0.5
if m.any(): print('  inside ones: dist to hoodie outer mm pct',np.percentile(d[m]*1000,[0,10,50,90]).round(2))
# for hand verts inside hoodie: distance to jeans?
Fh=ClosedField(H,TH)
s=Fh.signed(V)[0]
ins=(s<0)
Fj=ClosedField(J,TJ)
sj=Fj.signed(V)[0]
print('hand verts inside hoodie',int(ins.sum()),' of them inside jeans solid',int((sj[ins]<0).sum()))
dj=Fj.mesh.closest(V[ins])[0]
print('  dist of those to jeans mm pct',np.percentile(dj*1000,[0,25,50,75,100]).round(1))
# jeans outer vs hoodie inner distance near hands
oj,fnj,fcj=outer_faces(J,TJ)
print('hoodie outer faces',o.sum(),'jeans outer',oj.sum())
