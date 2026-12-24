import bpy, sys, math
from mathutils import Vector
A = sys.argv[sys.argv.index('--')+1:]
char, clip, tn, out, mode = A[0], A[1], float(A[2]), A[3], A[4]
ANIMDIR = '/workspace/jules-mara-hands-sculpt/godot_v11/assets/'
BLEND = A[8] if len(A) > 8 else None
side = A[5] if len(A) > 5 else 'r'
off = [float(x) for x in A[6].split(',')] if len(A) > 6 else [-0.18, 0.14, 0.32]
tgt = [float(x) for x in A[7].split(',')] if len(A) > 7 else [0.02, -0.02, 0.03]
bpy.ops.wm.read_factory_settings(use_empty=True)
if BLEND:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
else:
    bpy.ops.import_scene.gltf(filepath=A[0] + '.glb')
arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
arm = arms[0]
before = set(bpy.data.actions)
bpy.ops.import_scene.gltf(filepath=ANIMDIR + '%s_tasks_cutscenes_v10.glb' % A[0])
acts = [a for a in bpy.data.actions if a not in before]
act = [a for a in acts if a.name.split('|')[-1] == clip or a.name == clip]
print('ACTIONS', [a.name for a in acts][:20])
act = act[0]
if arm.animation_data is None: arm.animation_data_create()
arm.animation_data.action = act
try:
    arm.animation_data.action_slot = act.slots[0]
except Exception as e:
    print('slot', e)
f0, f1 = act.frame_range
bpy.context.scene.frame_set(int(round(f0 + (f1 - f0) * tn)))
bpy.context.view_layer.update()
# remove imported anim objects duplicates? keep
pb = arm.pose.bones['hand_' + side]
hw = arm.matrix_world @ pb.head
print('HAND', tuple(round(x, 4) for x in hw))
def g2b(v):  # Godot (x,y,z) -> Blender
    return Vector((v[0], -v[2], v[1]))
cam_loc = hw + g2b(off)
cam_tgt = hw + g2b(tgt)
cd = bpy.data.cameras.new('c'); cd.sensor_fit = 'VERTICAL'; cd.angle_y = math.radians(34.0)
cam = bpy.data.objects.new('c', cd); bpy.context.scene.collection.objects.link(cam)
cam.location = cam_loc
d = cam_tgt - cam_loc
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.scene.camera = cam
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1280; sc.render.resolution_y = 720
sc.eevee.taa_render_samples = 32
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.28, 0.30, 0.34, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.8
hw = hw  # hand position
def area(loc, energy, size, color):
    ld = bpy.data.lights.new('L', 'AREA'); ld.energy = energy; ld.size = size; ld.color = color
    lo = bpy.data.objects.new('L', ld); sc.collection.objects.link(lo)
    lo.location = Vector(loc)
    lo.rotation_euler = (hw - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
c0 = hw + Vector((0, -0.4, -0.3))
area(c0 + Vector((1.2, -1.8, 2.2 - 0.85)), 250, 1.5, (1.0, 0.95, 0.88))
area(c0 + Vector((-1.6, -1.2, 1.6 - 0.85)), 90, 1.5, (0.85, 0.9, 1.0))
area(c0 + Vector((0, 1.5, 2.2 - 0.85)), 120, 1.0, (1, 1, 1))
if mode == 'clay':
    clay = bpy.data.materials.new('clay'); clay.use_nodes = True
    bsdf = clay.node_tree.nodes['Principled BSDF']; bsdf.inputs['Base Color'].default_value = (0.8, 0.55, 0.4, 1); bsdf.inputs['Roughness'].default_value = 0.6
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for s in o.material_slots:
                if s.material and ('Skin' in s.material.name or 'Nail' in s.material.name):
                    s.material = clay
        if o.type == 'MESH' and 'Nail' in o.name:
            o.hide_render = True
if mode == 'flat':
    for o in bpy.data.objects:
        if o.type == 'MESH' and ('Body' in o.name or 'body' in o.name):
            for p in o.data.polygons: p.use_smooth = False
sc.view_settings.view_transform = 'AgX'
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('DONE', out)
