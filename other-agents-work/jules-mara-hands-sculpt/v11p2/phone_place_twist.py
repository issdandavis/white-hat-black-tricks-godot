"""Place phone prop in Mara's right palm (palm-up cradle) using evaluated hand geometry; optionally render.
Usage: blender -b --factory-startup -P phone_place.py -- char anim clip tn cfg.json outprefix|- [render]"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
args = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, cfg_path, outprefix = args[:6]
do_render = len(args) > 6
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
set_frame(f0 + (f1 - f0) * float(tn))
axes = {s: HandAxes(arm, s) for s in 'lr'}
for side, c in cfg.get('arms', {}).items():
    if 'wrist' in c: solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg = c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
        for f, a in fg.get('spread', {}).items():
            pb = arm.pose.bones[f'{f}_01_{side}']; pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((0,0,1), math.radians(a))
        for f, a in fg.get('twist', {}).items():
            for j in fg.get('twist_joints', [1, 2, 3]):
                pb = arm.pose.bones[f'{f}_0{j}_{side}']; pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((0, 1, 0), math.radians(a))
        bpy.context.view_layer.update()
_b = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action = None
for pb in arm.pose.bones: pb.matrix_basis = _b[pb.name]
bpy.context.view_layer.update()

def mat(col, rough=0.7, metal=0.0, emit=None):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1.2
    return m
def box(size, loc, col, **kw):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = size; o.data.materials.append(mat(col, **kw)); return o

side = 'r'
fwd, palm, acr = axes[side].posed(arm)
fwd = unit(fwd); palm = unit(palm)
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); mev = be.to_mesh()
P = np.array([npv(be.matrix_world @ v.co) for v in mev.vertices])
vg = {g.index: g.name for g in body.vertex_groups}
def wsum(v, keys):
    return sum(g.weight for g in v.groups if any(k in vg.get(g.group, '') for k in keys) and vg.get(g.group, '').endswith('_' + side))
palm_idx = [v.index for v in body.data.vertices if wsum(v, ['hand']) > 0.6]
fing_idx = [v.index for v in body.data.vertices if wsum(v, ['index_01','middle_01','ring_01','pinky_01','index_02','middle_02','ring_02','pinky_02']) > 0.6]
thumb_idx = [v.index for v in body.data.vertices if wsum(v, ['thumb']) > 0.5]
Q = P[palm_idx + fing_idx]
pc = P[palm_idx].mean(0)
# palm surface height along palm normal: use palm-side vertices (those above median)
h = (Q - pc) @ palm
surf = np.percentile(h, 97)
ph = cfg.get('phone', {})
L, Wd, T = ph.get('size', [0.150, 0.072, 0.008])
up = unit(ph.get('up', fwd))
n = unit(palm - up * np.dot(palm, up))
x = np.cross(up, n)
center = pc + palm * (surf + T / 2 + ph.get('gap', 0.001)) + np.array(ph.get('offset', [0, 0, 0]))
# shift along up so phone sits over palm+fingers
center = center + up * ph.get('slide', 0.03)
R = np.column_stack([x, up, n])
M = Matrix.Identity(4)
for i in range(3):
    for j in range(3):
        M[i][j] = R[i][j]
def mk(scale, M, shift, col, **kw):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object
    o.data.materials.append(mat(col, **kw))
    MM = M.copy(); MM.translation = Vector(np.array(M.translation) + shift)
    o.matrix_world = MM
    o.scale = scale
    return o
M.translation = Vector(center)
mk((Wd, L, T), M, np.zeros(3), (0.05, 0.05, 0.06), rough=0.3, metal=0.5)
mk((Wd - 0.006, L - 0.008, 0.001), M, n * (T / 2 + 0.0005), (0.2, 0.6, 0.8), rough=0.2, emit=(0.15, 0.55, 0.8))
# report: thumb tip vs phone plane; finger distances to phone back plane
def d_to_back(idx):
    return (P[idx] - (center - n * T / 2)) @ n
tt = bone_pos(arm, f'thumb_03_{side}', True)
rep = dict(center=np.round(center, 4).tolist(), n=np.round(n, 3).tolist(), up=np.round(up, 3).tolist(), palm=np.round(palm, 3).tolist(),
           thumb_tip=np.round(tt, 4).tolist(), thumb_tip_above_screen=round(float((tt - (center + n * T / 2)) @ n), 4),
           fing_max_above_back=round(float(d_to_back(fing_idx).max()), 4), palm_surf=round(float(surf), 4))
# thumb side: thumb tip lateral position relative to phone center along x
rep['thumb_tip_lateral'] = round(float((tt - center) @ x), 4)
rep['thumb_tip_along_up'] = round(float((tt - center) @ up), 4)
print('PHONEPLACE', json.dumps(rep))
box((12, 12, 0.08), (0, 0, -0.04), (0.30, 0.31, 0.34))
if do_render:
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x = 960; sc.render.resolution_y = 640
    look = Vector(center)
    def light(loc, energy, size=0.5, color=(1, 1, 1)):
        ld = bpy.data.lights.new('L', 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
        lo = bpy.data.objects.new('L', ld); sc.collection.objects.link(lo); lo.location = loc
        lo.rotation_euler = (look - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    light(look + Vector((0.8, -1.2, 1.2)), 160, 1.2, (1.0, 0.95, 0.88))
    light(look + Vector((-1.2, -0.8, 0.6)), 60, 1.2, (0.85, 0.9, 1.0))
    light(look + Vector((0, 1.2, 1.0)), 80, 1.0)
    w = bpy.data.worlds.new('w'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    sc.world = w
    for nm, d, lens in cfg.get('pcams', [('screen', n * 0.8 + Vector([0, 0, 0.0]) * 0 + n * 0.45 + np.array([0.1, 0.0, 0.12]), 60),
                                          ('side', np.array([-0.45, -0.1, 0.1]), 60),
                                          ('edge', np.cross(n, up) * -0.45 + n * 0.08, 60)]):
        d = np.asarray(d, float)
        cd = bpy.data.cameras.new('cam'); cd.lens = lens
        co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co)
        co.location = look + Vector(d)
        co.rotation_euler = (look - co.location).to_track_quat('-Z', 'Y').to_euler()
        sc.camera = co
        sc.render.filepath = f"{outprefix}_{nm}.png"
        bpy.ops.render.render(write_still=True)
        print('RENDERED', sc.render.filepath)
        bpy.data.objects.remove(co, do_unlink=True)
