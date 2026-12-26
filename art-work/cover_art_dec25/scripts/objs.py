import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
for o in sorted(bpy.data.objects, key=lambda o:o.name):
    if o.type!='MESH': continue
    V,T,N,UV=eval_mesh(o)
    if len(V)==0: continue
    if V[:,2].max()<1.35: continue
    mats=[]
    for m in o.data.materials:
        if not m: continue
        b=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes else None
        extra=''
        if b:
            extra=' alpha=%.2f trans=%.2f'%(b.inputs['Alpha'].default_value, b.inputs['Transmission Weight'].default_value if 'Transmission Weight' in b.inputs else -1)
        mats.append(m.name+extra)
    print(o.name, 'hide', o.hide_render, 'z', round(V[:,2].min(),3), round(V[:,2].max(),3), 'y', round(V[:,1].min(),3), round(V[:,1].max(),3), mats)
