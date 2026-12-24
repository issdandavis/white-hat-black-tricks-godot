"""Blender EEVEE preview of hands. Usage: blender -b file_or_glb -P preview.py -- <src> <out.png> <char> <side> <view> [curl]"""
import bpy, sys, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import HandFrame
args = sys.argv[sys.argv.index('--')+1:]
src, out, char, side, view = args[:5]
curl = float(args[5]) if len(args) > 5 else 0.0
if src.endswith('.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
else:
    bpy.ops.wm.open_mainfile(filepath=src)
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
# hide non-character helper
for o in bpy.data.objects:
    if o.name.startswith('Icosphere'): o.hide_render = True
if arm.animation_data:
    arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
if curl > 0:
    for f in ['index','middle','ring','pinky']:
        for j, mul in ((1, 1.0), (2, 1.3), (3, 0.8)):
            pb = arm.pose.bones[f"{f}_0{j}_{side}"]
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Quaternion((1,0,0), math.radians(curl*mul))
bpy.context.view_layer.update()
HF = HandFrame(arm, side)
# posed positions: use evaluated? use rest for camera placement with depsgraph
dg = bpy.context.evaluated_depsgraph_get()
ae = arm.evaluated_get(dg)
def bh(n): return np.array(ae.matrix_world @ ae.pose.bones[n].head)
kn = np.mean([bh(f'{f}_01_{side}') for f in ['index','middle','ring','pinky']], axis=0)
wrist = bh(f'hand_{side}')
tip = np.array(ae.matrix_world @ ae.pose.bones[f'middle_03_{side}'].tail)
if arm.animation_data:
    arm.animation_data.action = None
for pb in arm.pose.bones:
    pb.matrix_basis.identity()
bpy.context.view_layer.update()
if curl > 0:
    center = (wrist + kn) / 2 + (kn - wrist) * 0.45
else:
    center = kn * 0.62 + tip * 0.38
center = Vector(center)
dn = Vector(HF.dorsal_n); pn = Vector(HF.palm_n)
lat_out = Vector(HF.across) * (-1.0 if side == 'l' else 1.0)  # toward pinky side
fwd = Vector(HF.fwd)
acr = Vector(HF.across)
dist = float(__import__('os').environ.get('PDIST','0.42'))
if view == 'dorsal':
    camdir = dn
elif view == 'dorsal_side':
    camdir = (dn * 0.8 + lat_out * 0.45 + fwd * 0.25).normalized()
elif view == 'palm':
    camdir = pn
elif view == 'side':
    camdir = lat_out
elif view == 'tip':
    camdir = (fwd * 0.8 + dn * 0.5).normalized()
cam = bpy.data.cameras.new('cam'); cam.lens = 70
co = bpy.data.objects.new('cam', cam); bpy.context.scene.collection.objects.link(co)
co.location = center + camdir * dist
direction = center - co.location
co.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = co
# lights
def light(name, loc, energy, size=0.5, color=(1,1,1)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new(name, ld); bpy.context.scene.collection.objects.link(lo)
    lo.location = loc
    lo.rotation_euler = (center - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
light('key', center + camdir*0.3 + Vector((0,0,0.35)) + acr*0.25, 12, 0.25, (1.0, 0.95, 0.88))
light('fill', center + camdir*0.4 - acr*0.4, 4, 0.5, (0.85, 0.9, 1.0))
light('rim', center - camdir*0.3 + Vector((0,0,0.3)), 6, 0.3)
w = bpy.data.worlds.new('w'); w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
bpy.context.scene.world = w
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 900; sc.render.resolution_y = 700
sc.view_settings.view_transform = 'AgX'
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)
