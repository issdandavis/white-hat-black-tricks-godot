"""Our own low-poly skateboard (deck with kicktails and concave, trucks, wheels) placed under the board foot of the
skate_push clip, from <char>_skateboard.json (written by s10_anim.py). Exports <char>_skateboard.glb next to the blend.
Put that glb at the character's origin (same transform as the character) while jules_skate_push plays.
usage: blender -b <char>_build.blend --python s14_skateboard.py   (saves the blend)"""
import bpy, bmesh, json, math, os
from mathutils import Vector, Matrix
D = os.path.dirname(bpy.data.filepath)
rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_Rig")][0]; PRE = rig.name[:-4]; CH = PRE.lower()
J = json.load(open(os.path.join(D, CH + "_skateboard.json")))
for o in [o for o in bpy.data.objects if o.name.startswith(PRE + "_Skateboard")]:
    bpy.data.objects.remove(o)
def mat(name, col, rough, metal=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True
    P = m.node_tree.nodes["Principled BSDF"]; P.inputs["Base Color"].default_value = col
    P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal; return m
grip = mat("Skate_Grip", (0.018, 0.018, 0.02, 1), 0.95)
wood = mat("Skate_Deck", (0.30, 0.17, 0.08, 1), 0.6)      # plain maple bottom, no graphic, no logo
metal = mat("Skate_Truck", (0.55, 0.56, 0.58, 1), 0.35, 1.0)
wheel = mat("Skate_Wheel", (0.80, 0.76, 0.66, 1), 0.45)    # off-white urethane
L, W, TH = 0.80, 0.205, 0.012
bm = bmesh.new(); NU, NV = 40, 8; top = []; bot = []
for i in range(NU + 1):
    u = i / NU; x = (u - 0.5) * L
    half = W / 2 * (1 - max(0, abs(x) - (L / 2 - W / 2)) ** 2 / (W / 2) ** 2) ** 0.5 if abs(x) > L / 2 - W / 2 else W / 2
    half = max(half, 0.004)
    kick = max(0.0, abs(x) - 0.27) / (L / 2 - 0.27); zk = 0.055 * kick ** 1.6
    rt, rb = [], []
    for j in range(NV + 1):
        v = j / NV; y = (v - 0.5) * 2 * half
        zc = 0.004 * (2 * abs(v - 0.5)) ** 2          # concave
        rt.append(bm.verts.new((x, y, zk + zc + TH))); rb.append(bm.verts.new((x, y, zk + zc)))
    top.append(rt); bot.append(rb)
for i in range(NU):
    for j in range(NV):
        f = bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])); f.material_index = 0
        f = bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j])); f.material_index = 1
for i in range(NU):
    for j in (0, NV):
        a, b = (top[i][j], top[i + 1][j]), (bot[i][j], bot[i + 1][j])
        f = bm.faces.new((a[0], b[0], b[1], a[1]) if j == 0 else (a[0], a[1], b[1], b[0])); f.material_index = 1
for i in (0, NU):
    for j in range(NV):
        f = bm.faces.new((top[i][j], bot[i][j], bot[i][j + 1], top[i][j + 1]) if i == 0 else (top[i][j], top[i][j + 1], bot[i][j + 1], bot[i][j])); f.material_index = 1
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new(PRE + "_Skateboard"); bm.to_mesh(me); bm.free()
me.materials.append(grip); me.materials.append(wood)
parts = []
deck = bpy.data.objects.new(PRE + "_Skateboard", me); bpy.context.scene.collection.objects.link(deck)
def add(prim, **kw):
    getattr(bpy.ops.mesh, prim)(**kw); o = bpy.context.active_object; parts.append(o); return o
WH_R, WH_W = 0.027, 0.032
EX = min(0.04, max(0.0, J["deck_top_z"] - 0.079))   # taller trucks so the deck meets the shoe sole (real decks sit 9-12 cm up)
for sx in (-1, 1):
    xt = sx * 0.225
    o = add("primitive_cube_add", size=1, location=(xt, 0, -0.012 - EX / 2)); o.scale = (0.05, 0.05, 0.022 + EX); o.data.materials.append(metal)   # baseplate + hanger
    o = add("primitive_cylinder_add", vertices=12, radius=0.009, depth=0.205, location=(xt, 0, -0.036 - EX), rotation=(math.pi / 2, 0, 0)); o.data.materials.append(metal)  # axle
    for sy in (-1, 1):
        o = add("primitive_cylinder_add", vertices=20, radius=WH_R, depth=WH_W, location=(xt, sy * 0.09, -0.036 - EX), rotation=(math.pi / 2, 0, 0))
        o.data.materials.append(wheel)
        bev = o.modifiers.new("b", "BEVEL"); bev.width = 0.006; bev.segments = 2
for o in parts:
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    for m in o.modifiers: bpy.ops.object.modifier_apply(modifier=m.name)
    o.select_set(False)
bpy.ops.object.select_all(action="DESELECT")
for o in parts: o.select_set(True)
deck.select_set(True); bpy.context.view_layer.objects.active = deck; bpy.ops.object.join()
board = bpy.context.active_object
for p in board.data.polygons: p.use_smooth = True
# lowest wheel point to z = 0
minz = min(v.co.z for v in board.data.vertices)
for v in board.data.vertices: v.co.z -= minz
deck_top0 = max(v.co.z for v in board.data.vertices if abs(v.co.x) < 0.2)
# place: long axis along the travel direction, board foot over the front truck, deck top under the shoe sole
trav = Vector(J["travel_dir_world"]).normalized(); foot = (Vector(J["ankle_world"]) + Vector(J["ball_world"])) / 2
yaw = math.atan2(trav.y, trav.x)
centre = foot - trav * 0.14; centre.z = 0
board.matrix_world = Matrix.Translation(centre) @ Matrix.Rotation(yaw, 4, "Z")
lift = J["deck_top_z"] - deck_top0
board.location.z = max(0.0, lift)
print("BOARD", board.name, "tris", sum(len(p.vertices) - 2 for p in board.data.polygons), "deck_top0", round(deck_top0, 3),
      "target", round(J["deck_top_z"], 3), "lift", round(lift, 3), "yaw", round(math.degrees(yaw), 1))
bpy.ops.object.select_all(action="DESELECT"); board.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(D, CH + "_skateboard.glb"), export_format="GLB", use_selection=True, export_apply=True)
board.hide_render = True   # only shown by the skate renders
bpy.ops.wm.save_mainfile()
