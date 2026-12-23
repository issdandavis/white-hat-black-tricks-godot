
import bpy, math, os, sys
from mathutils import Vector
ROOT="/workspace/milestone1-cafe-row-skate"
args = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=60, location=(0,0,0))
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun","SUN"))
sun.data.energy = 4; sun.rotation_euler=(math.radians(50),0,math.radians(200))
sc.collection.objects.link(sun)
w = bpy.data.worlds.new("W"); sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value=(0.6,0.7,0.9,1)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x=800; sc.render.resolution_y=600
for spec in args:
    f, cx, cy, cz, tx, ty, tz = spec.split(",")
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,"assets",f+".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    cam.location = Vector((float(cx),float(cy),float(cz)))
    d = Vector((float(tx),float(ty),float(tz))) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath = f"/tmp/prev2_{f}_{cx}_{cy}.png"
    bpy.ops.render.render(write_still=True)
    for o in new: bpy.data.objects.remove(o)
