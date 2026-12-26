import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from hair_build import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
ob = build_mara_hair()
F = Frame('Mara')
cu = ob.data
n = len(cu.points)
pos = np.zeros(n*3); cu.position_data.foreach_get('vector', pos); pos = pos.reshape(-1,3)
off = [c.first_point_index for c in cu.curves] + [n]
# strand order: scalp 9000, bangs 1690, bun 3500, fly
starts = off
L = F.L(pos)
for name, a, b in (('scalp',0,9000), ('bangs',9000,9000+1690), ('bun',10690,14190), ('fly',14190,len(cu.curves))):
    roots = np.array([L[starts[i]] for i in range(a,b)])
    tips = np.array([L[starts[i+1]-1] for i in range(a,b)])
    print(name, 'root x', roots[:,0].min().round(3), roots[:,0].max().round(3), 'root fwd', roots[:,1].min().round(3), roots[:,1].max().round(3), 'root z', np.percentile(roots[:,2],[0,10,50,90,100]).round(3))
    print('    tip z', np.percentile(tips[:,2],[0,10,50,90,100]).round(3), 'tip fwd', np.percentile(tips[:,1],[0,50,100]).round(3))
Vh = eval_mesh(bpy.data.objects['Mara_Hair'])[0]
HL = F.L(Vh)
print('shell z', HL[:,2].min().round(3), HL[:,2].max().round(3), 'front max fwd', HL[:,1].max().round(3))
