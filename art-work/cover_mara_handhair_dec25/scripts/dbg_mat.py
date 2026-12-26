import bpy, sys
import numpy as np
sys.path.append('/workspace/college-hacker-game/art-work/cover_mara_handhair_dec25/scripts')
import hand_hair as H
bpy.ops.wm.open_mainfile(filepath=H.HERE + '/work/dbg.blend')
from hair_build import Frame
F = Frame('Mara')
cp = bpy.data.objects['Mara_HandCap']
print('mods', [(m.name, m.type) for m in cp.modifiers], 'mats', len(cp.data.materials))
me = cp.data
print('attrs', [(a.name, a.domain, a.data_type) for a in me.attributes])
print('uv', [u.name for u in me.uv_layers], 'vcols', [c.name for c in me.color_attributes])
m = cp.data.materials[0]
for n in m.node_tree.nodes:
    print('node', n.type, n.name)
for l in m.node_tree.links:
    print('link', l.from_node.name, l.from_socket.name, '->', l.to_node.name, l.to_socket.name)
b = m.node_tree.nodes['Principled BSDF']
for inp in b.inputs:
    if not inp.is_linked:
        try:
            v = inp.default_value
            if hasattr(v, '__len__'): v = tuple(round(x,3) for x in v)
            print('  ', inp.name, v)
        except Exception as e:
            pass
# face materials and normals of top faces
from collections import Counter
print('mat idx', Counter(p.material_index for p in me.polygons))
dg = bpy.context.evaluated_depsgraph_get()
eo = cp.evaluated_get(dg); em = eo.to_mesh()
print('eval polys', len(em.polygons), 'eval mats', [x.name if x else None for x in em.materials])
# top vertices
V = np.array([tuple(eo.matrix_world @ v.co) for v in em.vertices])
top = V[:,2].argmax()
print('top vert', V[top])
mode = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else ''
if mode == 'emit':
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0.8, 0.05, 0.05, 1)
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    H.ARGS[:] = ['samples=8', 'rx=320', 'ry=370']
    H.render_views(F, 'dbg_emit', ['front'])
