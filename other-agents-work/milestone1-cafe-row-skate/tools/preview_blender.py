
import bpy, math, os, sys
from mathutils import Vector
ROOT="/workspace/milestone1-cafe-row-skate"
files = ["cafe_row_curb_straight","cafe_row_curb_corner","cafe_row_stair_rail_set","cafe_row_waxed_ledge","harbor_wayfinding_signpost","skatepark_exit_arch_sign"]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
x = 0
cams = []
for i,f in enumerate(files):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,"assets",f+".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    col = i % 3; row = i // 3
    off = Vector((col*8.0, -row*8.0, 0))
    for o in new:
        if o.parent is None:
            o.location += off
    cams.append(off)
# ground
bpy.ops.mesh.primitive_plane_add(size=60, location=(8,-4,0))
# sun
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun","SUN"))
sun.data.energy = 4; sun.rotation_euler=(math.radians(50),0,math.radians(30))
sc.collection.objects.link(sun)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs[0].default_value=(0.6,0.7,0.9,1)
w.node_tree.nodes["Background"].inputs[1].default_value=1.0
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
sc.collection.objects.link(cam); sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'CYCLES'
sc.render.resolution_x=640; sc.render.resolution_y=480
views = [(3.2,-3.6,2.2),(3.0,-3.0,1.6),(3.6,-4.2,2.4),(3.4,-3.4,2.4),(2.2,-2.8,2.0),(6.0,-7.0,3.6)]
targets = [(0,0,0.1),(0,0,0.1),(0,0,0.7),(0,0,0.3),(0,0,1.4),(0,0,2.0)]
for i,f in enumerate(files):
    c = cams[i]
    v = views[i]
    cam.location = c + Vector(v)
    d = (c + Vector(targets[i])) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
    sc.render.filepath = f"/tmp/prev_{f}.png"
    bpy.ops.render.render(write_still=True)
print("engine", sc.render.engine)
