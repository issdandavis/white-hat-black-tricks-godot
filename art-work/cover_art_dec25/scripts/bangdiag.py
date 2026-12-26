import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from hair_build import *
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
F = Frame('Mara')
Vh, Th, Nh, _ = eval_mesh(bpy.data.objects['Mara_Hair'])
loops = boundary_loops(Th, len(Vh))
print('loops', [len(l) for l in loops])
for li, loop in enumerate(loops):
    BL = F.L(Vh[loop])
    ang = np.arctan2(BL[:, 0], BL[:, 1])
    print('loop', li, 'z range', BL[:,2].min().round(3), BL[:,2].max().round(3))
    for a in np.linspace(-1.25, 1.25, 11):
        k = np.argmin(np.abs(ang - a))
        print('  a', round(a,2), 'pt', BL[k].round(3), 'ang', round(ang[k],2))
# cards front lower edge
Vc = eval_mesh(bpy.data.objects['Mara_HairCards'])[0]
CL = F.L(Vc)
front = CL[CL[:,1] > 0.0]
print('cards front z', np.percentile(front[:,2],[0,5,50,95,100]).round(3), 'n', len(front))
for x0 in np.arange(-0.06, 0.061, 0.02):
    m = np.abs(front[:,0]-x0)<0.01
    if m.sum(): print('  cards x', round(x0,2), 'zmin', front[m,2].min().round(3), 'zmax', front[m,2].max().round(3))
