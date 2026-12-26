import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from hair_build import Frame
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
cu = ob.data
n = len(cu.points)
pos = np.zeros(n*3); cu.position_data.foreach_get('vector', pos); pos=pos.reshape(-1,3)
off = [c.first_point_index for c in cu.curves] + [n]
F=Frame('Mara')
print('curves', len(cu.curves), 'obj loc', tuple(ob.location), 'scale', tuple(ob.scale))
for i in range(9000,11600,260):
    L=F.L(pos[off[i]:off[i+1]])
    print(i, 'x', np.round(L[:,0],3).tolist())
    print('   fwd', np.round(L[:,1],3).tolist())
    print('   z', np.round(L[:,2],3).tolist())
# scalp front strands
for i in range(0,9000,1500):
    L=F.L(pos[off[i]:off[i+1]])
    print('scalp', i, 'fwd', np.round(L[:,1],3).tolist(), 'z', np.round(L[:,2],3).tolist())
