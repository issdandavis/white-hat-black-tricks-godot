"""Place phone prop in Mara's right palm (palm-up cradle) using evaluated hand geometry; optionally render.
Usage: blender -b --factory-startup -P phone_place.py -- char anim clip tn cfg.json outprefix|- [render]"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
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

def loc(p):
    d=np.array(p)-center
    return np.array([d@x, d@up, d@n])*1000
print('PHONE local mm: x=across width (+-%.0f), up=along length (+-%.0f), n=height; back plane n=%.1f, screen n=%.1f'%(Wd*500,L*500,-T*500,T*500))
for f in ['index','middle','ring','pinky','thumb']:
    pts=[bone_pos(arm,f'{f}_0{j}_{side}') for j in (1,2,3)]+[bone_pos(arm,f'{f}_03_{side}',True)]
    print(f, ' '.join('(%5.1f %5.1f %5.1f)'%tuple(loc(p)) for p in pts))
# skin: highest finger skin under phone footprint and where finger skin exits footprint
fi=[v.index for v in body.data.vertices if wsum(v, ['index','middle','ring','pinky']) > 0.5]
C=np.array([loc(P[i]) for i in fi])
inside=(np.abs(C[:,0])<Wd*500)&(np.abs(C[:,1])<L*500)
print('finger skin inside footprint: n max %.1f; count above back %d'%(C[inside,2].max(), (C[inside,2]>-T*500+0.5).sum()))
for f in ['index','middle','ring','pinky']:
    ii=[v.index for v in body.data.vertices if wsum(v, [f]) > 0.6]
    F=np.array([loc(P[i]) for i in ii])
    ins=(np.abs(F[:,0])<Wd*500)&(np.abs(F[:,1])<L*500)
    print(f,'skin n range %.1f..%.1f  x range %.1f..%.1f  inside footprint n max %.1f'%(F[:,2].min(),F[:,2].max(),F[:,0].min(),F[:,0].max(), F[ins,2].max() if ins.any() else float('nan')))

Hh=np.array([loc(P[i]) for i in palm_idx])
print('palm skin n max %.1f  n 95pct %.1f'%(Hh[:,2].max(), np.percentile(Hh[:,2],95)))
for f in ['index','middle','ring','pinky','thumb']:
    ii=[v.index for v in body.data.vertices if wsum(v, [f]) > 0.5]
    F=np.array([loc(P[i]) for i in ii]); U=F[:,1]
    bins=np.arange(-80,90,10)
    out=[]
    for b0 in bins:
        m=(U>=b0)&(U<b0+10)&(np.abs(F[:,0])<Wd*500+15)
        out.append('%d:%s'%(b0, '%.0f'%F[m,2].max() if m.any() else '.'))
    print(f,'top-of-skin n by up bin', ' '.join(out))

print('palm verts n>back-4:')
for i in palm_idx:
    l=loc(P[i])
    if l[2]>-4.5: print('  ', np.round(l,1), [vg[g.group] for g in body.data.vertices[i].groups if g.weight>0.3])
Hp=np.array([loc(P[i]) for i in palm_idx])
infp=(np.abs(Hp[:,0])<Wd*500)&(np.abs(Hp[:,1])<L*500)
print('palm in footprint n max', Hp[infp,2].max() if infp.any() else None, 'count', infp.sum())
