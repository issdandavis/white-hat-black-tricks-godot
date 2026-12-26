import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from hair_build import Frame
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
F=Frame('Mara')
for nm in ('Mara_Hair','Mara_HairBun','Mara_HairCards'):
    o=bpy.data.objects[nm]
    V,T,N,UV=eval_mesh(o)
    L=F.L(V)
    print(nm, 'n', len(V), 'x', np.round([L[:,0].min(), L[:,0].max()],3), 'fwd', np.round([L[:,1].min(), L[:,1].max()],3), 'z', np.round([L[:,2].min(), L[:,2].max()],3))
V,T,N,UV=eval_mesh(bpy.data.objects['Mara_Hair'])
L=F.L(V)
# front-most hair shell point per x bin and its z, and lowest z of front shell
for x0 in np.linspace(-0.08,0.08,17):
    sel=(np.abs(L[:,0]-x0)<0.006)&(L[:,1]>-0.02)
    if sel.sum():
        print('x', round(x0,3), 'front shell z range', round(L[sel,2].min(),3), round(L[sel,2].max(),3), 'max fwd', round(L[sel,1].max(),3))
# body forehead front
Vb,_,_,_=eval_mesh(bpy.data.objects['Mara_Body'])
B=F.L(Vb)
for z0 in np.linspace(0.02,0.11,10):
    sel=(np.abs(B[:,2]-z0)<0.004)&(np.abs(B[:,0])<0.02)&(B[:,1]>0)
    if sel.sum():
        print('forehead z', round(z0,3), 'fwd', round(B[sel,1].max(),3))
