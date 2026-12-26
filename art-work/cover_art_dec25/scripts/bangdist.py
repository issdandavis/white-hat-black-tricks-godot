import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
from surf import Surf
from hair_build import Frame
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
cu = ob.data
n = len(cu.points)
pos = np.zeros(n*3); cu.position_data.foreach_get('vector', pos); pos=pos.reshape(-1,3)
off = [c.first_point_index for c in cu.curves] + [n]
hair=bpy.data.objects['Mara_Hair']
Vh,Th,Nh,_=eval_mesh(hair)
SH=Surf(Vh,Th)
body=bpy.data.objects['Mara_Body']
Vs,Ts,Ns,_=eval_mesh(body)
SS=Surf(Vs,Ts)
F=Frame('Mara')
# for bang strands, for each point: distance to shell and whether inside shell
for i in list(range(9000,11600,300)):
    pts=pos[off[i]:off[i+1]]
    row=[]
    for p in pts:
        loc,nor,d=SH.closest(p)
        sgn=np.dot(p-loc, nor)
        locb,norb,db=SS.closest(p)
        sb=np.dot(p-locb, norb)
        L=F.L(p)[0]
        row.append((round(float(L[2]),3), round(float(sgn)*1000,1), round(float(sb)*1000,1)))
    print(i, row)
print('shell z', F.L(Vh)[:,2].min(), F.L(Vh)[:,2].max())
