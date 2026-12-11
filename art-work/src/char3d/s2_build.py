"""Build a detailed 3D Jules from the CC0 MakeHuman base mesh (via MPFB) + our own clothes, eyes and materials.
Run: blender -b --python s2_build.py   -> writes ../../characters/3d/jules_build.blend
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
from bl_ext.user_default.mpfb.services.humanservice import HumanService
from bl_ext.user_default.mpfb.services.targetservice import TargetService
from bl_ext.user_default.mpfb.services.locationservice import LocationService

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "../../characters/3d"))
TEX = os.path.join(OUT, "textures")
os.makedirs(TEX, exist_ok=True)
sys.path.insert(0, HERE)
import mats

for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# ---------------------------------------------------------------- 1. body shape
macro = TargetService.get_default_macro_info_dict()
macro.update({"gender": 1.0, "age": 0.43, "muscle": 0.62, "weight": 0.45, "proportions": 0.75, "height": 0.62})
macro["race"] = {"african": 0.55, "caucasian": 0.30, "asian": 0.15}
h = HumanService.create_human(mask_helpers=False, macro_detail_dict=macro)
TD = LocationService.get_mpfb_data("targets")
for t, w in (("chin/chin-width-incr", 0.35), ("chin/chin-prominent-incr", 0.25), ("head/head-square", 0.35), ("mouth/mouth-lowerlip-volume-decr", 0.45),
             ("mouth/mouth-upperlip-volume-decr", 0.35), ("eyebrows/eyebrows-trans-down", 0.35), ("neck/neck-scale-horiz-incr", 0.35),
             ("nose/nose-width1-incr", 0.2), ("l-cheek-bones-incr", 0.0)):
    p = os.path.join(TD, t + ".target.gz")
    if os.path.exists(p):
        TargetService.load_target(h, p, weight=w)
TargetService.bake_targets(h)
h.name = "Jules_Body"

# ---------------------------------------------------------------- 2. face units -> expressions, blinks, visemes
UNITS = os.path.join(LocationService.get_mpfb_data("targets"), "expression", "units", "african")
unit_names = [f[:-len(".target.gz")] for f in sorted(os.listdir(UNITS)) if f.endswith(".target.gz")]
h.shape_key_add(name="Basis")
for u in unit_names:
    TargetService.load_target(h, os.path.join(UNITS, u + ".target.gz"), weight=0.0, name="u_" + u)
kb = h.data.shape_keys.key_blocks
n = len(h.data.vertices)
def arr(key):
    a = np.empty(n * 3, dtype=np.float32); key.data.foreach_get("co", a); return a.reshape(-1, 3)
basis = arr(kb["Basis"])
D = {u: arr(kb["u_" + u]) - basis for u in unit_names}
X = basis[:, 0]
# character's left is +X (MakeHuman faces -Y)
left = np.clip((X + 0.004) / 0.008, 0, 1)[:, None]
right = 1 - left

def combo(parts):
    d = np.zeros_like(basis)
    for p in parts:
        name, w = p[0], p[1]
        side = p[2] if len(p) > 2 else None
        m = left if side == "L" else right if side == "R" else 1.0
        d += D[name] * w * m
    return d

def both(stem, w):  # e.g. eyebrows-%s-up
    return [(stem % "left", w), (stem % "right", w)]

R = {}
R["exp_smirk"] = [("mouth-corner-puller", 0.95, "L"), ("mouth-upward-retraction", 0.35, "L"), ("mouth-compression", 0.3),
                  ("eye-left-slit", 0.25), ("eyebrows-right-up", 0.45), ("eyebrows-left-down", 0.2), ("nose-left-elevation", 0.2)]
R["exp_laugh"] = [("mouth-open", 0.55), ("mouth-corner-puller", 1.0), ("mouth-upward-retraction", 0.55)] + both("eye-%s-slit", 0.55) + \
                 both("eyebrows-%s-up", 0.3) + both("nose-%s-elevation", 0.35)
R["exp_shock"] = both("eye-%s-opened-up", 1.0) + both("eyebrows-%s-up", 1.0) + both("eyebrows-%s-inner-up", 0.4) + \
                 [("mouth-open", 0.85), ("mouth-pursing", 0.15), ("neck-platysma", 0.3)]
R["exp_deadpan"] = both("eye-%s-slit", 0.5) + both("eyebrows-%s-down", 0.12) + [("mouth-compression", 0.45), ("mouth-depression", 0.08)]
R["exp_worried"] = both("eyebrows-%s-inner-up", 1.0) + [("mouth-depression", 0.5), ("mouth-compression", 0.3), ("mouth-retraction", 0.2),
                   ("neck-platysma", 0.2)] + both("eye-%s-opened-up", 0.25)
R["blink_L"] = [("eye-left-closure", 1.0)]
R["blink_R"] = [("eye-right-closure", 1.0)]
V = {
 "PP": [("mouth-compression", 1.0)],
 "FF": [("mouth-open", 0.08), ("mouth-depression-retraction", 0.5), ("mouth-retraction", 0.3)],
 "TH": [("mouth-open", 0.25), ("mouth-retraction", 0.2)],
 "DD": [("mouth-open", 0.3), ("mouth-retraction", 0.3)],
 "kk": [("mouth-open", 0.35), ("mouth-retraction", 0.15)],
 "CH": [("mouth-protusion", 0.6), ("mouth-pursing", 0.3), ("mouth-open", 0.2)],
 "SS": [("mouth-retraction", 0.6), ("mouth-open", 0.08)],
 "nn": [("mouth-open", 0.2), ("mouth-retraction", 0.2)],
 "RR": [("mouth-pursing", 0.5), ("mouth-open", 0.2), ("mouth-protusion", 0.3)],
 "aa": [("mouth-open", 0.75)],
 "E":  [("mouth-open", 0.4), ("mouth-retraction", 0.5)],
 "I":  [("mouth-open", 0.2), ("mouth-retraction", 0.8), ("mouth-upward-retraction", 0.2)],
 "O":  [("mouth-open", 0.45), ("mouth-pursing", 0.8), ("mouth-protusion", 0.4)],
 "U":  [("mouth-pursing", 1.0), ("mouth-protusion", 0.7), ("mouth-open", 0.1)],
}
for k, v in V.items():
    R["viseme_" + k] = v
# raw units for animators (renamed to plain words)
RAW = {"fx_brow_inner_up": both("eyebrows-%s-inner-up", 1.0), "fx_brow_down_L": [("eyebrows-left-down", 1)], "fx_brow_down_R": [("eyebrows-right-down", 1)],
       "fx_brow_up_L": [("eyebrows-left-up", 1)], "fx_brow_up_R": [("eyebrows-right-up", 1)], "fx_eye_wide_L": [("eye-left-opened-up", 1)],
       "fx_eye_wide_R": [("eye-right-opened-up", 1)], "fx_squint_L": [("eye-left-slit", 1)], "fx_squint_R": [("eye-right-slit", 1)],
       "fx_jaw_open": [("mouth-open", 1)], "fx_smile": [("mouth-corner-puller", 1)], "fx_smile_L": [("mouth-corner-puller", 1, "L")],
       "fx_smile_R": [("mouth-corner-puller", 1, "R")], "fx_frown": [("mouth-depression", 1)], "fx_pucker": [("mouth-pursing", 1)],
       "fx_press": [("mouth-compression", 1)], "fx_sneer": both("nose-%s-elevation", 1.0)}
R.update(RAW)
for name, parts in R.items():
    k = h.shape_key_add(name=name, from_mix=False)
    k.data.foreach_set("co", (basis + combo(parts)).ravel())
    k.value = 0.0
for u in unit_names:
    h.shape_key_remove(kb["u_" + u])
print("SHAPEKEYS", len(h.data.shape_keys.key_blocks))

# ---------------------------------------------------------------- 3. real-world height 1.80 m
co = np.array([v.co for v in h.data.vertices])
body_idx = [v.index for v in h.data.vertices if any(g.group == h.vertex_groups["body"].index for g in v.groups)]
top = co[body_idx, 2].max()
s = 1.80 / top
h.scale = (s, s, s)
bpy.context.view_layer.objects.active = h
h.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
print("HEIGHT", top * s)

# ---------------------------------------------------------------- 4. rig (game_engine, 53 bones) + eye bones
rig = HumanService.add_builtin_rig(h, "game_engine", import_weights=True)
rig.name = "Jules_Rig"

def gcenter(obj, gname):
    gi = obj.vertex_groups[gname].index
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
    c = sum(pts, Vector()) / len(pts)
    return c, pts

J = {}
for g in ("joint-neck", "joint-pelvis", "joint-l-hand", "joint-r-hand", "joint-l-ankle", "joint-l-eye", "joint-r-eye", "joint-head", "joint-head-2", "joint-l-knee", "joint-mouth", "joint-l-shoulder"):
    J[g] = gcenter(h, g)[0]
eyeL_c, eyeL_pts = gcenter(h, "helper-l-eye")
eyeR_c, eyeR_pts = gcenter(h, "helper-r-eye")
eye_r = max((p - eyeL_c).length for p in eyeL_pts) * 0.98
print("JOINTS", {k: tuple(round(x, 3) for x in v) for k, v in J.items()}, "eye_r", eye_r, eyeL_c, eyeR_c)

bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode="EDIT")
eb = rig.data.edit_bones
for nm, c in (("eye.L", eyeL_c), ("eye.R", eyeR_c)):
    b = eb.new(nm)
    b.head = rig.matrix_world.inverted() @ c
    b.tail = rig.matrix_world.inverted() @ (c + Vector((0, -0.03, 0)))
    b.parent = eb["head"]
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- 5. split the helper parts off the body
def select_groups(obj, groups, thr=0.5):
    gids = {obj.vertex_groups[g].index for g in groups}
    for v in obj.data.vertices:
        v.select = any(g.group in gids and g.weight > thr for g in v.groups)

def separate(obj, groups, name):
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    select_groups(obj, groups)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.separate(type="SELECTED")
    bpy.ops.object.mode_set(mode="OBJECT")
    new = [o for o in bpy.context.selected_objects if o != obj][0]
    new.name = name
    return new

mouth = separate(h, ["helper-upper-teeth", "helper-lower-teeth", "helper-tongue"], "Jules_Mouth")
lashes = separate(h, ["helper-l-eyelashes-1", "helper-l-eyelashes-2", "helper-r-eyelashes-1", "helper-r-eyelashes-2"], "Jules_Lashes")
print("LASH_UV", len(lashes.data.uv_layers), [(round(min(l.uv.x for l in lashes.data.uv_layers[0].data),3), round(max(l.uv.x for l in lashes.data.uv_layers[0].data),3))] if lashes.data.uv_layers else None)
junk = separate(h, ["helper-l-eye", "helper-r-eye", "helper-genital", "helper-hair", "helper-skirt", "helper-tights", "JointCubes"], "junk")
bpy.data.objects.remove(junk)
# anything left that is not 'body' (joint cubes not in groups etc.)
bpy.context.view_layer.objects.active = h
bm = bmesh.new(); bm.from_mesh(h.data)
bgi = h.vertex_groups["body"].index
dl = h.data.vertices
kill = [bm.verts[i] for i in range(len(bm.verts)) if not any(g.group == bgi for g in dl[i].groups)]
bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(h.data); bm.free()
print("BODY verts", len(h.data.vertices), "mouth", len(mouth.data.vertices), "lashes", len(lashes.data.vertices))

# ---------------------------------------------------------------- 6. eyeballs (our own: UV sphere, painted iris, cornea for renders)
eye_img = bpy.data.images.load(os.path.join(TEX, "jules_eye_albedo.png")); eye_img.name = "jules_eye_albedo"
eye_objs = []
for nm, c, bone in (("Jules_Eye_L", eyeL_c, "eye.L"), ("Jules_Eye_R", eyeR_c, "eye.R")):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=eye_r, location=c, rotation=(math.radians(90), 0, 0))
    e = bpy.context.active_object; e.name = nm
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    bpy.ops.object.shade_smooth()
    e.vertex_groups.new(name=bone).add(range(len(e.data.vertices)), 1.0, "REPLACE")
    eye_objs.append(e)
    # cornea (render only): front cap, bulged
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=eye_r * 1.02, location=c, rotation=(math.radians(90), 0, 0))
    cz = bpy.context.active_object; cz.name = nm.replace("Eye", "Cornea")
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    bm = bmesh.new(); bm.from_mesh(cz.data)
    local_c = Vector((0, 0, 0))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -eye_r * 0.80], context="VERTS")
    for v in bm.verts:
        v.co.y -= (abs(v.co.y) - eye_r * 0.80) * 0.45   # bulge
    bm.to_mesh(cz.data); bm.free()
    bpy.ops.object.shade_smooth()
    cz.vertex_groups.new(name=bone).add(range(len(cz.data.vertices)), 1.0, "REPLACE")
    eye_objs.append(cz)

# ---------------------------------------------------------------- 7. clothes and hair, cut from the body surface
mesh_co = np.array([v.co for v in h.data.vertices])
nrm = np.array([v.normal for v in h.data.vertices])
Ez = (eyeL_c.z + eyeR_c.z) / 2
neck_z = J["joint-neck"].z; pelvis_z = J["joint-pelvis"].z; ankle_z = J["joint-l-ankle"].z
hand_x = abs(J["joint-l-hand"].x); knee_z = J["joint-l-knee"].z
head_pts = mesh_co[mesh_co[:, 2] > neck_z + 0.05]
yf, yb = head_pts[:, 1].min(), head_pts[:, 1].max()

def shell(name, mask_fn, offset, smooth_iter=6, keep_keys=False, solid=0.0):
    """Copy the body faces whose verts all pass mask_fn, push them out along normals."""
    bpy.ops.object.select_all(action="DESELECT")
    src = h
    new_me = src.data.copy()
    o = bpy.data.objects.new(name, new_me)
    bpy.context.collection.objects.link(o)
    for vg in src.vertex_groups:
        o.vertex_groups.new(name=vg.name)
    # copy weights
    for v in src.data.vertices:
        for g in v.groups:
            o.vertex_groups[src.vertex_groups[g.group].name].add([v.index], g.weight, "REPLACE")
    if not keep_keys and o.data.shape_keys:
        o.shape_key_clear()
    keep = mask_fn(mesh_co, nrm)
    bm = bmesh.new(); bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep[v.index]], context="VERTS")
    if isinstance(offset, (int, float)):
        for v in bm.verts:
            v.co += v.normal * offset
    else:
        for v in bm.verts:
            v.co += v.normal * offset(v.co)
    bm.to_mesh(o.data); bm.free()
    o.data.materials.clear()
    if smooth_iter:
        m = o.modifiers.new("soften", "SMOOTH"); m.factor = 0.6; m.iterations = smooth_iter
    if solid:
        m = o.modifiers.new("thick", "SOLIDIFY"); m.thickness = solid; m.offset = -1
    return o

ax = np.abs(mesh_co[:, 0])
# hoodie: hips to neck, arms to just before the wrist
def hoodie_mask(c, nn):
    z = c[:, 2]; x = np.abs(c[:, 0])
    torso = (z > pelvis_z - 0.10) & (z < neck_z + 0.012)
    return torso & (x < hand_x - 0.045)
def hoodie_off(p):
    off = 0.016
    if abs(p.x) > 0.20: off = 0.014           # arms a bit tighter
    if p.z > neck_z - 0.04: off = 0.010         # collar
    return off
hoodie = shell("Jules_Hoodie", hoodie_mask, hoodie_off, smooth_iter=10, solid=0.004)
# jeans
jeans = shell("Jules_Jeans", lambda c, nn: (c[:, 2] < pelvis_z + 0.07) & (c[:, 2] > ankle_z + 0.035) & (np.abs(c[:, 0]) < 0.24), lambda p: 0.011 + (0.009 if p.z < knee_z else 0.0) * min(1, (knee_z - p.z) / 0.15 + 0.3) if p.z < knee_z else 0.011, smooth_iter=12, solid=0.003)
# shoes
def shoe_off(p):
    return 0.012 if p.z > 0.02 else 0.016
shoes = shell("Jules_Shoes", lambda c, nn: (c[:, 2] < ankle_z + 0.05) & (np.abs(c[:, 0]) < 0.26), shoe_off, smooth_iter=4)
# flatten soles
for v in shoes.data.vertices:
    if v.co.z < 0.012: v.co.z = max(v.co.z, 0.0) * 0.3
# hair (short crop): sides and back of the head, cap covers the top
def hair_mask(c, nn):
    z, y, x = c[:, 2], c[:, 1], np.abs(c[:, 0])
    head = z > neck_z + 0.04
    ex = abs(eyeL_c.x)
    hairline = z > Ez + 0.050 + 0.004 * np.clip(1 - x / 0.04, 0, 1)            # front hairline (visible under the raised cap)
    temple = (y > eyeL_c.y + 0.022) & (z > Ez + 0.012)
    sideburn = (y > eyeL_c.y + 0.040) & (z > Ez - 0.028) & (x > 0.055)
    back = (y > (yf + yb) / 2) & (z > neck_z + 0.075)
    return head & (hairline | temple | sideburn | back)
ears_gi = h.vertex_groups["ears"].index
ear_v = np.array([any(g.group == ears_gi and g.weight > 0.3 for g in v.groups) for v in h.data.vertices])
hair = shell("Jules_Hair", lambda c, nn: hair_mask(c, nn) & ~ear_v, 0.0035, smooth_iter=2)
# cap crown: the head above a line that dips toward the back
def cap_mask(c, nn):
    z, y = c[:, 2], c[:, 1]
    thr = Ez + 0.047 - 0.06 * np.clip((y - yf) / (yb - yf), 0, 1)
    return (z > thr) & (z > neck_z + 0.05)
cap = shell("Jules_Cap", lambda c, nn: cap_mask(c, nn) & ~ear_v, 0.008, smooth_iter=6, solid=0.003)
# brim + button for the cap
fh = mesh_co[(mesh_co[:, 2] > Ez + 0.02) & (np.abs(mesh_co[:, 0]) < 0.03)]
yf_fore = fh[:, 1].min()
front = Vector((0, yf_fore, Ez + 0.049))
bm = bmesh.new()
W, Dp, NU, NV = 0.102, 0.078, 24, 6
grid = []
for i in range(NU + 1):
    row = []
    a = math.pi * i / NU
    for j in range(NV + 1):
        t = j / NV
        x = -math.cos(a) * W * (1 - 0.15 * t)
        yy = -math.sin(a) * Dp * t - 0.004
        zz = -abs(x) ** 2 * 1.8 + t * 0.004   # curve down at the sides, tilt down
        row.append(bm.verts.new((front.x + x, front.y + yy + 0.006, front.z + zz)))
    grid.append(row)
for i in range(NU):
    for j in range(NV):
        bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
me = bpy.data.meshes.new("Jules_CapBrim"); bm.to_mesh(me); bm.free()
brim = bpy.data.objects.new("Jules_CapBrim", me); bpy.context.collection.objects.link(brim)
m = brim.modifiers.new("thick", "SOLIDIFY"); m.thickness = 0.005; m.offset = 0
m = brim.modifiers.new("sub", "SUBSURF"); m.levels = 1; m.render_levels = 2
cap_top = max(v.co.z for v in cap.data.vertices)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0075, location=(0, (yf + yb) / 2 - 0.004, cap_top + 0.004))
button = bpy.context.active_object; button.name = "Jules_CapButton"; button.scale.z = 0.55

# hood roll behind the neck, tee collar, drawstrings
nk = J["joint-neck"]
bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.026, location=(0, nk.y + 0.03, nk.z - 0.005), rotation=(math.radians(-25), 0, 0))
hood = bpy.context.active_object; hood.name = "Jules_HoodRoll"
bm = bmesh.new(); bm.from_mesh(hood.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -0.02], context="VERTS")
bm.to_mesh(hood.data); bm.free()
hood.scale = (1.15, 1.0, 0.8)
bpy.ops.mesh.primitive_torus_add(major_radius=0.062, minor_radius=0.006, location=(0, nk.y - 0.004, nk.z + 0.018), rotation=(math.radians(-20), 0, 0))
collar = bpy.context.active_object; collar.name = "Jules_TeeCollar"; collar.scale = (1.05, 0.95, 1)
bm = bmesh.new(); bm.from_mesh(collar.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.035], context="VERTS")
bm.to_mesh(collar.data); bm.free()
strings = []
for sx in (-1, 1):
    p0 = Vector((sx * 0.032, nk.y - 0.085, nk.z - 0.01)); p1 = Vector((sx * 0.038, nk.y - 0.10, nk.z - 0.17))
    # place on the hoodie surface: find closest hoodie y at that height later; approximate forward offset
    mid = (p0 + p1) / 2; d = p1 - p0
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0035, depth=d.length, location=mid)
    s_ = bpy.context.active_object; s_.name = "Jules_Drawstring_" + ("L" if sx > 0 else "R")
    s_.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    strings.append(s_)

# backpack (rounded box + straps + ONE coral zip pull)
sh_z = J["joint-l-shoulder"].z
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, yb_torso := (max(mesh_co[(mesh_co[:, 2] > pelvis_z + 0.15) & (mesh_co[:, 2] < neck_z), 1]) + 0.075), sh_z - 0.19))
pack = bpy.context.active_object; pack.name = "Jules_Backpack"; pack.scale = (0.30, 0.15, 0.42)
bpy.ops.object.transform_apply(scale=True)
m = pack.modifiers.new("bev", "BEVEL"); m.width = 0.045; m.segments = 5
m = pack.modifiers.new("sub", "SUBSURF"); m.levels = 1; m.render_levels = 2
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, yb_torso + 0.085, sh_z - 0.27))
pocket = bpy.context.active_object; pocket.name = "Jules_BackpackPocket"; pocket.scale = (0.22, 0.05, 0.17)
bpy.ops.object.transform_apply(scale=True)
m = pocket.modifiers.new("bev", "BEVEL"); m.width = 0.03; m.segments = 4
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.03, yb_torso + 0.118, sh_z - 0.205))
zp = bpy.context.active_object; zp.name = "Jules_ZipPull_Coral"; zp.scale = (0.008, 0.004, 0.03)
bpy.ops.object.transform_apply(scale=True)
m = zp.modifiers.new("bev", "BEVEL"); m.width = 0.003; m.segments = 2
straps = []
for sx in (-1, 1):
    pts = [Vector((sx * 0.085, yb_torso - 0.06, sh_z - 0.03)), Vector((sx * 0.095, nk.y - 0.02, sh_z + 0.025)),
           Vector((sx * 0.105, nk.y - 0.115, sh_z - 0.05)), Vector((sx * 0.125, nk.y - 0.115, sh_z - 0.25)),
           Vector((sx * 0.13, yb_torso - 0.05, sh_z - 0.36))]
    cu = bpy.data.curves.new("strap", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1)
    sp.use_endpoint_u = True; sp.order_u = 3
    cu.bevel_depth = 0.006; cu.bevel_resolution = 1; cu.extrude = 0.018
    so = bpy.data.objects.new("Jules_Strap_" + ("L" if sx > 0 else "R"), cu); bpy.context.collection.objects.link(so)
    bpy.context.view_layer.objects.active = so; bpy.ops.object.select_all(action="DESELECT"); so.select_set(True)
    bpy.ops.object.convert(target="MESH")
    straps.append(bpy.context.active_object)

# ---------------------------------------------------------------- 8. hide body under clothes (less poke-through, fewer polys)
bm = bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table()
def covered(p):
    x, z = abs(p.x), p.z
    torso = (pelvis_z - 0.06 < z < neck_z - 0.035) and x < hand_x - 0.09
    legs = (ankle_z + 0.06 < z < pelvis_z + 0.04) and x < 0.22
    feet = z < ankle_z + 0.02 and x < 0.25
    return torso or legs or feet
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(covered(v.co) for v in f.verts)], context="FACES")
bm.to_mesh(h.data); bm.free()

# ---------------------------------------------------------------- 9. bind the extra parts to the rig
def bind(o, bone=None):
    if bone:
        o.vertex_groups.clear() if hasattr(o.vertex_groups, "clear") else None
        vg = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
        vg.add(range(len(o.data.vertices)), 1.0, "REPLACE")
    o.parent = rig
    if not any(m.type == "ARMATURE" for m in o.modifiers):
        m = o.modifiers.new("Armature", "ARMATURE"); m.object = rig
        # armature first in the stack
        while o.modifiers.find("Armature") > 0:
            bpy.context.view_layer.objects.active = o
            bpy.ops.object.modifier_move_up(modifier="Armature")
for o in (mouth, lashes, hoodie, jeans, shoes, hair, cap):
    bind(o)
for o in eye_objs:
    bind(o)
for o in (brim, button):
    bind(o, "head")
for o in (hood, collar, *strings):
    bind(o, "neck_01")
for o in (pack, pocket, zp, *straps):
    bind(o, "spine_03")

# ---------------------------------------------------------------- 9b. brow cards: shrinkwrapped strips that follow the face shape keys
def brow_card(ec, nm):
    sx = 1 if ec.x > 0 else -1
    bm = bmesh.new(); NU, NV = 24, 3; rows = []
    for i in range(NU + 1):
        t = i / NU
        dx = -0.019 + t * 0.047
        zc = ec.z + eye_r * 0.86 + 0.0008 + 0.0040 * math.sin(math.pi * min(1, t * 1.35)) - 0.004 * max(0, t - 0.75) / 0.25
        hgt = 0.0125 * (1 - 0.5 * t) + 0.003
        row = []
        for j in range(NV + 1):
            v = j / NV
            row.append(bm.verts.new((ec.x + sx * dx, ec.y - 0.06, zc - hgt / 2 + v * hgt)))
        rows.append(row)
    uv = bm.loops.layers.uv.new("UVMap")
    for i in range(NU):
        for j in range(NV):
            f = bm.faces.new((rows[i][j], rows[i + 1][j], rows[i + 1][j + 1], rows[i][j + 1]) if sx > 0 else (rows[i][j], rows[i][j + 1], rows[i + 1][j + 1], rows[i + 1][j]))
            for l in f.loops:
                ii = [r for r in range(NU + 1) if l.vert in rows[r]][0]; jj = rows[ii].index(l.vert)
                l[uv].uv = (ii / NU, jj / NV)
    me = bpy.data.meshes.new(nm); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nm, me); bpy.context.collection.objects.link(o)
    sw = o.modifiers.new("wrap", "SHRINKWRAP"); sw.target = h; sw.wrap_method = "PROJECT"; sw.use_project_y = True
    sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = 0.0016
    bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
    bpy.ops.object.modifier_apply(modifier="wrap")
    return o
brow_objs = [brow_card(eyeL_c, "Jules_Brow_L"), brow_card(eyeR_c, "Jules_Brow_R")]
# bake the body's shape keys onto the brows with a surface-deform bind
h.parent = None if False else h.parent
arm_mods = [m for m in h.modifiers if m.type == "ARMATURE"]
for m in arm_mods: m.show_viewport = False
for o in brow_objs:
    sd = o.modifiers.new("sd", "SURFACE_DEFORM"); sd.target = h
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.surfacedeform_bind(modifier="sd")
keys = [k for k in h.data.shape_keys.key_blocks[1:]]
for o in brow_objs:
    o.shape_key_add(name="Basis")
for k in keys:
    for kk in keys: kk.value = 0.0
    k.value = 1.0
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for o in brow_objs:
        ev = o.evaluated_get(dg)
        cos = [v.co.copy() for v in ev.data.vertices]
        sk = o.shape_key_add(name=k.name, from_mix=False)
        for i, c in enumerate(cos): sk.data[i].co = c
k.value = 0.0
for o in brow_objs:
    o.modifiers.remove(o.modifiers["sd"])
    # store the rest shape in the basis (surface deform at 0 = original)
for m in arm_mods: m.show_viewport = True
for o in brow_objs:
    for g in ("head",):
        o.vertex_groups.new(name=g).add(range(len(o.data.vertices)), 1.0, "REPLACE")
    bind(o)

# ---------------------------------------------------------------- 10. materials
mats.assign_all(dict(body=h, mouth=mouth, lashes=lashes, eyes=[e for e in eye_objs if "Eye" in e.name], cornea=[e for e in eye_objs if "Cornea" in e.name],
                     hoodie=hoodie, hood=hood, strings=strings, collar=collar, jeans=jeans, shoes=shoes, hair=hair, brows=brow_objs,
                     cap=[cap, brim, button], pack=[pack, pocket, *straps], zip=zp), TEX)

for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "jules_build.blend"))
print("SAVED")
