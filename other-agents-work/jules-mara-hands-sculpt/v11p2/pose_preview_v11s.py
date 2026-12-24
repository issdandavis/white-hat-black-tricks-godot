"""Pose a clip frame with a config, add props, render from named cameras (Blender EEVEE).
Usage: blender -b --factory-startup -P pose_preview.py -- char anim clip tn cfg.json outprefix"""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
args = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, cfg_path, outprefix = args[:6]
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip])
f0, f1 = clips[clip].frame_range
frame = f0 + (f1 - f0) * float(tn)
set_frame(frame)
axes = {s: HandAxes(arm, s) for s in 'lr'}

def apply_clav(arm, cfg):
    for s, rots in cfg.get('clav', {}).items():
        pb = arm.pose.bones.get(f'clavicle_{s}')
        if pb is None: continue
        pb.rotation_mode = 'QUATERNION'
        for ax, ang in rots:
            v = {'x': (1, 0, 0), 'y': (0, 1, 0), 'z': (0, 0, 1)}[ax]
            pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(v, math.radians(ang))
    bpy.context.view_layer.update()

def apply_cfg(cfg, phase):
    apply_clav(arm, cfg)
    for side, c in cfg.get('arms', {}).items():
        if 'wrist' in c:
            solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
        if 'fwd' in c:
            orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
        if 'fingers' in c:
            fg = c['fingers']
            set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
            for f_, sh_ in fg.get('shift', {}).items():
                from mathutils import Vector as _V, Matrix as _M
                bpy.context.view_layer.update()
                for j_ in (1,):
                    pb_ = arm.pose.bones['%s_0%d_%s' % (f_, j_, side)]
                    mw_ = arm.matrix_world @ pb_.matrix
                    mw_.translation = mw_.translation + _V(sh_)
                    pb_.matrix = arm.matrix_world.inverted() @ mw_
                    bpy.context.view_layer.update()

apply_cfg(cfg, float(tn))
# freeze the pose: disconnect the action so render depsgraph evaluation doesn't restore it
_basis = {pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis = _basis[pb.name]
bpy.context.view_layer.update()
# lowest skin point of each hand (evaluated)
dg = bpy.context.evaluated_depsgraph_get()
be = body.evaluated_get(dg); mev = be.to_mesh()
vg = {g.index: g.name for g in body.vertex_groups}
low = {}
for side in 'lr':
    zs = []
    for v in body.data.vertices:
        w = sum(g.weight for g in v.groups if vg.get(g.group,'').endswith('_'+side) and any(k in vg.get(g.group,'') for k in ['hand','index','middle','ring','pinky','thumb']))
        if w > 0.5:
            zs.append(npv(be.matrix_world @ mev.vertices[v.index].co))
    Z = np.array(zs)
    k = np.argsort(Z[:,2])[:6]
    low[side] = [np.round(Z[i], 3).tolist() for i in k]
print("LOWEST", json.dumps(low))
rep = {}
for side in 'lr':
    rep[side] = {f: np.round(bone_pos(arm, f'{f}_03_{side}', True), 3).tolist() for f in FINGERS}
    rep[side]['wrist'] = np.round(bone_pos(arm, f'hand_{side}'), 3).tolist()
    fwd, palm, acr = axes[side].posed(arm)
    rep[side]['fwd'] = np.round(fwd, 2).tolist(); rep[side]['palm'] = np.round(palm, 2).tolist()
print("TIPS", json.dumps(rep))

def mat(col, rough=0.7, metal=0.0, emit=None):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1.5
    return m

def box(size, loc, col, rot=(0,0,0), **kw):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.scale = size; o.rotation_euler = rot
    o.data.materials.append(mat(col, **kw))
    return o

# props defined in BLENDER coords. Godot (x,y,z) -> Blender (x, -z, y)
props = cfg.get('props', [])
for p in props:
    if p['type'] == 'desk':
        # desk top centered at godot (x, 0.74, z) size (1.25, .05, .62)
        x, z = p.get('x', 0.0), p.get('z', 0.56)
        box((1.25, 0.62, 0.05), (x, -z, 0.74), (0.44, 0.30, 0.19))
        for lx in (-0.56, 0.56):
            for lz in (-0.26, 0.26):
                box((0.05, 0.05, 0.74), (x+lx, -(z+lz), 0.37), (0.18, 0.19, 0.22))
        # laptop base
        box((0.36, 0.24, 0.018), (x, -(z-0.06), 0.774), (0.18, 0.20, 0.23), rough=0.35, metal=0.6)
        # keys: grid of small keys on the base top
        if p.get('keys', True):
            for r in range(4):
                for c_ in range(12):
                    kx = x - 0.155 + c_ * 0.0282
                    ky_g = (z - 0.06) + 0.085 - r * 0.027   # godot z
                    box((0.024, 0.022, 0.004), (kx, -ky_g, 0.785), (0.08, 0.085, 0.095), rough=0.5)
        ang = math.radians(-16.0)
        # screen: godot rotation x -16 around x axis. In blender rotation about X is same sign? 
        box((0.36, 0.015, 0.23), (x, -(z+0.07), 0.885), (0.14, 0.16, 0.19), rot=(math.radians(16.0), 0, 0), rough=0.35)
        box((0.33, 0.005, 0.20), (x, -(z+0.061), 0.885), (0.18, 0.78, 0.92), rot=(math.radians(16.0), 0, 0), emit=(0.16, 0.72, 0.88))
    elif p['type'] == 'chair':
        x, z = p.get('x', 0.0), p.get('z', -0.05)
        wood = (0.36, 0.24, 0.16); dark = (0.16, 0.17, 0.20)
        box((0.48, 0.46, 0.05), (x, -(z-0.02), 0.45), wood)
        box((0.46, 0.05, 0.48), (x, -(z-0.23), 0.70), wood)
        for sx in (-0.20, 0.20):
            for sz in (-0.20, 0.18):
                box((0.045, 0.045, 0.45), (x+sx, -(z+sz), 0.225), dark)
    elif p['type'] == 'phone':
        # phone attached relative to hand: compute from evaluated bones
        pass
    elif p['type'] == 'floor':
        box((12, 12, 0.08), (0, 0, -0.04), (0.30, 0.31, 0.34))

# phone placement
for p in props:
    if p['type'] == 'phone':
        side = p.get('side', 'r')
        fwd, palm, acr = axes[side].posed(arm)
        # phone center: offset from palm center along palm normal by thickness/2 + palm depth
        hand = bone_pos(arm, f'hand_{side}')
        mid = bone_pos(arm, f'middle_01_{side}')
        pc = hand * 0.35 + mid * 0.65
        off = p.get('offset', [0, 0, 0])
        center = pc + palm * p.get('dist', 0.022) + np.array(off)
        # orientation: phone long axis along 'up' given, screen faces palm? screen faces toward palm normal (outward from palm)
        L, Wd, T = p.get('size', [0.150, 0.072, 0.008])
        up = unit(p.get('up', fwd))
        n = unit(palm - up * np.dot(palm, up))
        x = np.cross(up, n)
        R = np.column_stack([x, up, n])  # local x width, y length, z thickness (screen faces +n)
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.active_object
        o.scale = (Wd, L, T)
        from mathutils import Matrix
        M = Matrix.Identity(4)
        for i in range(3):
            for j in range(3):
                M[i][j] = R[i][j]
        M.translation = Vector(center)
        o.matrix_world = M
        o.data.materials.append(mat((0.05, 0.05, 0.06), rough=0.3, metal=0.5))
        # screen
        bpy.ops.mesh.primitive_cube_add(size=1)
        s = bpy.context.active_object
        s.scale = (Wd - 0.006, L - 0.008, 0.001)
        M2 = M.copy(); M2.translation = Vector(center + n * (T/2 + 0.0005))
        s.matrix_world = M2
        s.data.materials.append(mat((0.2, 0.6, 0.8), rough=0.2, emit=(0.15, 0.55, 0.8)))
        print("PHONE center", np.round(center, 3), "n", np.round(n, 2), "up", np.round(up, 2))

# lights & world
center = Vector(cfg.get('look', [0, -0.4, 0.85]))
def light(loc, energy, size=0.5, color=(1,1,1)):
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new('L', ld); bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (center - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
import os
if os.environ.get('LIGHT', 'soft') == 'hard':
    # hard directional key approximating the Godot verify rig (DirectionalLight key energy 1.12, rotation -34,-32)
    def sun(rot, energy, color=(1,1,1), angle=0.01):
        ld = bpy.data.lights.new('S', 'SUN'); ld.energy = energy; ld.color = color; ld.angle = angle
        lo = bpy.data.objects.new('S', ld); bpy.context.scene.collection.objects.link(lo)
        lo.rotation_euler = rot
    import math as _m
    sun((_m.radians(56), 0, _m.radians(-32)), 3.0, (1.0, 0.95, 0.88))
    sun((_m.radians(75), 0, _m.radians(55)), 1.0, (0.80, 0.88, 1.0))
    w_strength = 0.5
else:
    light((1.2, -1.8, 2.2), 250, 1.5, (1.0, 0.95, 0.88))
    light((-1.6, -1.2, 1.6), 90, 1.5, (0.85, 0.9, 1.0))
    light((0, 1.5, 2.2), 120, 1.0)
    w_strength = 0.6
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = w_strength
bpy.context.scene.world = w
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 960; sc.render.resolution_y = 640
sc.view_settings.view_transform = 'AgX'
for ci, cam in enumerate(cfg.get('cams', [])):
    cd = bpy.data.cameras.new('cam'); cd.lens = cam.get('lens', 50)
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co)
    co.location = cam['pos']
    co.rotation_euler = (Vector(cam['look']) - Vector(cam['pos'])).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    sc.render.filepath = f"{outprefix}_{cam.get('name', ci)}.png"
    bpy.ops.render.render(write_still=True)
    print("RENDERED", sc.render.filepath)
    bpy.data.objects.remove(co, do_unlink=True)
