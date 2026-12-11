"""#18 Gull (Graphy 2, Dec 5): a simple rigged seagull, real size (about 0.62 m beak to tail, 1.5 m wingspan, 0.43 m standing height).
Clips (30 fps): gull_idle, gull_flap, gull_glide, gull_hop. Origin at the feet (root bone at ground), front = Blender -Y = +Z in Godot.
Run: blender -b --python src/gull.py   -> props/gull/gull.glb + gull.json. All shapes procedural, flat colours, no third-party assets."""
import bpy, bmesh, numpy as np, math, os, json
from mathutils import Vector, Matrix, Euler
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "props", "gull"); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 30
def norm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def hexl(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c)
MATS = {}
def mat(n, col, rough=0.7):
    if n in MATS: return MATS[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*hexl(col), 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = 0; MATS[n] = m; return m
def sphere(c, r, nu=14, nv=9, R=None):
    r = np.broadcast_to(np.asarray(r, float), (3,)); V = [(0, 0, r[2])]; F = []
    for j in range(1, nv):
        th = math.pi * j / nv
        for i in range(nu): ph = 2 * math.pi * i / nu; V.append((r[0] * math.sin(th) * math.cos(ph), r[1] * math.sin(th) * math.sin(ph), r[2] * math.cos(th)))
    V.append((0, 0, -r[2])); V = np.array(V)
    for i in range(nu): F.append((0, 1 + i, 1 + (i + 1) % nu))
    for j in range(nv - 2):
        for i in range(nu): a = 1 + j * nu + i; b = 1 + j * nu + (i + 1) % nu; F.append((a, a + nu, b + nu, b))
    l = len(V) - 1
    for i in range(nu): F.append((l, 1 + (nv - 2) * nu + (i + 1) % nu, 1 + (nv - 2) * nu + i))
    if R is not None: V = V @ np.asarray(R).T
    return V + np.asarray(c, float), F
def tube(path, radii, n=8, cap=True):
    path = np.asarray(path, float); K = len(path); radii = np.broadcast_to(np.asarray(radii, float), (K,)); T = np.gradient(path, axis=0); T = T / np.linalg.norm(T, axis=1, keepdims=True); V = []
    for k in range(K):
        t = T[k]; u = np.array([0, 0, 1.0]) if abs(t[2]) < 0.95 else np.array([1.0, 0, 0]); b1 = norm(np.cross(t, u)); b2 = np.cross(t, b1)
        for i in range(n): a = 2 * math.pi * i / n; V.append(path[k] + radii[k] * (b1 * math.cos(a) + b2 * math.sin(a)))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(K - 1) for i in range(n)]; V = np.array(V)
    if cap:
        for k in (0, K - 1):
            V = np.vstack([V, path[k]]); c = len(V) - 1
            for i in range(n): a, b = k * n + i, k * n + (i + 1) % n; F.append((c, b, a) if k == 0 else (c, a, b))
    return V, F
def prism(poly, thick, origin=(0, 0, 0)):
    bm = bmesh.new(); vs = [bm.verts.new((a, b, 0)) for a, b in poly]; f = bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=[f]); bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thick)
    bm.verts.ensure_lookup_table(); P = np.array([v.co[:] for v in bm.verts]); P[:, 2] -= thick / 2; F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    return P + np.asarray(origin, float), F   # plate lies in XY (wings are horizontal), thickness along Z
# ------------------------------------------------------------- armature
arm = bpy.data.armatures.new("Gull_Rig"); rig = bpy.data.objects.new("Gull_Rig", arm); bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
BONES = {}  # name: (head, tail, parent)
SH = 0.065; WZ = 0.36   # shoulder x offset and wing height
def bone(n, h, t, p=None): BONES[n] = (np.array(h, float), np.array(t, float), p)
bone("root", (0, 0, 0), (0, 0.08, 0)); bone("body", (0, -0.02, 0.27), (0, 0.18, 0.27), "root"); bone("neck", (0, -0.20, 0.31), (0, -0.265, 0.41), "body"); bone("head", (0, -0.265, 0.41), (0, -0.33, 0.43), "neck")
bone("tail", (0, 0.19, 0.28), (0, 0.40, 0.25), "body")
for s, sx in (("L", 1), ("R", -1)):
    bone("wing1_" + s, (sx * SH, -0.03, WZ), (sx * (SH + 0.17), -0.03, WZ), "body"); bone("wing2_" + s, (sx * (SH + 0.17), -0.03, WZ), (sx * (SH + 0.37), -0.03, WZ), "wing1_" + s)
    bone("wing3_" + s, (sx * (SH + 0.37), -0.03, WZ), (sx * (SH + 0.71), -0.03, WZ), "wing2_" + s)
    bone("leg_" + s, (sx * 0.04, 0.0, 0.20), (sx * 0.04, 0.0, 0.025), "body"); bone("foot_" + s, (sx * 0.04, 0.0, 0.025), (sx * 0.04, -0.07, 0.005), "leg_" + s)
for n, (h, t, p) in BONES.items():
    eb = arm.edit_bones.new(n); eb.head = h; eb.tail = t
    if p: eb.parent = arm.edit_bones[p]; eb.use_connect = False
bpy.ops.object.mode_set(mode="OBJECT")
BN = list(BONES)
# ------------------------------------------------------------- meshes
def make(name, V, F, material, W):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(V).tolist(), [], [tuple(int(i) for i in f) for f in F]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(material)
    for p in me.polygons: p.use_smooth = True
    W = np.asarray(W, float)
    for bi in np.where((W > 1e-3).any(0))[0]:
        vg = o.vertex_groups.new(name=BN[bi])
        for i in np.where(W[:, bi] > 1e-3)[0]: vg.add([int(i)], float(W[i, bi]), "REPLACE")
    o.parent = rig; m = o.modifiers.new("Armature", "ARMATURE"); m.object = rig; return o
def rigidW(n, b, b2=None, mix=None):
    W = np.zeros((n, len(BN))); W[:, BN.index(b)] = 1
    if b2 is not None: W[:, BN.index(b)] = 1 - mix; W[:, BN.index(b2)] = mix
    return W
white = mat("Gull_White", "#F4F4F0", 0.85); grey = mat("Gull_Mantle", "#9AA3AD", 0.85); black = mat("Gull_WingTip", "#1E2126", 0.8); yellow = mat("Gull_Beak", "#F2B632", 0.5); red = mat("Gull_BeakSpot", "#D5392B", 0.5)
legm = mat("Gull_Legs", "#E5A27A", 0.6); eyem = mat("Gull_Eye", "#16120E", 0.3); eyering = mat("Gull_EyeRing", "#E8B230", 0.5); belly = white
# body (tilted ellipsoid), tail, neck, head, beak
R = Matrix.Rotation(math.radians(-8), 3, "X")
V, F = sphere((0, 0.04, 0.27), (0.10, 0.27, 0.105), 20, 12, np.array(R)); n = len(V); W = np.zeros((n, len(BN))); y = V[:, 1]
t = np.clip((y + 0.20) / 0.22, 0, 1); W[:, BN.index("body")] = 1 - (1 - t) * 0.0; 
# front verts blend a bit with the neck
fw = np.clip((-y - 0.12) / 0.12, 0, 1) * 0.55; W[:, BN.index("body")] = 1 - fw; W[:, BN.index("neck")] = fw
make("Gull_Body", V, F, white, W)
Vt, Ft = prism([(-0.045, 0), (0.045, 0), (0.075, 0.17), (0.05, 0.215), (-0.05, 0.215), (-0.075, 0.17)], 0.012, (0, 0.20, 0.265)); make("Gull_Tail", Vt, Ft, white, rigidW(len(Vt), "tail"))
Vn, Fn = tube([(0, -0.17, 0.31), (0, -0.21, 0.355), (0, -0.245, 0.405), (0, -0.265, 0.43)], [0.062, 0.050, 0.040, 0.038], 12, False); n = len(Vn); W = np.zeros((n, len(BN)))
for k in range(4):
    for i in range(12): W[k * 12 + i, BN.index("body")] = [1, 0.5, 0, 0][k]; W[k * 12 + i, BN.index("neck")] = [0, 0.5, 1, 0.3][k]; W[k * 12 + i, BN.index("head")] = [0, 0, 0, 0.7][k]
make("Gull_Neck", Vn, Fn, white, W)
Vh, Fh = sphere((0, -0.285, 0.445), (0.042, 0.055, 0.045), 14, 9); make("Gull_Head", Vh, Fh, white, rigidW(len(Vh), "head"))
Vb, Fb = tube([(0, -0.325, 0.44), (0, -0.365, 0.436), (0, -0.398, 0.428), (0, -0.412, 0.418)], [0.020, 0.0165, 0.011, 0.004], 8, True); Vb[:, 2] -= 0.0
make("Gull_Beak", Vb, Fb, yellow, rigidW(len(Vb), "head"))
Vs, Fs = sphere((0, -0.388, 0.419), (0.0105, 0.012, 0.0075), 8, 5); make("Gull_BeakSpot", Vs, Fs, red, rigidW(len(Vs), "head"))
for sx in (1, -1):
    V1, F1 = sphere((sx * 0.0385, -0.305, 0.456), (0.0085, 0.0085, 0.0085), 8, 6); make("Gull_Eye_" + ("L" if sx > 0 else "R"), V1, F1, eyem, rigidW(len(V1), "head"))
    V2, F2 = sphere((sx * 0.037, -0.305, 0.456), (0.0125, 0.0125, 0.0125), 8, 6); make("Gull_EyeRing_" + ("L" if sx > 0 else "R"), V2, F2, eyering, rigidW(len(V2), "head"))
# wings: three plates per side, tip segment has a black outer part
def wing_plate(sx, x0, x1, poly):
    P = [(sx * (SH + a), b) for a, b in poly]; return prism(P, 0.010, (0, -0.03, WZ))
for s, sx in (("L", 1), ("R", -1)):
    segs = [("wing1", [(-0.012, -0.000), (0.18, 0.000), (0.18, 0.155), (-0.012, 0.135)], grey, "wing1_" + s),
            ("wing2", [(0.17, 0.000), (0.38, 0.000), (0.38, 0.176), (0.17, 0.155)], grey, "wing2_" + s),
            ("wing3", [(0.37, 0.000), (0.50, 0.000), (0.50, 0.189), (0.37, 0.176)], grey, "wing3_" + s),
            ("wingtip", [(0.49, 0.000), (0.66, 0.000), (0.74, 0.041), (0.76, 0.101), (0.60, 0.203), (0.49, 0.189)], black, "wing3_" + s)]
    for nm, poly, mm, bn in segs:
        Vw, Fw = wing_plate(sx, 0, 0, poly) if sx > 0 else wing_plate(sx, 0, 0, poly)
        if sx < 0: Fw = [tuple(reversed(f)) for f in Fw]
        make("Gull_%s_%s" % (nm.capitalize(), s), Vw, Fw, mm, rigidW(len(Vw), bn))
# legs and feet
for s, sx in (("L", 1), ("R", -1)):
    Vl, Fl = tube([(sx * 0.04, 0.0, 0.215), (sx * 0.04, 0.0, 0.12), (sx * 0.04, 0.0, 0.03)], [0.0085, 0.0065, 0.0058], 6, True); make("Gull_Leg_" + s, Vl, Fl, legm, rigidW(len(Vl), "leg_" + s))
    parts = []
    toes = [(-0.075, 0.0), (-0.068, 0.045), (-0.068, -0.045)]
    Vf, Ff = prism([(sx * 0.04, 0.012), (sx * 0.04 + 0.045, -0.050), (sx * 0.04 + 0.0, -0.085), (sx * 0.04 - 0.045, -0.050)], 0.006, (0, 0, 0.006)); make("Gull_Foot_" + s, Vf, Ff, legm, rigidW(len(Vf), "foot_" + s))
# ------------------------------------------------------------- animation
rig.rotation_mode = "XYZ"; bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="POSE")
for pb in rig.pose.bones: pb.rotation_mode = "XYZ"
def act(name): a = bpy.data.actions.new(name); rig.animation_data_create(); rig.animation_data.action = a; return a
def key(bname, f, rot=None, loc=None, scl=None):
    pb = rig.pose.bones[bname]
    if scl is not None: pb.scale = scl; pb.keyframe_insert("scale", frame=f)
    if rot is not None: pb.rotation_euler = Euler(rot, "XYZ"); pb.keyframe_insert("rotation_euler", frame=f)
    if loc is not None: pb.location = loc; pb.keyframe_insert("location", frame=f)
def reset():
    for pb in rig.pose.bones: pb.rotation_euler = (0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
d2r = math.radians
def wings_pose(f, lift, fold, tipcurl=0.0, flap_w2=1.0, flap_w3=1.0, roll=0.0):
    """lift = rad (about local X: positive lifts the tip). fold 0..1 sweeps the whole wing back along the body (yaw 90 deg) and shortens it (scale along its axis), so it lies over the back."""
    for s, sg in (("L", 1), ("R", -1)):
        key("wing1_" + s, f, (lift * (1 - fold * 0.7), roll * sg, sg * fold * d2r(92)), None, (1, 1 - fold * 0.46, 1))
        key("wing2_" + s, f, (lift * 0.5 * flap_w2 * (1 - fold), 0, 0), None, (1, 1, 1))
        key("wing3_" + s, f, (lift * 0.35 * flap_w3 * (1 - fold) + tipcurl, 0, 0), None, (1, 1, 1))
def legs_pose(f, tuck, step=0.0):
    for s in ("L", "R"): key("leg_" + s, f, (tuck * d2r(75), 0, 0)); key("foot_" + s, f, (-tuck * d2r(40) + step, 0, 0))
# IDLE: folded wings, breathing, head looks around
a = act("gull_idle"); reset(); N = 120
for f in range(1, N + 2):
    t = (f - 1) / N * 2 * math.pi
    wings_pose(f, d2r(8) + 0.012 * math.sin(t), 1.0, 0.0, roll=d2r(0))
    legs_pose(f, 0.0)
    key("body", f, (d2r(-3) + 0.01 * math.sin(t), 0, 0), (0, 0, 0.004 * math.sin(t)))
    key("neck", f, (0.05 * math.sin(t), 0, d2r(20) * math.sin(t) + d2r(12) * math.sin(2 * t + 1)))
    key("head", f, (0.07 * math.sin(2 * t), 0, d2r(25) * math.sin(t + 0.4)))
    key("tail", f, (0.04 * math.sin(2 * t), 0, 0.05 * math.sin(t * 3)))
    key("root", f, (0, 0, 0), (0, 0, 0))
a.use_fake_user = True
# FLAP: powered flight, 0.8 s cycle, wing wave, legs tucked
a = act("gull_flap"); reset(); N = 24
for f in range(1, N + 2):
    t = (f - 1) / N * 2 * math.pi
    for s, sg in (("L", 1), ("R", -1)):
        up = math.sin(t)
        key("wing1_" + s, f, (d2r(10) + d2r(45) * up, 0, 0)); key("wing2_" + s, f, (d2r(20) * math.sin(t - 0.7), 0, 0)); key("wing3_" + s, f, (d2r(26) * math.sin(t - 1.4) - d2r(6), 0, 0))
    legs_pose(f, 1.0); key("body", f, (d2r(8) + 0.05 * math.sin(t - 1.2), 0, 0), (0, 0, 0.35 + 0.035 * math.sin(t - 1.6)))
    key("neck", f, (-0.15 + 0.03 * math.sin(t), 0, 0)); key("head", f, (0.12 - 0.02 * math.sin(t), 0, 0)); key("tail", f, (0.12 * math.sin(t - 0.8), 0, 0))
a.use_fake_user = True
# GLIDE: wings open and almost still, slow bank and tip flex
a = act("gull_glide"); reset(); N = 90
for f in range(1, N + 2):
    t = (f - 1) / N * 2 * math.pi
    for s, sg in (("L", 1), ("R", -1)):
        key("wing1_" + s, f, (d2r(8) + d2r(2) * math.sin(t + (0 if sg > 0 else math.pi)), 0, 0)); key("wing2_" + s, f, (d2r(6) + d2r(3) * math.sin(t - 0.4), 0, 0)); key("wing3_" + s, f, (d2r(-8) + d2r(5) * math.sin(t - 0.8 + (0 if sg > 0 else math.pi * 0.3)), 0, 0))
    legs_pose(f, 1.0); key("body", f, (d2r(4), d2r(6) * math.sin(t), 0), (0, 0, 0.55 + 0.02 * math.sin(t * 2)))
    key("neck", f, (-0.12, 0, d2r(6) * math.sin(t))); key("head", f, (0.1, 0, 0)); key("tail", f, (0.08 + 0.05 * math.sin(t), 0, 0.1 * math.sin(t)))
a.use_fake_user = True
# HOP: crouch, jump with a short wing beat, land (one-shot, 24 frames)
a = act("gull_hop"); reset(); N = 24
for f in range(1, N + 1):
    p = (f - 1) / (N - 1); jump = 0.20 * math.sin(math.pi * min(max((p - 0.25) / 0.55, 0), 1)); crouch = 0.03 * math.sin(math.pi * min(p / 0.25, 1)) * (1 if p < 0.25 else 0) + 0.025 * math.sin(math.pi * min(max((p - 0.8) / 0.2, 0), 1))
    air = min(max((p - 0.25) / 0.55, 0), 1); beat = math.sin(air * math.pi * 2) * (1 if 0 < air < 1 else 0)
    wings_pose(f, d2r(10) + d2r(40) * beat * 0.9, 1.0 - min(1, air * 2.2) * (1 if 0 < air < 1 else 0) * 0.85 if 0 < air < 1 else 1.0, roll=d2r(-28) * (1 - min(1, air * 3)))
    legs_pose(f, 0.5 * (1 if 0 < air < 1 else 0)); key("body", f, (d2r(-3) + 0.15 * math.sin(math.pi * air) * (1 if 0 < air < 1 else 0) - 0.12 * (crouch / 0.03), 0, 0), (0, 0, jump - crouch))
    key("neck", f, (0.1 * math.sin(p * 6), 0, 0)); key("head", f, (0, 0, 0)); key("tail", f, (0.1 * math.sin(p * 8), 0, 0)); key("root", f, (0, 0, 0), (0, -0.16 * air, 0))
a.use_fake_user = True
bpy.ops.object.mode_set(mode="OBJECT"); rig.animation_data.action = None
for tr in list(rig.animation_data.nla_tracks): rig.animation_data.nla_tracks.remove(tr)
bpy.ops.object.select_all(action="SELECT")
p = os.path.join(OUT, "gull.glb")
bpy.ops.export_scene.gltf(filepath=p, export_format="GLB", use_selection=False, export_apply=True, export_skins=True, export_animations=True, export_animation_mode="ACTIONS", export_force_sampling=True, export_frame_range=False, export_yup=True)
dg = bpy.context.evaluated_depsgraph_get(); tris = 0
for o in bpy.data.objects:
    if o.type == "MESH": me = o.evaluated_get(dg).to_mesh(); me.calc_loop_triangles(); tris += len(me.loop_triangles); o.evaluated_get(dg).to_mesh_clear()
json.dump({"size_m": {"length_beak_to_tail": 0.62, "wingspan": 1.52, "standing_height": 0.45}, "clips_30fps": {"gull_idle": [1, 121, "loop"], "gull_flap": [1, 25, "loop"], "gull_glide": [1, 91, "loop"], "gull_hop": [1, 24, "once"]},
           "triangles": tris, "origin": "feet on the ground (y=0), front is +Z in Godot", "bones": BN}, open(os.path.join(OUT, "gull.json"), "w"), indent=1)
print("EXPORTED", p, os.path.getsize(p), "tris", tris)
