import bpy, sys
from mathutils import Vector
args = sys.argv[sys.argv.index('--')+1:]
glb, who, out = args[0], args[1], args[2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.name == 'Icosphere': bpy.data.objects.remove(o)
rig = bpy.data.objects[who + '_Rig']
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.matrix_basis.identity()
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.light = 'STUDIO'; sc.display.shading.color_type = 'OBJECT'
sc.render.resolution_x = 600; sc.render.resolution_y = 800
cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam_d.type = 'ORTHO'; cam_d.ortho_scale = 2.0
for i, (loc, rot) in enumerate([((0, -4, 0.9), (1.5708, 0, 0)), ((4, 0, 0.9), (1.5708, 0, 1.5708))]):
    cam.location = loc; cam.rotation_euler = rot
    sc.render.filepath = out + f'_{i}.png'
    bpy.ops.render.render(write_still=True)
