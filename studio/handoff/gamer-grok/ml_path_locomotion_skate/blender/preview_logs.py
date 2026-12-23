import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 1200; sc.render.resolution_y = 700
bpy.ops.import_scene.gltf(filepath="/workspace/ml-locomotion-skate/assets/curved_log_ramp.glb")
ramp = [o for o in bpy.context.scene.objects if o.type=='MESH']
bpy.ops.import_scene.gltf(filepath="/workspace/ml-locomotion-skate/assets/curved_log_wall.glb")
for o in bpy.context.scene.objects:
    if o.type=='MESH' and o not in ramp:
        o.location.x += 6.0
bpy.ops.mesh.primitive_plane_add(size=60, location=(3,0,-0.01))
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4; sun.rotation_euler=(math.radians(50),0,math.radians(30))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(0.6,0.7,0.8,1)
w.node_tree.nodes["Background"].inputs[1].default_value=1.0
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
for name, loc, tgt in [("preview_a",(9,-9,5),(3,2,0.8)), ("preview_b",(-6,-3,3),(1,3,1.0)), ("preview_c",(14,8,6),(6,3,0.8))]:
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath = "/workspace/ml-locomotion-skate/renders/%s.png" % name
    bpy.ops.render.render(write_still=True)
