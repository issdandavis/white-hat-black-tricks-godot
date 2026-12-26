import bpy
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_art_dec25/scripts')
from common import *
from mara_hair import build_mara_hair
bpy.ops.wm.read_factory_settings(use_empty=True)
rig, objs = import_char('models/mara_src_v11fix.glb', 'Mara')
build_mara_hair()
o=bpy.data.objects['Mara_Hair']
print('attrs', [(a.name, a.domain, a.data_type) for a in o.data.attributes])
print('color attrs', [(a.name) for a in o.data.color_attributes])
m=o.data.materials[0]
b=m.node_tree.nodes.get('Principled BSDF')
print('nodes', [n.type for n in m.node_tree.nodes])
for inp in b.inputs:
    if inp.is_linked: print('linked', inp.name)
print('rough', b.inputs['Roughness'].default_value, 'spec', b.inputs['Specular IOR Level'].default_value)
# custom normals?
print('has custom normals', o.data.has_custom_normals)
# compare evaluated normals
dg=bpy.context.evaluated_depsgraph_get()
eo=o.evaluated_get(dg); me=eo.to_mesh()
print('eval custom', me.has_custom_normals, 'polys', len(me.polygons))
cn=np.array([tuple(p.normal) for p in me.polygons])
# world
R=np.array(eo.matrix_world.to_3x3())
cn=cn@R.T
cen=np.array([tuple(eo.matrix_world@p.center) for p in me.polygons])
out=np.einsum('ij,ij->i', cn, cen-cen.mean(0))
print('poly normal outward frac', (out>0).mean().round(3))
# top polys
top=cen[:,2]>1.64
print('top polys', top.sum(), 'outward', (out[top]>0).mean().round(3) if top.sum() else None)
