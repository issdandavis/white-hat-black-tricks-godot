import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
for nm in ('Mara_Hair','Mara_HairBun','Mara_HairCards'):
    o=bpy.data.objects[nm]
    print(nm, 'slots', [(s.link, s.material.name if s.material else None) for s in o.material_slots])
    V,T,N,UV=eval_mesh(o)
    # normals vs outward
    c=V.mean(0)
    d=np.einsum('ij,ij->i', N, V-c)
    print('  outward normals frac', (d>0).mean().round(3))
    if UV is not None: print('  uv range', UV.min(0).round(3), UV.max(0).round(3))
    for m in o.data.materials:
        if not m: continue
        print('  mat', m.name)
        for n in m.node_tree.nodes:
            print('    ', n.type, n.name)
        b=m.node_tree.nodes.get('Principled BSDF')
        if b:
            for k in ('Base Color','Metallic','Roughness','Specular IOR Level','Coat Weight','Alpha'):
                if k in b.inputs:
                    v=b.inputs[k].default_value
                    print('     ',k, tuple(round(x,3) for x in v) if hasattr(v,'__len__') else round(v,3), 'linked', b.inputs[k].is_linked)
