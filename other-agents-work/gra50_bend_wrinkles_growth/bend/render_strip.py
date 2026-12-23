"""Render a baked clip as-is (no pose override) at several times, camera aimed at a hand.
blender -b --factory-startup -P render_strip.py -- char.glb anim.glb clip cfg.json outprefix nframes [mode]
cfg: props/look as pose_preview; "track": {"bone":"hand_r", "offset":[dx,dy,dz] blender} camera follows bone;
     "cams": list; "phone": {...} phone attached to right hand.
mode: 'strip' stills, 'video' all frames of the clip (png sequence)."""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Matrix
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, cfg_path, outprefix, nfr = a[:6]
mode = a[6] if len(a) > 6 else 'strip'
nfr = int(nfr)
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
act = clips[clip]; set_action(arm, act)
f0, f1 = act.frame_range

def mat(col, rough=0.7, metal=0.0, emit=None):
    m = bpy.data.materials.new('m'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1.5
    return m
def box(size, loc, col, rot=(0,0,0), **kw):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = size; o.rotation_euler = rot
    o.data.materials.append(mat(col, **kw)); return o

axes = {s: HandAxes(arm, s) for s in 'lr'}
for p in cfg.get('props', []):
    if p['type'] == 'desk':
        x, z = p.get('x', 0.0), p.get('z', 0.56)
        box((1.25, 0.62, 0.05), (x, -z, 0.74), (0.44, 0.30, 0.19))
        for lx in (-0.56, 0.56):
            for lz in (-0.26, 0.26):
                box((0.05, 0.05, 0.74), (x+lx, -(z+lz), 0.37), (0.18, 0.19, 0.22))
        box((0.36, 0.24, 0.018), (x, -(z-0.06), 0.774), (0.18, 0.20, 0.23), rough=0.35, metal=0.6)
        for r in range(4):
            for c_ in range(12):
                box((0.024, 0.022, 0.004), (x - 0.155 + c_ * 0.0282, -((z - 0.06) + 0.085 - r * 0.027), 0.785), (0.08, 0.085, 0.095), rough=0.5)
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
    elif p['type'] == 'floor':
        box((12, 12, 0.08), (0, 0, -0.04), (0.30, 0.31, 0.34))

phone_objs = []
if 'phone' in cfg:
    set_frame(f0 + (f1 - f0) * 0.5)
    ph = cfg['phone']; side = 'r'
    fwd, palm, acr = axes[side].posed(arm)
    hand = bone_pos(arm, f'hand_{side}'); mid = bone_pos(arm, f'middle_01_{side}')
    pc = hand * 0.35 + mid * 0.65 + fwd * ph.get('slide', 0.0)
    center = pc + palm * ph.get('dist', 0.022) + np.array(ph.get('offset', [0, 0, 0]))
    L, Wd, T = ph.get('size', [0.150, 0.072, 0.008])
    up = unit(fwd); n = unit(palm - up * np.dot(palm, up)); x = np.cross(up, n)
    R = np.column_stack([x, up, n])
    def mk(scale, shift, col, **kw):
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.active_object; o.scale = scale
        M = Matrix.Identity(4)
        for i in range(3):
            for jj in range(3): M[i][jj] = R[i][jj]
        M.translation = Vector(center + shift); o.matrix_world = M
        o.data.materials.append(mat(col, **kw)); return o
    phone_objs.append(mk((Wd, L, T), np.zeros(3), (0.05, 0.05, 0.06), rough=0.3, metal=0.5))
    phone_objs.append(mk((Wd - 0.006, L - 0.008, 0.001), n * (T/2 + 0.0005), (0.2, 0.6, 0.8), rough=0.2, emit=(0.15, 0.55, 0.8)))
    # parent phone to the hand bone so it follows the hand
    hb = arm.pose.bones['hand_r']
    for o in phone_objs:
        mw = o.matrix_world.copy()
        o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'hand_r'
        bpy.context.view_layer.update()
        o.matrix_world = mw

center = Vector(cfg.get('look', [0, -0.4, 0.85]))
def light(loc, energy, size=0.5, color=(1,1,1)):
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new('L', ld); bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (center - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light((1.2, -1.8, 2.2), 250, 1.5, (1.0, 0.95, 0.88))
light((-1.6, -1.2, 1.6), 90, 1.5, (0.85, 0.9, 1.0))
light((0, 1.5, 2.2), 120, 1.0)
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
bpy.context.scene.world = w
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'
sc.display.shading.color_type = 'TEXTURE'
sc.display.shading.show_shadows = True
sc.display.shading.show_cavity = True
sc.render.resolution_x = cfg.get('res', [640, 420])[0]; sc.render.resolution_y = cfg.get('res', [640, 420])[1]
sc.view_settings.view_transform = 'AgX'

def place_cam(cam, f):
    cd = bpy.data.cameras.new('cam'); cd.lens = cam.get('lens', 50)
    co = bpy.data.objects.new('cam', cd); sc.collection.objects.link(co)
    pos = np.array(cam['pos'], float); look = np.array(cam['look'], float)
    if 'track' in cam:
        set_frame(f0 + (f1 - f0) * cam.get('ref', 0.5))
        ref = bone_pos(arm, cam['track'], cam['track'].split('_')[0] in ('index','middle','ring','pinky','thumb'))
        set_frame(f)
        cur = bone_pos(arm, cam['track'])
        d = cur - ref
        pos = pos + d; look = look + d
    co.location = pos
    co.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    sc.camera = co
    return co

if mode == 'strip':
    frames = [f0 + (f1 - f0) * i / max(nfr - 1, 1) for i in range(nfr)]
else:
    frames = list(np.arange(f0, f1 + 1e-6, 1.0))
for cam in cfg['cams']:
    for i, f in enumerate(frames):
        set_frame(f)
        co = place_cam(cam, f)
        sc.render.filepath = f"{outprefix}_{cam['name']}_{i:02d}.png"
        bpy.ops.render.render(write_still=True)
        print("RENDERED", sc.render.filepath, "frame", round(f, 2))
        bpy.data.objects.remove(co, do_unlink=True)
