"""Build a detailed 3D Theo* (3A, the upstairs neighbor / bard of the landing) from the CC0 MakeHuman base mesh (via MPFB) + our own clothes, eyes and materials.
Run: blender -b --python s2m_build_theo.py   -> writes ../../characters/3d/theo_build.blend
Derived from s2_build.py (Jules). Same 38 face shapes, same rig, same naming pattern (<Pre>_Body etc.) so jules_face.gd works.
Look designed by Graphy 2 from npc_roster.gd (tee, shorts, long dark hair, coral shoes, gold accent) + ART_DIRECTION: PEYTON TO REVIEW.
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
macro.update({"gender": 1.0, "age": 0.47, "muscle": 0.40, "weight": 0.38, "proportions": 0.62, "height": 0.78})
macro["race"] = {"african": 0.40, "caucasian": 0.30, "asian": 0.30}
h = HumanService.create_human(mask_helpers=False, macro_detail_dict=macro)
TD = LocationService.get_mpfb_data("targets")
for t, w in (("chin/chin-prominent-incr", 0.20), ("chin/chin-width-incr", 0.15), ("head/head-oval", 0.15), ("head/head-scale-vert-incr", 0.10),
             ("eyebrows/eyebrows-trans-up", 0.05), ("nose/nose-point-width-decr", 0.10), ("nose/nose-width1-incr", 0.10),
             ("cheek/l-cheek-bones-incr", 0.15), ("cheek/r-cheek-bones-incr", 0.15), ("neck/neck-scale-vert-incr", 0.10),
             ("forehead/forehead-nubian-incr", 0.10), ("ears/l-ear-scale-incr", 0.10), ("ears/r-ear-scale-incr", 0.10),
             ("eyes/l-eye-scale-incr", 0.30), ("eyes/r-eye-scale-incr", 0.30), ("eyes/l-eye-height1-incr", 0.20), ("eyes/r-eye-height1-incr", 0.20)):
    p = os.path.join(TD, t + ".target.gz")
    if os.path.exists(p):
        TargetService.load_target(h, p, weight=w)
    else:
        print("MISSING TARGET", t)
TargetService.bake_targets(h)
h.name = "Theo_Body"

# ---------------------------------------------------------------- 2. face units -> expressions, blinks, visemes
UNITS = os.path.join(LocationService.get_mpfb_data("targets"), "expression", "units", "caucasian")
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

# ---------------------------------------------------------------- 3. real-world height 1.84 m (tall, lanky)
co = np.array([v.co for v in h.data.vertices])
body_idx = [v.index for v in h.data.vertices if any(g.group == h.vertex_groups["body"].index for g in v.groups)]
top = co[body_idx, 2].max()
s = 1.84 / top
h.scale = (s, s, s)
bpy.context.view_layer.objects.active = h
h.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
print("HEIGHT", top * s)

# ---------------------------------------------------------------- 4. rig (game_engine, 53 bones) + eye bones
rig = HumanService.add_builtin_rig(h, "game_engine", import_weights=True)
rig.name = "Theo_Rig"

def gcenter(obj, gname):
    gi = obj.vertex_groups[gname].index
    pts = [obj.matrix_world @ v.co for v in obj.data.vertices if any(g.group == gi and g.weight > 0.5 for g in v.groups)]
    c = sum(pts, Vector()) / len(pts)
    return c, pts

J = {}
for g in ("joint-neck", "joint-pelvis", "joint-l-hand", "joint-r-hand", "joint-l-ankle", "joint-l-eye", "joint-r-eye", "joint-head", "joint-head-2", "joint-l-knee", "joint-mouth", "joint-l-shoulder", "joint-l-elbow"):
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

mouth = separate(h, ["helper-upper-teeth", "helper-lower-teeth", "helper-tongue"], "Theo_Mouth")
lashes = separate(h, ["helper-l-eyelashes-1", "helper-l-eyelashes-2", "helper-r-eyelashes-1", "helper-r-eyelashes-2"], "Theo_Lashes")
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
eye_img = bpy.data.images.load(os.path.join(TEX, "theo_eye_albedo.png")); eye_img.name = "theo_eye_albedo"
eye_objs = []
for nm, c, bone in (("Theo_Eye_L", eyeL_c, "eye.L"), ("Theo_Eye_R", eyeR_c, "eye.R")):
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
# ---- Theo: grounded landing-neighbour look (roster: tee, shorts, long dark hair, coral shoes, gold accent). PEYTON TO REVIEW ----
sh_x = abs(J["joint-l-shoulder"].x); elbow_x = abs(J["joint-l-elbow"].x)
sleeve_x = sh_x + 0.62 * (elbow_x - sh_x)               # short sleeves: end about mid upper-arm
hip_z = pelvis_z + 0.02   # tucked just under the waistband (a hem at pelvis_z-0.075 showed through the crotch gap; pelvis_z+0.05 left a front waist gap because the shorts waist droops after smoothing)
print("THEO_LANDMARKS shoulder_x", round(sh_x, 3), "elbow_x", round(elbow_x, 3), "sleeve_x", round(sleeve_x, 3), "neck_z", round(neck_z, 3), "pelvis_z", round(pelvis_z, 3), "knee_z", round(knee_z, 3))
# crew-neck tee, a size too big, sage-green. hem sits at the hip.
def top_mask(c, nn):
    z = c[:, 2]; x = np.abs(c[:, 0])
    return (z > hip_z) & (z < neck_z + 0.006) & (x < sleeve_x)
def top_off(p):
    a = abs(p.x); off = 0.0135
    if a > 0.19: off = 0.0115
    if p.z < pelvis_z + 0.02: off = 0.0135 + 0.006 * min(1.0, (pelvis_z + 0.02 - p.z) / 0.08)       # hem flares a little
    if a > sleeve_x - 0.035: off = 0.0115 + 0.007 * min(1.0, (a - (sleeve_x - 0.035)) / 0.03)       # loose sleeve opening
    if p.z > neck_z - 0.035: off = 0.0085
    return off
top = shell("Theo_Top", top_mask, top_off, smooth_iter=10, solid=0.003)
# khaki shorts to just above the knee, loose, with a turned cuff
shorts_hem = knee_z + 0.075
def shorts_off(p):
    off = 0.021
    k = np.clip((shorts_hem + 0.07 - p.z) / 0.07, 0, 1)
    return off + 0.012 * k + (0.004 if p.z < shorts_hem + 0.012 else 0.0)                          # leg opening flares, hem rolls up
pants = shell("Theo_Pants", lambda c, nn: (c[:, 2] < pelvis_z + 0.10) & (c[:, 2] > shorts_hem) & (np.abs(c[:, 0]) < 0.24),
              shorts_off, smooth_iter=12, solid=0.003)
# straighten the cut edges: the body mesh rows are uneven, so the raw cut is ragged. Snap the hem rows to a clean (slightly wavy) line.
def straighten_hem(o, z_hem, band, wave=0.0035, above=False):
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    for v in bm.verts:
        if v.is_boundary and abs(v.co.z - z_hem) < band:
            ang = math.atan2(v.co.y, v.co.x)
            v.co.z = z_hem + wave * math.sin(3 * ang + 0.7)
    bm.to_mesh(o.data); bm.free(); o.data.update()
straighten_hem(top, hip_z, 0.035)
# crew neckline: snap the neck boundary to a smooth ring (a little lower at the front, higher at the back)
_ny = J["joint-neck"].y
_bm = bmesh.new(); _bm.from_mesh(top.data); _bm.verts.ensure_lookup_table()
for v in _bm.verts:
    if v.is_boundary and v.co.z > neck_z - 0.06 and abs(v.co.x) < 0.14:
        f = min(1.0, max(0.0, (_ny - 0.005 - v.co.y) / 0.050))
        v.co.z = neck_z + 0.012 - 0.026 * f ** 1.3
_bm.to_mesh(top.data); _bm.free(); top.data.update()
straighten_hem(pants, shorts_hem, 0.03)
# the front waist droops after shell-smooth: snap the top boundary up to a clean line so the tee stays tucked
straighten_hem(pants, pelvis_z + 0.11, 0.08)
# low-top canvas sneakers (shell; s9b lofts real shoes later)
def shoe_off(p):
    return 0.011 if p.z > 0.02 else 0.015
shoes = shell("Theo_Shoes", lambda c, nn: (c[:, 2] < ankle_z + 0.03) & (np.abs(c[:, 0]) < 0.26), shoe_off, smooth_iter=4)
for v in shoes.data.vertices:
    if v.co.z < 0.012: v.co.z = max(v.co.z, 0.0) * 0.3
# hair base: whole scalp under the long hair (cards on top, made in s8t_hair_theo.py); a slightly higher hairline
def hair_mask(c, nn):
    z, y, x = c[:, 2], c[:, 1], np.abs(c[:, 0])
    head = z > neck_z + 0.03
    hairline = z > Ez + 0.056 - 0.010 * np.clip(x / 0.06, 0, 1)
    temple = (y > eyeL_c.y + 0.030) & (z > Ez + 0.010)
    side = (y > eyeL_c.y + 0.050) & (z > Ez - 0.040) & (x > 0.050)
    back = (y > (yf + yb) / 2 - 0.015) & (z > neck_z + 0.02)
    return head & (hairline | temple | side | back)
ears_gi = h.vertex_groups["ears"].index
ear_v = np.array([any(g.group == ears_gi and g.weight > 0.3 for g in v.groups) for v in h.data.vertices])
hair = shell("Theo_Hair", lambda c, nn: hair_mask(c, nn) & ~ear_v, 0.0045, smooth_iter=2)
# ---- the one accent: a braided gold-yellow cord on his left wrist (and gold laces, s9t_laces.py) ----
hand_c = J["joint-l-hand"]; elb_c = J["joint-l-elbow"]
fd = (hand_c - elb_c).normalized()
cord_c = hand_c - fd * 0.030
sl = [Vector(p) for p in mesh_co if abs(np.dot(np.array(p) - np.array(cord_c), np.array(fd))) < 0.004 and (Vector(p) - cord_c).length < 0.08 and p[0] > 0]
fr = float(np.mean([((p - cord_c) - fd * (p - cord_c).dot(fd)).length for p in sl])) if sl else 0.03
print("WRIST radius", round(fr, 4), "slice verts", len(sl))
bpy.ops.mesh.primitive_torus_add(major_radius=fr + 0.0035, minor_radius=0.0030, major_segments=36, minor_segments=8, location=cord_c)
cord = bpy.context.active_object; cord.name = "Theo_WristCord"
cord.rotation_euler = fd.to_track_quat("Z", "Y").to_euler()
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
bpy.ops.mesh.primitive_torus_add(major_radius=fr + 0.0035, minor_radius=0.0030, major_segments=36, minor_segments=8, location=cord_c + fd * 0.0075)
cord2 = bpy.context.active_object; cord2.name = "Theo_WristCord2"
cord2.rotation_euler = fd.to_track_quat("Z", "Y").to_euler()
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
# a small knot bead on the back of the wrist
bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=0.0062, location=cord_c + fd * 0.004 + Vector((0, 0.0, 1)) * (fr + 0.007))
knot = bpy.context.active_object; knot.name = "Theo_WristKnot"; knot.scale = (1.0, 1.0, 0.8)
bpy.ops.object.transform_apply(scale=True)
cords = [cord, cord2, knot]
for o in cords: bpy.ops.object.shade_smooth() if False else None

# ---------------------------------------------------------------- 8. hide body under clothes (less poke-through, fewer polys)
bm = bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table()
def covered(p):
    x, z = abs(p.x), p.z
    torso = (hip_z - 0.04 < z < neck_z - 0.035) and x < sleeve_x - 0.04
    legs = (shorts_hem + 0.03 < z < pelvis_z + 0.04) and x < 0.22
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
for o in (mouth, lashes, top, pants, shoes, hair):
    bind(o)
for o in eye_objs:
    bind(o)
for o in cords:
    bind(o, "lowerarm_l")

# ---------------------------------------------------------------- 9b. brow cards: shrinkwrapped strips that follow the face shape keys
def brow_card(ec, nm):
    sx = 1 if ec.x > 0 else -1
    bm = bmesh.new(); NU, NV = 24, 3; rows = []
    for i in range(NU + 1):
        t = i / NU
        dx = -0.019 + t * 0.047
        zc = ec.z + eye_r * 0.84 + 0.0006 + 0.0046 * math.sin(math.pi * min(1, t * 1.25)) - 0.006 * max(0, t - 0.70) / 0.30
        hgt = 0.0115 * (1 - 0.50 * t) + 0.0028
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
brow_objs = [brow_card(eyeL_c, "Theo_Brow_L"), brow_card(eyeR_c, "Theo_Brow_R")]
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
P_ = mats.put
P_(h, mats.skin("Theo_Skin", "#A06E52", "#986749", "#7A433F", "#A06549"))
P_([e for e in eye_objs if "Eye" in e.name], mats.eye_mat(bpy.data.images.get("theo_eye_albedo"), "Theo_Eye"))
P_([e for e in eye_objs if "Cornea" in e.name], mats.cornea_mat("Theo_Cornea"))
P_(mouth, mats.mouth_mat("Theo_Mouth"))
lm = mats.simple("Theo_Lashes", "#14100E", 0.6); lm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.4
P_(lashes, lm)
P_(top, mats.simple("Theo_Top", "#6F8F6A", 0.9, bump_scale=900, bump_str=0.1, sheen=0.3, alt="#668560", alt_scale=8, wave=(300, "Z", 0.05)))
P_(pants, mats.simple("Theo_Pants", "#7A7154", 0.86, bump_scale=700, bump_str=0.12, sheen=0.15, alt="#6D6549", alt_scale=6, wave=(420, "DIAGONAL", 0.12)))
P_(shoes, mats.shoes_mat("Theo_Shoes", "#C4604C", "#E8E4DC"))
hm = mats.simple("Theo_Hair", "#12100F", 0.65, bump_scale=2600, bump_str=0.25, alt="#1E1A18", alt_scale=900, wave=(1400, "Z", 0.18))
hm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.08
P_(hair, hm)
P_(cords, mats.simple("Theo_GoldCord", "#D9A62A", 0.55, bump_scale=3000, bump_str=0.3))
P_(brow_objs, mats.brow_mat(TEX, "Theo_Brows", "theo_brow_rgba.png"))

for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "theo_build.blend"))
print("SAVED")
