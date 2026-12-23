"""Extract the right hand + wrist from the CC0 MakeHuman/MPFB base mesh.
Run: cd /workspace/graphy_mesh_toolkit && /workspace/gamedev/bin/blender -b -P scripts/extract_mpfb_hand.py
Writes reference_mesh/mpfb_base_hand_r.obj / .blend and a joint JSON.
The base mesh is MakeHuman system data (CC0). The MPFB add-on code (GPL) is only used as a tool.
"""
import bpy, bmesh, json, os
import numpy as np
ROOT = '/workspace/graphy_mesh_toolkit'
OUT = os.path.join(ROOT, 'reference_mesh')
for _o in list(bpy.data.objects): bpy.data.objects.remove(_o, do_unlink=True)  # don't reset prefs: that unloads MPFB
bpy.ops.mpfb.create_human()
human = bpy.data.objects['Human']
me = human.data
gi = {g.name: g.index for g in human.vertex_groups}
body_idx = set()
for v in me.vertices:
    for g in v.groups:
        if g.group == gi['body']:
            body_idx.add(v.index)

def jc(name):
    idx = [v.index for v in me.vertices for g in v.groups if g.group == gi[name]]
    return np.mean([tuple(me.vertices[i].co) for i in idx], axis=0)

wrist = jc('joint-r-hand')
# joints (MakeHuman finger numbering: 1 = thumb ... 5 = pinky), captured before deletion
names = {'thumb': 1, 'index': 2, 'middle': 3, 'ring': 4, 'pinky': 5}
joints = {'wrist': wrist.tolist(), 'wrist2': jc('joint-r-hand-2').tolist(), 'wrist3': jc('joint-r-hand-3').tolist()}
for f, n in names.items():
    joints[f] = [jc(f'joint-r-finger-{n}-{k}').tolist() for k in (1, 2, 3, 4)]

# right hand: body verts beyond the wrist joint, a little into the forearm (right side is -X)
hand_verts = [i for i in body_idx if me.vertices[i].co.x < wrist[0] + 0.035]
hv = set(hand_verts)

bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
drop = [v for v in bm.verts if v.index not in hv]
bmesh.ops.delete(bm, geom=drop, context='VERTS')
bm.to_mesh(me); bm.free()
me.update()
for o in list(bpy.data.objects):
    if o != human: bpy.data.objects.remove(o, do_unlink=True)
human.name = 'MPFB_BaseHand_R'
human.vertex_groups.clear()
for _m in list(human.modifiers): human.modifiers.remove(_m)  # MPFB mask modifier hid the body once its groups were cleared

json.dump(joints, open(os.path.join(OUT, 'mpfb_base_hand_r_joints.json'), 'w'), indent=1)
quads = sum(1 for p in me.polygons if len(p.vertices) == 4)
print('HAND verts', len(me.vertices), 'faces', len(me.polygons), 'quads', quads)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'mpfb_base_hand_r.blend'))
bpy.context.view_layer.objects.active = human; human.select_set(True)
bpy.ops.wm.obj_export(filepath=os.path.join(OUT, 'mpfb_base_hand_r.obj'), export_selected_objects=True,
                      export_materials=False, export_uv=True, export_normals=True)
print('WROTE', OUT)
