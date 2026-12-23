# Quick Blender preview renders of the exported glbs (workbench/EEVEE) for shape checks.
import bpy, math, os, sys
from mathutils import Vector
HERE = "/workspace/college-hacker-game/art-work/vehicles/src"
GLB = os.path.join(HERE, "..", "glb"); OUTD = "/workspace/veh-quick"
os.makedirs(OUTD, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
names = ["bus_harbor_loop", "car_pnw_wagon", "car_compact_sedan", "car_harbor_pickup", "car_trade_van"]
x = 0
for n in names:
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, n + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    roots = [o for o in new if o.parent is None or o.parent not in new]
    for r in roots:
        r.location.x += x
    x += (7.0 if n == "bus_harbor_loop" else 5.0)
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 1600; sc.render.resolution_y = 800
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.7, 0.85, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4; sun.rotation_euler = (math.radians(50), math.radians(20), math.radians(30))
bpy.ops.mesh.primitive_plane_add(size=80, location=(8, 0, -0.001))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
def shot(name, loc, target, lens=40):
    cam.location = loc
    d = Vector(target) - Vector(loc)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    sc.render.filepath = os.path.join(OUTD, name + ".png")
    bpy.ops.render.render(write_still=True)
shot("lineup", (8, -22, 7), (8, 0, 1.2), 35)
shot("bus_front", (-6, -7, 3.2), (0, 0, 1.6), 40)
shot("cars_front", (10, -9, 3.0), (9.5, 0, 1.0), 40)
shot("lineup_rear", (8, 22, 7), (8, 0, 1.2), 35)
