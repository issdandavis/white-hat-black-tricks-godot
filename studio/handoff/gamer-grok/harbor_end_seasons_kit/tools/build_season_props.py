# Harbor End seasonal crowd props (Graphy 2, original). Blender 5.3 headless:
#   blender -b -P tools/seasons/build_season_props.py -- seasons/props/harbor_season_props.glb
# One small .glb with named meshes; Godot re-materials them by surface name (PROP_*).
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix

out = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
mats = {}
def mat(name):
    if name not in mats:
        m = bpy.data.materials.new(name)
        mats[name] = m
    return mats[name]

def make_obj(name, verts, faces, mname, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    me.materials.append(mat(mname))
    for p in me.polygons:
        p.use_smooth = smooth
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def join(name, obs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    obs[0].name = name
    obs[0].data.name = name
    return obs[0]

def lathe(name, prof, seg, mname, smooth=True, cap_top=False):
    # prof: list of (r, y) from bottom to top; revolve around Y (Blender Z is up -> we build Y-up then rotate at export via +Y up option)
    V = []; F = []
    for i, (r, y) in enumerate(prof):
        for s in range(seg):
            a = 2 * math.pi * s / seg
            V.append((r * math.sin(a), -r * math.cos(a) * 0 + r * math.cos(a), y))
    # (x, y_blender, z_blender) -> we treat Blender Z as up
    V = [(v[0], v[1], v[2]) for v in V]
    for i in range(len(prof) - 1):
        for s in range(seg):
            a = i * seg + s; b = i * seg + (s + 1) % seg
            c = (i + 1) * seg + (s + 1) % seg; d = (i + 1) * seg + s
            F.append((a, b, c, d))
    if cap_top:
        V.append((0, 0, prof[-1][1])); ci = len(V) - 1
        top = (len(prof) - 1) * seg
        for s in range(seg):
            F.append((top + s, top + (s + 1) % seg, ci))
    return make_obj(name, V, F, mname, smooth)

def tube(name, pts, r, seg, mname):
    # swept circle along a polyline (Blender coords, Z up)
    V = []; F = []
    n = len(pts)
    for i, p in enumerate(pts):
        p = Vector(p)
        t = (Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        up = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        u = t.cross(up).normalized(); w = t.cross(u).normalized()
        for s in range(seg):
            a = 2 * math.pi * s / seg
            V.append(tuple(p + (u * math.cos(a) + w * math.sin(a)) * r))
    for i in range(n - 1):
        for s in range(seg):
            a = i * seg + s; b = i * seg + (s + 1) % seg
            F.append((a, b, (i + 1) * seg + (s + 1) % seg, (i + 1) * seg + s))
    V.append(tuple(Vector(pts[0]))); V.append(tuple(Vector(pts[-1])))
    c0 = len(V) - 2; c1 = len(V) - 1
    for s in range(seg):
        F.append(((s + 1) % seg, s, c0))
        F.append(((n - 1) * seg + s, (n - 1) * seg + (s + 1) % seg, c1))
    return make_obj(name, V, F, mname)

def ellip_torus(name, R, r, segu, segv, mname, bulge=None):
    V = []; F = []
    for i in range(segu):
        a = 2 * math.pi * i / segu
        rr = r * (1.0 + (bulge(a) if bulge else 0.0))
        cx, cy = R * math.sin(a), R * math.cos(a)
        for j in range(segv):
            b = 2 * math.pi * j / segv
            k = 1.0 + rr / R * math.cos(b)
            V.append((cx * k, cy * k, rr * math.sin(b)))
    for i in range(segu):
        for j in range(segv):
            a = i * segv + j; bq = i * segv + (j + 1) % segv
            c = ((i + 1) % segu) * segv + (j + 1) % segv; d = ((i + 1) % segu) * segv + j
            F.append((a, d, c, bq))
    return make_obj(name, V, F, mname)

# Blender is Z-up; the glTF exporter converts to Godot's Y-up (+Y up, -Z... ) : Blender +Y -> Godot -Z.
# So "forward" (Godot +Z, the way NPCs face) is Blender -Y.

# ---------- 1. Umbrella (metres). Origin = grip, shaft up +Z. ----------
R = 0.52; apex = 0.86; depth = 0.25; NP = 8; SUB = 6; RINGS = 9
V = []; F = []
seg = NP * SUB
V.append((0, 0, apex + 0.004))
for i in range(1, RINGS + 1):
    t = i / RINGS
    for s in range(seg):
        a = 2 * math.pi * s / seg
        fr = (s % SUB) / SUB
        sag = math.sin(math.pi * fr)
        rr = R * t * (1.0 - 0.055 * sag * t ** 3)
        z = apex - depth * (t ** 1.55) - 0.022 * sag * t
        V.append((rr * math.sin(a), rr * math.cos(a), z))
for s in range(seg):
    F.append((0, 1 + s, 1 + (s + 1) % seg))
for i in range(RINGS - 1):
    for s in range(seg):
        a = 1 + i * seg + s; b = 1 + i * seg + (s + 1) % seg
        F.append((a, 1 + (i + 1) * seg + s, 1 + (i + 1) * seg + (s + 1) % seg, b))
can = make_obj("Umbrella_Canopy", V, F, "PROP_Canopy")
parts = []
parts.append(tube("u_shaft", [(0, 0, 0.0), (0, 0, apex + 0.05)], 0.0075, 8, "PROP_Frame"))
parts.append(lathe("u_ferrule", [(0.012, apex + 0.0), (0.008, apex + 0.05), (0.002, apex + 0.085)], 8, "PROP_Frame"))
for k in range(NP):
    a = 2 * math.pi * k / NP
    pts = []
    for i in range(0, 7):
        t = i / 6
        rr = R * t * 0.995
        pts.append((rr * math.sin(a), rr * math.cos(a), apex - depth * (t ** 1.55) - 0.012))
    parts.append(tube("u_rib%d" % k, pts, 0.0035, 5, "PROP_Frame"))
    # stretcher from the runner up to mid rib
    parts.append(tube("u_str%d" % k, [(0, 0, apex - 0.33), (R * 0.5 * math.sin(a), R * 0.5 * math.cos(a), apex - depth * (0.5 ** 1.55) - 0.015)], 0.0025, 4, "PROP_Frame"))
parts.append(lathe("u_runner", [(0.011, apex - 0.36), (0.013, apex - 0.33), (0.011, apex - 0.30)], 8, "PROP_Frame"))
# J handle (wood) curling toward the back of the hand
hp = []
for i in range(0, 13):
    t = i / 12
    if t < 0.35:
        hp.append((0, 0, 0.02 - t / 0.35 * 0.1))
    else:
        b = (t - 0.35) / 0.65 * math.pi * 0.95
        hp.append((0, -0.035 + 0.035 * math.cos(b), -0.08 - 0.035 * math.sin(b)))
parts.append(tube("u_handle", hp, 0.012, 8, "PROP_Handle"))
join("Umbrella_Frame", parts)

# ---------- 2. Knit beanie (unit sphere radius 1; scaled per head). Cuff bottom at z = -0.32 ----------
prof = [(1.075, -0.34), (1.10, -0.30), (1.11, -0.15), (1.10, 0.0), (1.07, 0.07), (1.0, 0.06)]
cuff = lathe("Beanie_Cuff", prof, 40, "PROP_Knit")
dome = []
for i in range(0, 11):
    t = i / 10
    ang = t * math.pi / 2
    dome.append((1.0 * math.cos(ang) + 0.001, 0.06 + 1.04 * math.sin(ang)))
dome[-1] = (0.0, dome[-1][1])
d = lathe("Beanie_Dome", [(1.0, -0.3)] + dome[:-1], 40, "PROP_Knit", cap_top=True)
join("Beanie", [d, cuff])
pom = bpy.data.meshes.new("Beanie_Pom")
bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.3)
for v in bm.verts:
    v.co.z += 1.18
bm.to_mesh(pom); bm.free(); pom.materials.append(mat("PROP_Pom"))
for p in pom.polygons: p.use_smooth = True
o = bpy.data.objects.new("Beanie_Pom", pom); bpy.context.scene.collection.objects.link(o)

# ---------- 3. Ball cap (unit; crown + visor toward Blender -Y = Godot +Z forward) ----------
crown = []
for i in range(0, 11):
    t = i / 10
    ang = t * math.pi / 2
    crown.append((1.02 * math.cos(ang) + 0.001, -0.12 + 0.86 * math.sin(ang)))
crown[-1] = (0.0, crown[-1][1])
cr = lathe("Cap_Crown", [(1.04, -0.16)] + crown[:-1], 32, "PROP_Cap", cap_top=True)
Vv = []; Fv = []
for i in range(0, 9):
    a = math.radians(-70 + 140 * i / 8)
    for j, rr in enumerate([0.98, 1.35, 1.75]):
        droop = -0.10 * (rr - 0.98)
        Vv.append((rr * math.sin(a) * (0.95 if j else 1.0), -rr * math.cos(a), -0.14 + droop))
for i in range(8):
    for j in range(2):
        a = i * 3 + j; b = (i + 1) * 3 + j
        Fv.append((a, b, b + 1, a + 1))
vis = make_obj("Cap_Visor", Vv, Fv, "PROP_Cap")
sol = vis.modifiers.new("solid", "SOLIDIFY"); sol.thickness = 0.04
bpy.context.view_layer.objects.active = vis; bpy.ops.object.modifier_apply(modifier="solid")
join("BallCap", [cr, vis])

# ---------- 4. Scarf ring (unit ellipse torus, scaled per neck) + hanging tail (metres) ----------
ellip_torus("Scarf_Ring", 1.0, 0.3, 36, 10, "PROP_Scarf", bulge=lambda a: 0.35 * math.exp(-((a - math.radians(205)) / 0.5) ** 2))
tp = []
for i in range(0, 9):
    t = i / 8
    tp.append((0.0, -0.025 * math.sin(t * math.pi * 0.8), -0.30 * t))
Vt = []; Ft = []
for i, p in enumerate(tp):
    w = 0.055 * (1.0 - 0.15 * i / 8)
    for s, (dx, dy) in enumerate([(-w, -0.012), (w, -0.012), (w, 0.012), (-w, 0.012)]):
        Vt.append((p[0] + dx, p[1] + dy, p[2]))
for i in range(len(tp) - 1):
    for s in range(4):
        a = i * 4 + s; b = i * 4 + (s + 1) % 4
        Ft.append((a, b, b + 4, a + 4))
Ft.append((0, 3, 2, 1)); L = (len(tp) - 1) * 4; Ft.append((L, L + 1, L + 2, L + 3))
tail = make_obj("Scarf_Tail", Vt, Ft, "PROP_Scarf")
fr = tail.modifiers.new("bevel", "BEVEL"); fr.width = 0.006; fr.segments = 2
bpy.context.view_layer.objects.active = tail; bpy.ops.object.modifier_apply(modifier="bevel")
for i in range(5):   # fringe
    x = -0.042 + i * 0.021
    tube("tf%d" % i, [(x, 0, -0.30), (x, -0.004, -0.335)], 0.004, 4, "PROP_Scarf")
join("Scarf_Tail", [tail] + [bpy.data.objects["tf%d" % i] for i in range(5)])

# ---------- 5. Sunglasses (metres; origin = nose bridge, lenses face Blender -Y) ----------
gp = []
def lens(cx):
    V = []; F = []
    n = 16
    V.append((cx, -0.002, 0))
    for i in range(n):
        a = 2 * math.pi * i / n
        x = 0.025 * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a))
        z = 0.017 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a)) - (0.003 if math.sin(a) < 0 else 0)
        V.append((cx + x, 0.004 * (x / 0.025) ** 2 * 3, z))
    for i in range(n):
        F.append((0, 1 + i, 1 + (i + 1) % n))
    o = make_obj("lens%d" % (1 if cx > 0 else 0), V, F, "PROP_Lens")
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = 0.003
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="s")
    return o
lenses = [lens(-0.032), lens(0.032)]
join("Sunglasses_Lenses", lenses)
fp = [(-0.068, 0.012, 0.012), (-0.06, -0.002, 0.016), (-0.032, -0.004, 0.019), (-0.008, -0.004, 0.014), (0.0, -0.006, 0.009), (0.008, -0.004, 0.014), (0.032, -0.004, 0.019), (0.06, -0.002, 0.016), (0.068, 0.012, 0.012)]
b = tube("g_bar", fp, 0.0026, 5, "PROP_GlassFrame")
tl = tube("g_tl", [(-0.068, 0.012, 0.012), (-0.072, 0.06, 0.008), (-0.072, 0.105, 0.0), (-0.066, 0.12, -0.012)], 0.0022, 5, "PROP_GlassFrame")
tr = tube("g_tr", [(0.068, 0.012, 0.012), (0.072, 0.06, 0.008), (0.072, 0.105, 0.0), (0.066, 0.12, -0.012)], 0.0022, 5, "PROP_GlassFrame")
join("Sunglasses_Frame", [b, tl, tr])

# ---------- 6. Day backpack (metres; origin = top centre of the face that touches the back) ----------
def pillow(name, sx, sy, sz, cy, cz, sharp=0.55):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    o = bpy.context.active_object
    o.name = name
    sub = o.modifiers.new("sub", "SUBSURF"); sub.levels = 3
    bpy.ops.object.modifier_apply(modifier="sub")
    me = o.data
    for v in me.vertices:
        c = v.co * 2.0   # -1..1 rounded cube
        # push the rounded shape back toward a box (superellipse) so it reads as a soft pack, not a ball
        c = Vector([math.copysign(abs(x) ** sharp, x) for x in c])
        v.co = Vector((c.x * sx * 0.5, cy + c.y * sy * 0.5, cz + c.z * sz * 0.5))
    me.materials.clear(); me.materials.append(mat("PROP_Pack"))
    for p in me.polygons: p.use_smooth = True
    return o
pack = pillow("Backpack", 0.27, 0.12, 0.36, 0.065, -0.18)
pk = pillow("pocket", 0.2, 0.05, 0.15, 0.135, -0.25)
join("Backpack", [pack, pk])
straps = []
for sx in (-1, 1):
    pts = []
    for i in range(0, 11):
        t = i / 10
        a = math.pi * t
        # up from pack top, over the shoulder (forward = -Y), down the chest
        pts.append((sx * (0.075 + 0.02 * t), -0.11 * (1 - math.cos(a)) * 1.05 - (0.05 * t if t > 0.7 else 0), 0.065 * math.sin(a) - (0.20 * (t - 0.6) / 0.4 if t > 0.6 else 0)))
    straps.append(tube("strap%d" % sx, pts, 0.011, 6, "PROP_Strap"))
for sx in (-1, 1):
    straps.append(tube("lstrap%d" % sx, [(sx * 0.12, 0.0, -0.33), (sx * 0.135, -0.1, -0.26), (sx * 0.1, -0.215, -0.19)], 0.009, 6, "PROP_Strap"))
join("Backpack_Straps", straps)

bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=False, export_apply=True, export_yup=True, export_materials='PLACEHOLDER' if False else 'EXPORT', export_animations=False)
tri = 0
for o in bpy.data.objects:
    if o.type == 'MESH':
        t = sum(len(p.vertices) - 2 for p in o.data.polygons)
        tri += t
        print("PROP", o.name, "tris", t)
print("TOTAL_TRIS", tri, "->", out)
