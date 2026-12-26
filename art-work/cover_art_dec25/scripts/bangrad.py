import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
cu = ob.data
n = len(cu.points)
rad = np.zeros(n); cu.attributes['radius'].data.foreach_get('value', rad)
pos = np.zeros(n*3); cu.position_data.foreach_get('vector', pos); pos=pos.reshape(-1,3)
off = [c.first_point_index for c in cu.curves] + [n]
for i in range(9000, 11600, 400):
    print(i, 'pts', off[i+1]-off[i], 'rad', np.round(rad[off[i]:off[i+1]], 6))
    print('   z', np.round(pos[off[i]:off[i+1],2], 4))
print('attrs', [a.name for a in cu.attributes])
print('radius domain', cu.attributes['radius'].domain)
