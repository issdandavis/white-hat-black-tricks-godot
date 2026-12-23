# usage: blender -b --factory-startup -P quick_single.py -- <glbname> <view>
import bpy, math, os, sys
from mathutils import Vector
args = sys.argv[sys.argv.index("--") + 1:]
name, view = args[0], args[1]
GLB = "/workspace/college-hacker-game/art-work/vehicles/glb"; OUTD = "/workspace/veh-quick"
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(GLB, name + ".glb"))
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x = 1200; sc.render.resolution_y = 750
w = bpy.data.worlds.new("w"); sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.7, 0.85, 1)
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
sun.data.energy = 4; sun.rotation_euler = (math.radians(50), math.radians(20), math.radians(30))
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -0.001))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
# blender coords: game +Z = -Y blender; game +X = +X blender
V = {
 "side_r": ((0, -9, 1.6), (0, 0, 1.0)),       # from game +Z side
 "side_l": ((0, 9, 1.6), (0, 0, 1.0)),
 "front": ((0, -8, 2.0), (0, 0, 0.9)),
 "rear": ((0, 8, 2.0), (0, 0, 0.9)),
 "fq": ((5, -6, 2.6), (0, 0, 0.9)),
 "rq": ((-5, 6, 2.6), (0, 0, 0.9)),
 "bus_front": ((10, 0, 2.2), (0, 0, 1.7)),
 "bus_rear": ((-10, 0, 2.2), (0, 0, 1.7)),
 "bus_side_a": ((0, -13, 2.2), (0, 0, 1.7)),
 "bus_side_b": ((0, 13, 2.2), (0, 0, 1.7)),
 "bus_fq": ((9, -8, 3.2), (0, 0, 1.6)),
}
loc, tgt = V[view]
if len(args) > 2:
    k = float(args[2]); loc = tuple(t + (l - t) * k for l, t in zip(loc, tgt))
cam.location = loc
cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 45
sc.render.filepath = os.path.join(OUTD, f"s_{name}_{view}.png")
bpy.ops.render.render(write_still=True)
