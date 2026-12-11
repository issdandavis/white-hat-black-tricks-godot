"""Build a detailed 3D Mara (cafe worker, Cafe Row) from the CC0 MakeHuman base mesh (via MPFB) + our own clothes, eyes and materials.
Run: blender -b --python s2m_build_mara.py   -> writes ../../characters/3d/mara_build.blend
Derived from s2_build.py (Jules). Same 38 face shapes, same rig, same naming pattern (<Pre>_Body etc.) so jules_face.gd works.
Look designed by Graphy 2 from the tone guide + npc_roster colours: FOR PEYTON TO CONFIRM.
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
macro.update({"gender": 0.0, "age": 0.47, "muscle": 0.5, "weight": 0.5, "proportions": 0.72, "height": 0.45})
macro["race"] = {"african": 0.20, "caucasian": 0.55, "asian": 0.25}
h = HumanService.create_human(mask_helpers=False, macro_detail_dict=macro)
TD = LocationService.get_mpfb_data("targets")
for t, w in (("chin/chin-prominent-incr", 0.15), ("head/head-oval", 0.30), ("mouth/mouth-lowerlip-volume-incr", 0.15),
             ("eyebrows/eyebrows-trans-up", 0.20), ("eyebrows/eyebrows-angle-up", 0.30), ("nose/nose-point-width-decr", 0.25), ("nose/nose-hump-incr", 0.15),
             ("cheek/l-cheek-bones-incr", 0.35), ("cheek/r-cheek-bones-incr", 0.35), ("eyes/l-eye-height2-incr", 0.0)):
    p = os.path.join(TD, t + ".target.gz")
    if os.path.exists(p):
        TargetService.load_target(h, p, weight=w)
TargetService.bake_targets(h)
h.name = "Mara_Body"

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

# ---------------------------------------------------------------- 3. real-world height 1.66 m
co = np.array([v.co for v in h.data.vertices])
body_idx = [v.index for v in h.data.vertices if any(g.group == h.vertex_groups["body"].index for g in v.groups)]
top = co[body_idx, 2].max()
s = 1.66 / top
h.scale = (s, s, s)
bpy.context.view_layer.objects.active = h
h.select_set(True)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
print("HEIGHT", top * s)

# ---------------------------------------------------------------- 4. rig (game_engine, 53 bones) + eye bones
rig = HumanService.add_builtin_rig(h, "game_engine", import_weights=True)
rig.name = "Mara_Rig"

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

mouth = separate(h, ["helper-upper-teeth", "helper-lower-teeth", "helper-tongue"], "Mara_Mouth")
lashes = separate(h, ["helper-l-eyelashes-1", "helper-l-eyelashes-2", "helper-r-eyelashes-1", "helper-r-eyelashes-2"], "Mara_Lashes")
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
eye_img = bpy.data.images.load(os.path.join(TEX, "mara_eye_albedo.png")); eye_img.name = "mara_eye_albedo"
eye_objs = []
for nm, c, bone in (("Mara_Eye_L", eyeL_c, "eye.L"), ("Mara_Eye_R", eyeR_c, "eye.R")):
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
# ---- Mara: grounded cafe-worker look (Peyton review Dec 4) ----
elbow_x = abs(J["joint-l-elbow"].x)
sleeve_x = elbow_x + 0.40 * (hand_x - elbow_x)          # sleeves pushed up to mid-forearm
waist_z = pelvis_z + 0.115
print("MARA_LANDMARKS elbow_x", round(elbow_x, 3), "hand_x", round(hand_x, 3), "sleeve_x", round(sleeve_x, 3), "waist_z", round(waist_z, 3))
# long-sleeve henley top, rust/burnt orange, worn out over the jeans
def top_mask(c, nn):
    z = c[:, 2]; x = np.abs(c[:, 0])
    return (z > pelvis_z - 0.05) & (z < neck_z + 0.006) & (x < sleeve_x)
def top_off(p):
    a = abs(p.x); off = 0.011
    if a > 0.19: off = 0.0095
    if a > sleeve_x - 0.03: off = 0.0095 + 0.008 * min(1.0, (a - (sleeve_x - 0.03)) / 0.018)   # pushed-up cuff bunch
    if p.z > neck_z - 0.04: off = 0.006
    return off
top = shell("Mara_Top", top_mask, top_off, smooth_iter=10, solid=0.003)
# henley placket buttons
buttons = []
for k in range(3):
    zb = neck_z - 0.028 - k * 0.022
    mm = (ax < 0.012) & (np.abs(mesh_co[:, 2] - zb) < 0.012)
    yb_ = mesh_co[mm, 1].min() - 0.0125
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=0.0042, location=(0, yb_, zb))
    bo = bpy.context.active_object; bo.name = "Mara_Button_%d" % (k + 1); bo.scale.y = 0.4
    bpy.ops.object.transform_apply(scale=True); buttons.append(bo)
# dark indigo slim jeans
pants = shell("Mara_Pants", lambda c, nn: (c[:, 2] < pelvis_z + 0.10) & (c[:, 2] > ankle_z + 0.03) & (np.abs(c[:, 0]) < 0.24),
              lambda p: 0.0085 + (0.004 if p.z < knee_z else 0.0), smooth_iter=12, solid=0.003)
# low-top canvas sneakers (shell; s9b lofts real shoes later)
def shoe_off(p):
    return 0.011 if p.z > 0.02 else 0.015
shoes = shell("Mara_Shoes", lambda c, nn: (c[:, 2] < ankle_z + 0.03) & (np.abs(c[:, 0]) < 0.26), shoe_off, smooth_iter=4)
for v in shoes.data.vertices:
    if v.co.z < 0.012: v.co.z = max(v.co.z, 0.0) * 0.3
# hair base: whole scalp, pulled back (cards on top, made in s8m)
def hair_mask(c, nn):
    z, y, x = c[:, 2], c[:, 1], np.abs(c[:, 0])
    head = z > neck_z + 0.03
    hairline = z > Ez + 0.043 - 0.006 * np.clip(x / 0.05, 0, 1)
    temple = (y > eyeL_c.y + 0.026) & (z > Ez + 0.000)
    side = (y > eyeL_c.y + 0.050) & (z > Ez - 0.030) & (x > 0.055)
    back = (y > (yf + yb) / 2 - 0.01) & (z > neck_z + 0.045)
    return head & (hairline | temple | side | back)
ears_gi = h.vertex_groups["ears"].index
ear_v = np.array([any(g.group == ears_gi and g.weight > 0.3 for g in v.groups) for v in h.data.vertices])
hair = shell("Mara_Hair", lambda c, nn: hair_mask(c, nn) & ~ear_v, 0.0045, smooth_iter=2)
# messy bun at the back of the crown + one muted magenta hair tie (her one accent)
hc = Vector((0, (yf + yb) / 2, Ez + 0.02))
cand = mesh_co[(mesh_co[:, 2] > Ez + 0.035) & (ax < 0.01)]
pb = Vector(cand[np.argmax((cand[:, 1] - hc.y) * 0.85 + (cand[:, 2] - hc.z) * 0.55)])
bdir = (pb - hc).normalized()
bun_c = pb + bdir * 0.030
bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=16, radius=0.040, location=bun_c)
bun = bpy.context.active_object; bun.name = "Mara_HairBun"
rnd = np.random.default_rng(7)
ph = rnd.uniform(0, 6.28, 6)
for v in bun.data.vertices:
    d = v.co.normalized()
    nz = 0.12 * math.sin(7 * d.x + ph[0]) * math.cos(5 * d.y + ph[1]) + 0.08 * math.sin(11 * d.z + ph[2]) + 0.05 * math.sin(17 * d.x * d.y + ph[3])
    v.co = d * 0.040 * (1 + nz)
bun.scale = (1.12, 0.95, 0.88)
bun.rotation_euler = bdir.to_track_quat("Z", "Y").to_euler()
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
bpy.ops.object.shade_smooth()
tie_c = pb + bdir * 0.006
bpy.ops.mesh.primitive_torus_add(major_radius=0.026, minor_radius=0.0055, major_segments=24, minor_segments=8, location=tie_c)
tie = bpy.context.active_object; tie.name = "Mara_HairTie"
tie.rotation_euler = bdir.to_track_quat("Z", "Y").to_euler()
bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
# ---- dark olive canvas bib apron: our own lofted sheet that hangs straight over the thighs ----
top_z = neck_z - 0.105; hem_z = knee_z + 0.085
torso_sel = (mesh_co[:, 2] > hem_z - 0.05) & (mesh_co[:, 2] < top_z + 0.05) & (ax < 0.26)
TC = mesh_co[torso_sel]
def body_front(x, z, rx=0.04, rz=0.016):
    m = (np.abs(TC[:, 0] - x) < rx) & (np.abs(TC[:, 2] - z) < rz)
    return TC[m, 1].min() if m.any() else 9.0
def half_w(z):
    if z >= waist_z + 0.02:
        t = (top_z - z) / (top_z - waist_z - 0.02)
        return 0.115 + 0.115 * (t ** 2.4)          # curved armhole cut from bib corners to waist
    return 0.230 + 0.02 * (waist_z - z) / (waist_z - hem_z)
NU, NV = 22, 30
zs = [top_z + (hem_z - top_z) * (j / NV) for j in range(NV + 1)]
def sheet_y(x, z, off):
    yb_ = body_front(x, z)
    row_min = min(body_front(xx, z) for xx in np.linspace(-0.17, 0.17, 9))
    hang = row_min - off + 0.95 * x * x
    bib = yb_ - off if yb_ < 8 else row_min - off + 0.95 * x * x
    w = np.clip((waist_z + 0.03 - z) / 0.08, 0, 1)      # 0 = bib follows the chest, 1 = hangs straight
    y = (1 - w) * bib + w * min(hang, yb_ - off)
    return y
def build_sheet(name, z_list, hw_fn, off, u_scale=1.0):
    bm = bmesh.new(); grid = []
    for j, z in enumerate(z_list):
        hw = hw_fn(z); row = []
        for i in range(NU + 1):
            u = -1 + 2 * i / NU; x = u * hw * u_scale
            row.append(bm.verts.new((x, sheet_y(x, z, off), z)))
        grid.append(row)
    uvl = bm.loops.layers.uv.new("UVMap")
    for j in range(len(z_list) - 1):
        for i in range(NU):
            f = bm.faces.new((grid[j][i], grid[j + 1][i], grid[j + 1][i + 1], grid[j][i + 1]))
            for l in f.loops:
                jj = [r for r in (j, j + 1) if l.vert in grid[r]][0]; ii = grid[jj].index(l.vert)
                l[uvl].uv = (ii / NU, 1 - jj / (len(z_list) - 1))
    me_ = bpy.data.meshes.new(name); bm.to_mesh(me_); bm.free()
    ob = bpy.data.objects.new(name, me_); bpy.context.collection.objects.link(ob)
    m_ = ob.modifiers.new("soften", "SMOOTH"); m_.factor = 0.5; m_.iterations = 3
    m_ = ob.modifiers.new("thick", "SOLIDIFY"); m_.thickness = 0.003; m_.offset = 1
    return ob
apron = build_sheet("Mara_Apron", zs, half_w, 0.016)
pz = [waist_z - 0.035 + (-0.135) * (j / 6) for j in range(7)]
pocket = build_sheet("Mara_ApronPocket", pz, lambda z: 0.165, 0.0205)
# fold the pocket's top edge a touch forward so it reads as a pocket
for v in pocket.data.vertices:
    if v.co.z > waist_z - 0.04: v.co.y -= 0.002
# waist ties around the back + a small bow
ties = shell("Mara_ApronTies", lambda c, nn: (np.abs(c[:, 2] - waist_z) < 0.011) & (np.abs(c[:, 0]) < 0.21) & (c[:, 1] > -0.02), 0.019, smooth_iter=3, solid=0.003)
back_y = mesh_co[(np.abs(mesh_co[:, 2] - waist_z) < 0.01) & (ax < 0.02), 1].max() + 0.022
bows = []
for sx in (-1, 1):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.022, minor_radius=0.006, major_segments=16, minor_segments=6,
                                     location=(sx * 0.024, back_y + 0.004, waist_z), rotation=(math.radians(90), 0, 0))
    bw = bpy.context.active_object; bw.name = "Mara_ApronBow_" + ("L" if sx > 0 else "R"); bw.scale = (1.0, 0.45, 1.0)
    bpy.ops.object.transform_apply(scale=True); bows.append(bw)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(sx * 0.03, back_y + 0.002, waist_z - 0.07), rotation=(0, sx * math.radians(12), 0))
    tl = bpy.context.active_object; tl.name = "Mara_ApronTail_" + ("L" if sx > 0 else "R"); tl.scale = (0.022, 0.004, 0.11)
    bpy.ops.object.transform_apply(scale=True); bows.append(tl)
# neck strap: bib corners up around the back of the neck
nk = J["joint-neck"]
straps = []
y_corner = sheet_y(0.11, top_z, 0.016)
for sx in (-1, 1):
    pts = [Vector((sx * 0.105, y_corner + 0.002, top_z - 0.005)), Vector((sx * 0.075, nk.y - 0.055, neck_z - 0.035)),
           Vector((sx * 0.060, nk.y - 0.012, neck_z + 0.005)), Vector((sx * 0.040, nk.y + 0.045, neck_z + 0.000)),
           Vector((0.0, nk.y + 0.060, neck_z - 0.004))]
    cu = bpy.data.curves.new("astrap", "CURVE"); cu.dimensions = "3D"
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        sp.points[i].co = (p.x, p.y, p.z, 1)
    sp.use_endpoint_u = True; sp.order_u = 3
    cu.bevel_depth = 0.0025; cu.bevel_resolution = 1; cu.extrude = 0.009
    so = bpy.data.objects.new("Mara_ApronStrap_" + ("L" if sx > 0 else "R"), cu); bpy.context.collection.objects.link(so)
    bpy.context.view_layer.objects.active = so; bpy.ops.object.select_all(action="DESELECT"); so.select_set(True)
    bpy.ops.object.convert(target="MESH")
    straps.append(bpy.context.active_object)
def apron_weights(o):
    """bib rides the chest, skirt follows the pelvis and part of each thigh"""
    o.vertex_groups.clear()
    G = {nm: o.vertex_groups.new(name=nm) for nm in ("spine_03", "spine_02", "spine_01", "pelvis", "thigh_l", "thigh_r")}
    for v in o.data.vertices:
        z, x = v.co.z, v.co.x
        if z > waist_z + 0.02:
            t = np.clip((z - (waist_z + 0.02)) / max(0.01, top_z - waist_z - 0.02), 0, 1)
            G["spine_03"].add([v.index], float(t), "REPLACE"); G["spine_02"].add([v.index], float(1 - t) * 0.7, "REPLACE")
            G["spine_01"].add([v.index], float(1 - t) * 0.3, "REPLACE")
        else:
            wt = float(np.clip((waist_z - 0.08 - z) / 0.40, 0, 0.35))
            s = float(np.clip(x / 0.16, -1, 1)); s = 0.5 + 0.5 * math.sin(s * math.pi / 2)
            G["pelvis"].add([v.index], 1 - wt, "REPLACE")
            if wt > 0:
                G["thigh_l"].add([v.index], wt * s, "REPLACE"); G["thigh_r"].add([v.index], wt * (1 - s), "REPLACE")

# ---------------------------------------------------------------- 8. hide body under clothes (less poke-through, fewer polys)
bm = bmesh.new(); bm.from_mesh(h.data); bm.verts.ensure_lookup_table()
def covered(p):
    x, z = abs(p.x), p.z
    torso = (pelvis_z - 0.04 < z < neck_z - 0.035) and x < sleeve_x - 0.04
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
for o in (mouth, lashes, top, pants, shoes, hair, ties):
    bind(o)
for o in eye_objs:
    bind(o)
for o in (bun, tie):
    bind(o, "head")
for o in buttons:
    bind(o, "spine_03")
for o in (apron, pocket):
    apron_weights(o); bind(o)
for o in straps:
    bind(o, "spine_03")
for o in bows:
    bind(o, "pelvis")

# ---------------------------------------------------------------- 9b. brow cards: shrinkwrapped strips that follow the face shape keys
def brow_card(ec, nm):
    sx = 1 if ec.x > 0 else -1
    bm = bmesh.new(); NU, NV = 24, 3; rows = []
    for i in range(NU + 1):
        t = i / NU
        dx = -0.019 + t * 0.047
        zc = ec.z + eye_r * 0.84 + 0.0006 + 0.0046 * math.sin(math.pi * min(1, t * 1.25)) - 0.006 * max(0, t - 0.70) / 0.30
        hgt = 0.0095 * (1 - 0.55 * t) + 0.0024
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
brow_objs = [brow_card(eyeL_c, "Mara_Brow_L"), brow_card(eyeR_c, "Mara_Brow_R")]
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
P_(h, mats.skin("Mara_Skin", "#B98466", "#A06E52", "#985052", "#B37360"))
P_([e for e in eye_objs if "Eye" in e.name], mats.eye_mat(bpy.data.images.get("mara_eye_albedo"), "Mara_Eye"))
P_([e for e in eye_objs if "Cornea" in e.name], mats.cornea_mat("Mara_Cornea"))
P_(mouth, mats.mouth_mat("Mara_Mouth"))
lm = mats.simple("Mara_Lashes", "#1E1410", 0.6); lm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.5
P_(lashes, lm)
P_(top, mats.simple("Mara_Top", "#7E432C", 0.9, bump_scale=900, bump_str=0.1, sheen=0.3, alt="#713B27", alt_scale=8, wave=(300, "Z", 0.05)))
P_(buttons, mats.simple("Mara_Button", "#3A2A22", 0.4))
P_(pants, mats.simple("Mara_Pants", "#2A3344", 0.85, bump_scale=700, bump_str=0.1, sheen=0.15, alt="#354056", alt_scale=6, wave=(420, "DIAGONAL", 0.12)))
P_([apron, pocket], mats.simple("Mara_Apron", "#4B4B34", 0.88, bump_scale=1100, bump_str=0.16, sheen=0.15, alt="#40402B", alt_scale=9, wave=(600, "X", 0.08)))
P_([ties, *straps, *bows], mats.simple("Mara_ApronTies", "#3D3D2B", 0.85, bump_scale=1100, bump_str=0.1))
P_(shoes, mats.shoes_mat("Mara_Shoes", "#5B4F59", "#E8E4DC"))
hm = mats.simple("Mara_Hair", "#2A1512", 0.65, bump_scale=2600, bump_str=0.25, alt="#5A1C24", alt_scale=900, wave=(1400, "Z", 0.18))
hm.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.08
P_([hair, bun], hm)
P_(tie, mats.simple("Mara_HairTie_Magenta", "#A8326C", 0.5))
P_(brow_objs, mats.brow_mat(TEX, "Mara_Brows", "mara_brow_rgba.png"))

for o in bpy.data.objects:
    if o.type == "MESH":
        o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "mara_build.blend"))
print("SAVED")
