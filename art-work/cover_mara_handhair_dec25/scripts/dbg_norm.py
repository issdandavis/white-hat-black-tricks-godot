import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/scripts')
import hand_hair as H
bpy.ops.wm.open_mainfile(filepath=H.HERE + '/work/dbg.blend')
from hair_build import Frame
F = Frame('Mara')
cp = bpy.data.objects['Mara_HandCap']
dg = bpy.context.evaluated_depsgraph_get()
eo = cp.evaluated_get(dg); em = eo.to_mesh()
M = eo.matrix_world
cen = np.array([0, -0.06, 1.558])
out_cnt = 0; in_cnt = 0
zs_out = []; zs_in = []
for p in em.polygons:
    c = np.array(M @ p.center); n = np.array(M.to_3x3() @ p.normal)
    if np.dot(n, c - cen) > 0: out_cnt += 1; zs_out.append(c[2])
    else: in_cnt += 1; zs_in.append(c[2])
print('outward', out_cnt, 'inward', in_cnt)
if zs_out: print('out z', min(zs_out), max(zs_out))
if zs_in: print('in z', min(zs_in), max(zs_in))
# body scalp material?
body = bpy.data.objects['Mara_Body']
print('body mats', [m.name for m in body.data.materials])
