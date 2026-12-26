
import bpy, sys, numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/scripts')
from common import *
from hair_build import Frame
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/models/mara_src_v11fix.glb', 'Mara')
F = Frame('Mara')
print('frame c', F.c, 'right', F.right, 'fwd', F.fwd)
for o in sorted(objs, key=lambda o: o.name):
    if o.type != 'MESH':
        print(o.type, o.name); continue
    V,T,N,UV = eval_mesh(o)
    L = F.L(V)
    mats = [m.name for m in o.data.materials]
    print(f"{o.name:28s} v={len(V):6d} t={len(T):6d} Lmin={np.round(L.min(0),3)} Lmax={np.round(L.max(0),3)} mats={mats} parent={o.parent.name if o.parent else None}")
for nm in ('Mara_Hair','Mara_HairBun','Mara_HairCards'):
    o = bpy.data.objects.get(nm)
    if not o: continue
    for m in o.data.materials:
        print('MAT', nm, m.name, 'blend', m.surface_render_method if hasattr(m,'surface_render_method') else '')
        if m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == 'BSDF_PRINCIPLED':
                    print('   base', tuple(round(x,3) for x in n.inputs['Base Color'].default_value), 'rough', n.inputs['Roughness'].default_value)
                if n.type == 'TEX_IMAGE' and n.image:
                    img = n.image
                    px = np.array(img.pixels[:]).reshape(-1,4)
                    print('   img', img.name, img.size[:], 'mean rgba', np.round(px.mean(0),3), 'colorspace', img.colorspace_settings.name)
