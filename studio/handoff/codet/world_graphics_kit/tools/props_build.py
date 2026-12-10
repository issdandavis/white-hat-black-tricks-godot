"""Graphy 2 World Graphics Kit — procedural prop builder (ours). Blender 5.3 headless:
  /workspace/gamedev/bin/blender -b -P props_build.py -- [prop ids...]
Conventions (Codet): metres, scale 1.0, origin at bottom-centre (ground contact), front faces Blender -Y = glTF/Godot +Z.
Colliders are low-poly meshes named '<id>_col*-convcolonly' (Godot import -> StaticBody3D + convex shape, no mesh).
Textures: Poly Haven CC0 (bark, planks, rock) from textures/src, foliage cards are ours (textures/foliage)."""
import bpy, bmesh, sys, os, math, json, random, struct
from mathutils import Vector, Matrix, noise
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SRC = os.path.join(KIT, "textures", "src"); FOL = os.path.join(KIT, "textures", "foliage"); OUT = os.path.join(KIT, "props")

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _imgs.clear()

_imgs = {}
def img(path, non_color=False):
    if path not in _imgs:
        im = bpy.data.images.load(path); im.colorspace_settings.name = "Non-Color" if non_color else "sRGB"; _imgs[path] = im
    return _imgs[path]

def mat_pbr(name, diff=None, nor=None, rough=None, color=(0.5, 0.5, 0.5), roughness=0.8, metallic=0.0, alpha=False,
            emission=None, emission_strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = roughness; b.inputs["Metallic"].default_value = metallic
    if diff:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(diff); nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha: nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if rough:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(rough, True); nt.links.new(t.outputs["Color"], b.inputs["Roughness"])
    if nor:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img(nor, True); nm = nt.nodes.new("ShaderNodeNormalMap")
        nt.links.new(t.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1); b.inputs["Emission Strength"].default_value = emission_strength
    return m

def ph(id_):  # Poly Haven set
    d = os.path.join(SRC, id_)
    return dict(diff=os.path.join(d, f"{id_}_diff_1k.jpg"), nor=os.path.join(d, f"{id_}_nor_gl_1k.jpg"), rough=os.path.join(d, f"{id_}_rough_1k.jpg"))

class MB:
    """mesh builder: verts, per-vertex normals, faces with per-loop UVs and material slot"""
    def __init__(s): s.v = []; s.n = []; s.f = []; s.uv = []; s.m = []
    def vert(s, p, n=(0, 0, 1)): s.v.append(tuple(p)); s.n.append(tuple(Vector(n).normalized())); return len(s.v) - 1
    def face(s, idx, uvs, mat=0): s.f.append(tuple(idx)); s.uv.append(list(uvs)); s.m.append(mat)
    def tris(s): return sum(len(f) - 2 for f in s.f)
    def build(s, name, mats, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update()
        uvl = me.uv_layers.new(name="UVMap")
        li = 0
        for pi, poly in enumerate(me.polygons):
            for k, l in enumerate(poly.loop_indices): uvl.data[l].uv = s.uv[pi][k]
            poly.material_index = s.m[pi]; poly.use_smooth = smooth
        for mt in mats: me.materials.append(mt)
        me.normals_split_custom_set_from_vertices(s.n)
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob

def tube(mb, pts, radii, seg, mat, u_rep=2.0, v_len=1.4, cap_top=True):
    """tapered tube along polyline pts (Vectors) with radii; UV u around (u_rep repeats), v along length / v_len"""
    rings = []; L = 0.0
    for i, p in enumerate(pts):
        if i: L += (pts[i] - pts[i - 1]).length
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
        x = t.cross(a).normalized(); y = t.cross(x).normalized()
        ring = []
        for k in range(seg + 1):
            th = 2 * math.pi * k / seg; d = x * math.cos(th) + y * math.sin(th)
            ring.append((mb.vert(p + d * radii[i], d), (u_rep * k / seg, L / v_len)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(seg):
            a, b, c, d = rings[i][k], rings[i][k + 1], rings[i + 1][k + 1], rings[i + 1][k]
            mb.face([a[0], b[0], c[0], d[0]], [a[1], b[1], c[1], d[1]], mat)

def card(mb, base, out, side, L, W, mat, nrm, uv_rect=(0, 0, 1, 1)):
    """quad from base (texture bottom-centre) extending along out (texture up) with width along side"""
    u0, v0, u1, v1 = uv_rect
    p = [base - side * W / 2, base + side * W / 2, base + side * W / 2 + out * L, base - side * W / 2 + out * L]
    ids = [mb.vert(q, nrm) for q in p]
    mb.face(ids, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], mat)

def box(mb, c, size, mat, uv_scale=1.0, skip_bottom=False, rot=None):
    c = Vector(c); hx, hy, hz = [x / 2 for x in size]
    R = rot if rot is not None else Matrix.Identity(3)
    faces = [((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, -1, 0), (0, 0, 1)), ((0, 1, 0), (-1, 0, 0), (0, 0, 1)),
             ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (1, 0, 0), (0, -1, 0))]
    for n, u, v in faces:
        if skip_bottom and n == (0, 0, -1): continue
        n, u, v = Vector(n), Vector(u), Vector(v)
        ext = Vector((hx, hy, hz))
        du = abs(u.x) * hx + abs(u.y) * hy + abs(u.z) * hz; dv = abs(v.x) * hx + abs(v.y) * hy + abs(v.z) * hz; dn = abs(n.x) * hx + abs(n.y) * hy + abs(n.z) * hz
        ctr = n * dn; pts = [ctr - u * du - v * dv, ctr + u * du - v * dv, ctr + u * du + v * dv, ctr - u * du + v * dv]
        ids = [mb.vert(c + R @ q, R @ n) for q in pts]
        mb.face(ids, [(0, 0), (2 * du / uv_scale, 0), (2 * du / uv_scale, 2 * dv / uv_scale), (0, 2 * dv / uv_scale)], mat)

def collider_box(name, c, size, rot_z=0.0):
    mb = MB(); box(mb, c, size, 0); ob = mb.build(name + "-convcolonly", [], smooth=False)
    if rot_z: ob.rotation_euler.z = rot_z
    return ob
def collider_cyl(name, h, r, z0=0.0, seg=8):
    mb = MB(); tube(mb, [Vector((0, 0, z0)), Vector((0, 0, z0 + h))], [r, r], seg, 0)
    top = [mb.vert((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z0 + h)) for k in range(seg)]
    mb.face(top, [(0, 0)] * seg); return mb.build(name + "-convcolonly", [], smooth=False)

def export(pid, extra=None):
    path = os.path.join(OUT, pid + ".glb")
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
                              export_normals=True, export_extras=False, export_cameras=False, export_lights=False)
    # post-fix: foliage cards = alpha MASK + double sided; emissive strength kept
    with open(path, "rb") as f: data = f.read()
    jl = struct.unpack("<I", data[12:16])[0]; js = json.loads(data[20:20 + jl]); rest = data[20 + jl:]
    for m in js.get("materials", []):
        if m["name"].startswith("fol_"):
            m["alphaMode"] = "MASK"; m["alphaCutoff"] = 0.42; m["doubleSided"] = True
    # move embedded images out to props/textures/ (shared between props -> imported once, less VRAM) and compact the BIN
    tdir = os.path.join(OUT, "textures"); os.makedirs(tdir, exist_ok=True)
    binc = rest[8:8 + struct.unpack("<I", rest[0:4])[0]]
    drop = set()
    for im in js.get("images", []):
        if "bufferView" not in im: continue
        bv = js["bufferViews"][im["bufferView"]]; raw = binc[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        ext = ".png" if im.get("mimeType") == "image/png" else ".jpg"
        fn = im.get("name", "img") + ext
        with open(os.path.join(tdir, fn), "wb") as f: f.write(raw)
        drop.add(im["bufferView"]); del im["bufferView"]; im.pop("mimeType", None); im["uri"] = "textures/" + fn
    remap = {}; nb = b""; nviews = []
    for i, bv in enumerate(js["bufferViews"]):
        if i in drop: continue
        raw = binc[bv.get("byteOffset", 0): bv.get("byteOffset", 0) + bv["byteLength"]]
        nb += b"\0" * ((-len(nb)) % 4); bv["byteOffset"] = len(nb); nb += raw; remap[i] = len(nviews); nviews.append(bv)
    nb += b"\0" * ((-len(nb)) % 4)
    js["bufferViews"] = nviews; js["buffers"][0]["byteLength"] = len(nb)
    for a in js.get("accessors", []):
        if "bufferView" in a: a["bufferView"] = remap[a["bufferView"]]
    rest = struct.pack("<II", len(nb), 0x004E4942) + nb
    nj = json.dumps(js, separators=(",", ":")).encode(); nj += b" " * ((-len(nj)) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 20 + len(nj) + len(rest))); f.write(struct.pack("<II", len(nj), 0x4E4F534A)); f.write(nj); f.write(rest)
    tris = 0; col = 0
    for ob in bpy.data.objects:
        if ob.type != "MESH": continue
        t = sum(len(p.vertices) - 2 for p in ob.data.polygons)
        if "colonly" in ob.name: col += t
        else: tris += t
    xs = [(ob.matrix_world @ Vector(c)) for ob in bpy.data.objects if ob.type == "MESH" and "colonly" not in ob.name for c in ob.bound_box]
    bb = [[min(v[i] for v in xs) for i in range(3)], [max(v[i] for v in xs) for i in range(3)]]
    st = {"id": pid, "tris": tris, "collider_tris": col, "bbox_blender_zup": bb, "size_kb": os.path.getsize(path) // 1024}
    if extra: st.update(extra)
    json.dump(st, open(os.path.join(OUT, pid + ".stats.json"), "w"), indent=1); print("EXPORTED", st)

# ------------------------------------------------------------------ trees
def fir(pid, H, h0, Rmax, seed, trunk_r=0.45, whorl=0.45, nbr=7):
    reset(); random.seed(seed)
    bark = mat_pbr("bark_douglas_fir", **ph("pine_bark"), color=(1, 1, 1))
    fol = mat_pbr("fol_fir_spray", diff=os.path.join(FOL, "fir_spray.png"), nor=os.path.join(FOL, "fir_spray_nrm.png"), roughness=0.85, alpha=True)
    tm = MB()
    zs = [0, 0.35, 1.0] + [1.0 + i * (H - 1.0) / 14 for i in range(1, 15)]
    pts = [Vector((0.03 * math.sin(z * 0.4), 0.02 * math.cos(z * 0.3), z)) for z in zs]
    rad = [trunk_r * 1.55, trunk_r * 1.15, trunk_r] + [max(0.02, trunk_r * (1 - (z - 1) / (H - 1)) ** 1.1) for z in zs[3:]]
    tube(tm, pts, rad, 10, 0, u_rep=2.0, v_len=1.6)
    trunk = tm.build(pid + "_trunk", [bark])
    fm = MB()
    z = h0
    while z < H - 0.6:
        t = (z - h0) / (H - h0)
        R = Rmax * (1 - t) ** 0.85 * (0.6 + 0.4 * min(1, t / 0.12)) + 0.35
        n = nbr if t < 0.8 else 4
        a0 = random.uniform(0, 2 * math.pi)
        for b in range(n):
            az = a0 + 2 * math.pi * b / n + random.uniform(-0.3, 0.3)
            droop = math.radians(-8 - 26 * (1 - t) + random.uniform(-6, 6))
            Rb = R * random.uniform(0.8, 1.1)
            d = Vector((math.cos(az) * math.cos(droop), math.sin(az) * math.cos(droop), math.sin(droop)))
            side = Vector((-math.sin(az), math.cos(az), 0))
            k = max(1, round(Rb / 1.15)); seg = Rb / k
            for j in range(k):
                base = Vector((0, 0, z)) + d * (j * seg * 0.92) + Vector((0, 0, -0.06 * j * j))
                L = seg * 1.25 + 0.3; W = L * random.uniform(0.75, 0.95)
                roll = random.uniform(-0.35, 0.35)
                s1 = (side * math.cos(roll) + Vector((0, 0, 1)) * math.sin(roll)).normalized()
                outn = (d.normalized() + Vector((0, 0, 0.55))).normalized()
                card(fm, base, d, s1, L, W, 0, outn)
                if L > 0.9:  # crossed card for volume
                    up = d.cross(s1).normalized(); s2 = (s1 * 0.5 + up * 0.866).normalized()
                    card(fm, base + Vector((0, 0, 0.05)), d, s2, L * 0.9, W * 0.8, 0, outn)
        z += whorl * random.uniform(0.85, 1.15) * (1 - 0.3 * t)
    for k in range(3):  # leader
        az = k * math.pi / 3; side = Vector((math.cos(az), math.sin(az), 0))
        card(fm, Vector((0, 0, H - 1.6)), Vector((0, 0, 1)), side, 1.8, 0.9, 0, Vector((0, 0, 1)) + side.cross(Vector((0, 0, 1))) * 0.3)
    crown = fm.build(pid + "_crown", [fol])
    collider_cyl(pid + "_col", 4.0, trunk_r * 1.1)
    export(pid, {"crown_cards_tris": fm.tris(), "trunk_tris": tm.tris(), "height_m": H})

def alder(pid, H=15.0, seed=7):
    reset(); random.seed(seed)
    bark = mat_pbr("bark_red_alder", **ph("bark_willow"), color=(1, 1, 1))
    fol = mat_pbr("fol_alder_leaves", diff=os.path.join(FOL, "alder_leaves.png"), nor=os.path.join(FOL, "alder_leaves_nrm.png"), roughness=0.7, alpha=True)
    tm = MB(); fm = MB()
    lean = Vector((0.04, 0.03, 0))
    tz = [0, 0.4, 1.2] + [1.2 + i * (H * 0.82 - 1.2) / 9 for i in range(1, 10)]
    tp = [Vector((lean.x * z + 0.08 * math.sin(z * 0.5), lean.y * z, z)) for z in tz]
    trd = [0.36, 0.27, 0.24] + [max(0.04, 0.24 * (1 - (z - 1.2) / (H * 0.82))) for z in tz[3:]]
    tube(tm, tp, trd, 10, 0, u_rep=2.0, v_len=1.3)
    tips = []
    nl = 8
    for i in range(nl):
        z0 = 4.0 + i * (H * 0.7 - 4.0) / nl + random.uniform(-0.3, 0.3)
        az = i * 2.4 + random.uniform(-0.3, 0.3); el = math.radians(random.uniform(35, 58))
        L = (5.0 - i * 0.35) * random.uniform(0.85, 1.1)
        d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
        b0 = Vector((lean.x * z0, lean.y * z0, z0))
        pts = [b0 + d * (L * s) + Vector((0, 0, -0.35 * s * s * L * 0.3)) for s in (0, 0.33, 0.66, 1.0)]
        tube(tm, pts, [0.11 - i * 0.006, 0.075, 0.045, 0.015], 6, 0, u_rep=1.0, v_len=1.0)
        tips.append((pts, L))
    trunk = tm.build(pid + "_wood", [bark])
    top = Vector((lean.x * H * 0.82, lean.y * H * 0.82, H * 0.82))
    clusters = []
    for pts, L in tips:
        for s in range(18):
            f = random.uniform(0.3, 1.05); p = pts[0].lerp(pts[-1], min(f, 1.0)) + Vector([random.gauss(0, 0.9) for _ in range(3)])
            clusters.append(p)
    for s in range(160):  # crown fill (ellipsoid)
        u = Vector([random.gauss(0, 1) for _ in range(3)]).normalized() * random.uniform(0.3, 1.0) ** 0.5
        clusters.append(top + Vector((u.x * 3.8, u.y * 3.8, u.z * 2.6 - 0.8)))
    centre = Vector((top.x, top.y, H * 0.62))
    for p in clusters:
        if p.z < 3.5: continue
        out = (p - centre).normalized(); up = (out + Vector((0, 0, 0.9))).normalized()
        side = up.cross(Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0.2))).normalized()
        S = random.uniform(1.4, 2.0)
        card(fm, p - up * S * 0.5, up, side, S, S * 0.85, 0, (out + Vector((0, 0, 0.6))).normalized())
        s2 = up.cross(side).normalized()
        card(fm, p - up * S * 0.5, up, s2, S * 0.9, S * 0.8, 0, (out + Vector((0, 0, 0.6))).normalized())
    fm.build(pid + "_leaves", [fol])
    collider_cyl(pid + "_col", 4.0, 0.3)
    export(pid, {"crown_cards_tris": fm.tris(), "trunk_tris": tm.tris(), "height_m": H})

def fern(pid="fern_cluster", seed=3):
    reset(); random.seed(seed)
    fol = mat_pbr("fol_fern_frond", diff=os.path.join(FOL, "fern_frond.png"), nor=os.path.join(FOL, "fern_frond_nrm.png"), roughness=0.75, alpha=True)
    fm = MB(); nf = 22
    for i in range(nf):
        az = i * 2.399 + random.uniform(-0.2, 0.2); el = math.radians(random.uniform(30, 70)); L = random.uniform(0.75, 1.25); W = 0.36 * L
        d = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-math.sin(az), math.cos(az), 0))
        pts = []; p = Vector((d.x * 0.05, d.y * 0.05, 0.02)); ang = el; seg = 8
        for k in range(seg + 1):
            pts.append(p.copy()); dirv = d * math.cos(ang) + Vector((0, 0, math.sin(ang))); p += dirv * L / seg; ang -= math.radians(random.uniform(9, 14))
        twist = random.uniform(-0.3, 0.3)
        prev = None
        for k, q in enumerate(pts):
            t = k / seg; sd = (side * math.cos(twist * t) + Vector((0, 0, 1)) * math.sin(twist * t)).normalized()
            n = (Vector((0, 0, 1)) + d * 0.35).normalized()
            a = fm.vert(q - sd * W / 2, n); b = fm.vert(q + sd * W / 2, n)
            if prev: fm.face([prev[0], prev[1], b, a], [(0, (k - 1) / seg), (1, (k - 1) / seg), (1, t), (0, t)], 0)
            prev = (a, b)
    fm.build(pid, [fol])
    export(pid, {"fronds": nf})

def boulder(pid, size, seed, tex):
    reset(); random.seed(seed)
    m = mat_pbr("rock_" + tex, **ph(tex), color=(1, 1, 1))
    def make(name, subdiv, mat_list):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0)
        off = Vector((seed * 3.1, seed * 1.7, seed * 0.3))
        for v in bm.verts:
            p = v.co.copy(); n = noise.fractal(p * 1.3 + off, 1.0, 2.0, 4) * 0.22 + noise.noise(p * 3.5 + off) * 0.05
            p *= 1 + n; p.x *= size[0] / 2; p.y *= size[1] / 2; p.z *= size[2] / 2
            if p.z < -size[2] * 0.18: p.z = -size[2] * 0.18 + (p.z + size[2] * 0.18) * 0.15   # flattened bed
            v.co = p
        mn = min(v.co.z for v in bm.verts)
        for v in bm.verts: v.co.z -= mn + 0.25   # 0.25 m embed below the ground line (y=0)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        if mat_list:
            uvl = me.uv_layers.new(name="UVMap")
            for poly in me.polygons:
                n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
                for l in poly.loop_indices:
                    co = me.vertices[me.loops[l].vertex_index].co
                    uv = (co.x, co.y) if ax == 2 else ((co.x, co.z) if ax == 1 else (co.y, co.z))
                    uvl.data[l].uv = (uv[0] / 1.6, uv[1] / 1.6)
                poly.use_smooth = True
            me.materials.append(mat_list[0])
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
    make(pid, 4, [m]); make(pid + "_col-convcolonly", 2, [])
    export(pid, {"size_m": size, "embed_m": 0.25})

def trailhead_sign(pid="trailhead_sign"):
    reset()
    wood = mat_pbr("weathered_planks", **ph("weathered_planks"), color=(1, 1, 1))
    post = mat_pbr("post_wood", **ph("weathered_planks"), color=(0.85, 0.8, 0.75))
    paint = mat_pbr("routed_paint_cream", color=(0.86, 0.8, 0.62), roughness=0.6)
    blaze = mat_pbr("blaze_gold_FFCC40", color=(1.0, 0.6038, 0.0513), roughness=0.5)   # #FFCC40 in linear
    mb = MB()
    for x in (-0.68, 0.68): box(mb, (x, 0, 1.1), (0.11, 0.11, 2.2), 1, uv_scale=1.0, skip_bottom=True)
    box(mb, (0, 0, 1.55), (1.6, 0.06, 0.66), 0, uv_scale=1.6)
    box(mb, (0, 0, 1.55), (1.66, 0.075, 0.04), 1, uv_scale=1.6, rot=None)
    for s in (-1, 1):   # little gable roof
        rot = Matrix.Rotation(s * math.radians(28), 3, "Y")
        box(mb, (s * 0.44, 0, 2.18), (0.98, 0.34, 0.035), 0, uv_scale=1.0, rot=rot)
    box(mb, (-0.68, -0.058, 1.72), (0.06, 0.004, 0.14), 3)   # gold blaze on the left post front
    box(mb, (-0.55, -0.034, 1.78), (0.08, 0.004, 0.08), 3)   # small gold disc marker on the board
    mb.build(pid, [wood, post, paint, blaze])
    # routed lettering (Blender built-in font -> mesh), cream paint, on the front (-Y) face
    lines = [("OVERLOOK TRAIL", 0.11, 1.70), ("0.8 mi  -  80 m climb", 0.07, 1.53), ("HARBOR VALLEY  PARKS", 0.055, 1.33)]
    for i, (txt, sz, z) in enumerate(lines):
        cu = bpy.data.curves.new(f"t{i}", "FONT"); cu.body = txt; cu.size = sz; cu.extrude = 0.004; cu.resolution_u = 2; cu.align_x = "CENTER"
        ob = bpy.data.objects.new(f"{pid}_text{i}", cu); bpy.context.scene.collection.objects.link(ob)
        ob.rotation_euler = (math.radians(90), 0, 0); ob.location = (0, -0.036, z)
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.object.convert(target="MESH"); ob.data.materials.clear(); ob.data.materials.append(paint)
        bpy.ops.object.select_all(action="DESELECT")
    collider_box(pid + "_col", (0, 0, 1.12), (1.7, 0.2, 2.24))
    export(pid)

def footbridge(pid="footbridge", span=12.6):
    reset(); random.seed(4)
    logm = mat_pbr("log_bark", **ph("pine_bark"), color=(0.9, 0.85, 0.8))
    plank = mat_pbr("deck_planks", **ph("weathered_planks"), color=(1, 1, 1))
    blaze = mat_pbr("blaze_gold_FFCC40", color=(1.0, 0.6038, 0.0513), roughness=0.5)
    mb = MB(); h = span / 2; r = 0.22
    for x in (-0.72, 0.72):
        tube(mb, [Vector((x, -h, r)), Vector((x, 0, r - 0.03)), Vector((x, h, r))], [r, r * 0.95, r * 0.9], 10, 0, u_rep=2, v_len=1.6)
    y = -h + 0.12; deck = 2 * r
    while y < h - 0.1:
        w = 0.2 + random.uniform(-0.01, 0.01); dz = random.uniform(-0.008, 0.008)
        box(mb, (random.uniform(-0.03, 0.03), y, deck + 0.03 + dz), (1.8, w, 0.06), 1, uv_scale=1.8, skip_bottom=True,
            rot=Matrix.Rotation(random.uniform(-0.015, 0.015), 3, "Z"))
        y += 0.22
    top = deck + 0.06
    for x in (-0.86, 0.86):
        for k in range(7):
            yy = -h + 0.4 + k * (span - 0.8) / 6
            box(mb, (x, yy, top + 0.5), (0.1, 0.1, 1.0), 1, uv_scale=1.0)
        tube(mb, [Vector((x, -h + 0.3, top + 1.0)), Vector((x, h - 0.3, top + 1.0))], [0.06, 0.06], 8, 0, u_rep=1, v_len=1.0)
        tube(mb, [Vector((x, -h + 0.3, top + 0.5)), Vector((x, h - 0.3, top + 0.5))], [0.045, 0.045], 6, 0, u_rep=1, v_len=1.0)
    box(mb, (-0.86, -h + 0.4 - 0.051, top + 0.75), (0.06, 0.004, 0.14), 2)  # trail blaze on first post
    mb.build(pid, [logm, plank, blaze])
    collider_box(pid + "_deck_col", (0, 0, top / 2), (1.9, span, top))
    for x in (-0.86, 0.86): collider_box(pid + f"_rail{'L' if x < 0 else 'R'}_col", (x, 0, top + 0.55), (0.12, span - 0.6, 1.1))
    export(pid, {"span_m": span, "deck_height_m": round(top, 3)})

def streetlamp(pid="sodium_streetlamp"):
    reset()
    galv = mat_pbr("galvanized_steel", color=(0.56, 0.57, 0.57), roughness=0.42, metallic=0.85)
    housing = mat_pbr("luminaire_housing", color=(0.42, 0.43, 0.42), roughness=0.5, metallic=0.6)
    conc = mat_pbr("concrete_footing", color=(0.5, 0.49, 0.46), roughness=0.9)
    lens = mat_pbr("sodium_lens_FF9A3C", color=(1.0, 0.33, 0.045), roughness=0.3,
                   emission=(1.0, 0.3297, 0.0451), emission_strength=6.0)   # #FF9A3C linear
    mb = MB()
    tube(mb, [Vector((0, 0, -0.2)), Vector((0, 0, 0.25))], [0.26, 0.24], 12, 2, u_rep=1, v_len=1)
    cap = [mb.vert((0.24 * math.cos(a), 0.24 * math.sin(a), 0.25), (0, 0, 1)) for a in [2 * math.pi * k / 12 for k in range(12)]]
    mb.face(cap, [(0.5 + 0.5 * math.cos(2 * math.pi * k / 12), 0.5 + 0.5 * math.sin(2 * math.pi * k / 12)) for k in range(12)], 2)
    H = 8.2
    tube(mb, [Vector((0, 0, 0.2)), Vector((0, 0, H * 0.5)), Vector((0, 0, H))], [0.11, 0.09, 0.065], 10, 0, u_rep=1, v_len=2)
    arm = [Vector((0, 0, H - 0.6))]
    for k in range(1, 9):
        t = k / 8; arm.append(Vector((0, -2.3 * t, H - 0.6 + 0.75 * math.sin(t * math.pi / 2))))
    tube(mb, arm, [0.05] * len(arm), 8, 0, u_rep=1, v_len=1)
    # cobra-head luminaire (flattened, tapered ellipsoid) at the arm tip, lens underneath
    hc = Vector((0, -2.75, H + 0.1))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=1.0)
    for v in bm.verts:
        p = v.co; taper = 1.0 - 0.35 * max(0, -p.y * 0)
        v.co = Vector((p.x * 0.24 * (1 - 0.3 * (p.y + 1) / 2), p.y * 0.42, p.z * 0.11 if p.z > 0 else p.z * 0.04)) + hc
    me = bpy.data.meshes.new("head"); bm.to_mesh(me); bm.free()
    head = bpy.data.objects.new(pid + "_head", me); bpy.context.scene.collection.objects.link(head)
    uvl = me.uv_layers.new(name="UVMap")
    me.materials.append(housing); me.materials.append(lens)
    for poly in me.polygons:
        poly.use_smooth = True
        if poly.center.z < hc.z - 0.005: poly.material_index = 1
    mb.build(pid, [galv, housing, conc])
    a = bpy.data.objects.new(pid + "_light_anchor", None); a.location = (0, -2.75, H + 0.02); bpy.context.scene.collection.objects.link(a)
    collider_cyl(pid + "_col", H, 0.13)
    export(pid, {"height_m": H, "light_anchor_blender": [0, -2.75, H + 0.02], "light_anchor_godot": [0, H + 0.02, 2.75], "lamp_colour": "#FF9A3C"})

# ------------------------------------------------------------------ district props (Dec 9; all textures ours: textures/district)
DT = os.path.join(KIT, "textures", "district")
def dtex(name, nor=True):
    d = dict(diff=os.path.join(DT, name + ".png"))
    if nor and os.path.exists(os.path.join(DT, name + "_nrm.png")): d["nor"] = os.path.join(DT, name + "_nrm.png")
    return d
def lin(hexs):
    c = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def stone(name, size, seed, mat, loc, rotz=0.0, subdiv=2, jag=0.18):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=1.0); off = Vector((seed * 2.3, seed * 0.7, seed * 1.9))
    for v in bm.verts:
        p = v.co.copy(); p *= 1 + noise.fractal(p * 1.4 + off, 1.0, 2.0, 3) * jag
        p.x *= size[0] / 2; p.y *= size[1] / 2; p.z *= size[2] / 2
        v.co = Matrix.Rotation(rotz, 3, "Z") @ p + Vector(loc)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for l in poly.loop_indices:
            co = me.vertices[me.loops[l].vertex_index].co
            uv = (co.x, co.y) if ax == 2 else ((co.x, co.z) if ax == 1 else (co.y, co.z)); uvl.data[l].uv = (uv[0] / 1.2, uv[1] / 1.2)
        poly.use_smooth = True
    me.materials.append(mat); ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob
def disc(mb, c, r, seg, mat, z_up=True):
    ids = [mb.vert((c[0] + r * math.cos(2 * math.pi * k / seg), c[1] + r * math.sin(2 * math.pi * k / seg), c[2]), (0, 0, 1 if z_up else -1)) for k in range(seg)]
    if not z_up: ids.reverse()
    mb.face(ids, [(0.5 + 0.5 * math.cos(2 * math.pi * k / seg), 0.5 + 0.5 * math.sin(2 * math.pi * k / seg)) for k in range(seg)], mat)
def anchor(name, loc):
    a = bpy.data.objects.new(name, None); a.location = loc; bpy.context.scene.collection.objects.link(a)
def g_anchor(b): return [round(b[0], 3), round(b[2], 3), round(-b[1], 3)]

def campus_banner_post(pid="campus_banner_post"):
    """Harbor State Campus Hill: sandstone plinth, black iron pole, two crimson/gold banners, warm 3000 K lantern on top."""
    reset()
    sand = mat_pbr("sandstone_ashlar", **dtex("sandstone_ashlar"), color=(1, 1, 1), roughness=0.85)
    iron = mat_pbr("painted_iron_black", color=(0.035, 0.037, 0.04), roughness=0.38, metallic=0.75)
    cloth = mat_pbr("fol_banner_cloth", **dtex("banner_cloth", False), color=(1, 1, 1), roughness=0.9)
    lens = mat_pbr("lens_campus_FFD9A8", color=lin("#FFD9A8"), roughness=0.25, emission=lin("#FFD9A8"), emission_strength=5.0)
    mb = MB()
    box(mb, (0, 0, 0.45), (0.62, 0.62, 0.9), 0, uv_scale=1.0)                 # plinth (sinks 0 m; base flush)
    box(mb, (0, 0, 0.95), (0.74, 0.74, 0.1), 0, uv_scale=1.0)                 # cap stone
    tube(mb, [Vector((0, 0, 1.0)), Vector((0, 0, 3.0)), Vector((0, 0, 4.5))], [0.075, 0.065, 0.055], 10, 1, u_rep=1, v_len=2)
    tube(mb, [Vector((0, 0, 1.0)), Vector((0, 0, 1.25))], [0.11, 0.09], 10, 1, u_rep=1, v_len=1)   # collar
    for z in (4.05, 2.35):                                                      # banner arms (both sides, along X)
        tube(mb, [Vector((-0.78, 0, z)), Vector((0.78, 0, z))], [0.022, 0.022], 6, 1, u_rep=1, v_len=1)
        for x in (-0.78, 0.78): disc(mb, (x, 0, z + 0.02), 0.035, 6, 1)
    for x in (-0.46, 0.46):                                                     # banners face +/-Y (front/back), double sided
        card(mb, Vector((x, 0, 2.38)), Vector((0, 0, 1)), Vector((1, 0, 0)), 1.62, 0.6, 2, (0, -1, 0))
    # lantern: square iron cage + warm glass + cap
    box(mb, (0, 0, 4.55), (0.26, 0.26, 0.06), 1)
    for sx in (-1, 1):
        for sy in (-1, 1): box(mb, (sx * 0.12, sy * 0.12, 4.79), (0.025, 0.025, 0.42), 1)
    box(mb, (0, 0, 4.79), (0.2, 0.2, 0.38), 3)
    for s in (-1, 1):
        box(mb, (0, s * 0.1, 5.07), (0.34, 0.2, 0.03), 1, rot=Matrix.Rotation(s * math.radians(-32), 3, "X"))
    tube(mb, [Vector((0, 0, 5.12)), Vector((0, 0, 5.26))], [0.03, 0.012], 6, 1, u_rep=1, v_len=1)
    mb.build(pid, [sand, iron, cloth, lens])
    b = (0, 0, 4.79); anchor(pid + "_light_anchor", b)
    collider_box(pid + "_col", (0, 0, 0.5), (0.74, 0.74, 1.0)); collider_cyl(pid + "_pole_col", 4.4, 0.08, 1.0)
    export(pid, {"height_m": 5.26, "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFD9A8"})

def industrial_utility_shed(pid="industrial_utility_shed"):
    """Creek & Industrial Flats: corrugated steel utility shed on a slab, roll-up door, caged mercury work light, W-beam guardrail."""
    reset()
    corr = mat_pbr("corrugated_paint", **dtex("corrugated_paint"), color=(1, 1, 1), roughness=0.62, metallic=0.35)
    conc = mat_pbr("concrete_slab_stained", color=(0.46, 0.45, 0.42), roughness=0.92)
    galv = mat_pbr("galvanized_steel", color=(0.56, 0.57, 0.57), roughness=0.42, metallic=0.85)
    door = mat_pbr("rollup_door_grey", color=(0.30, 0.31, 0.30), roughness=0.55, metallic=0.5)
    lens = mat_pbr("lens_mercury_D9F2E6", color=lin("#D9F2E6"), roughness=0.25, emission=lin("#D9F2E6"), emission_strength=5.0)
    trim = mat_pbr("safety_yellow_paint", color=lin("#E0B020"), roughness=0.55)
    mb = MB(); W, D, H1, H2 = 4.2, 3.2, 3.0, 2.6; yc = 0.42
    box(mb, (0, yc, 0.06), (W + 0.5, D + 0.5, 0.2), 1, uv_scale=2.0)         # slab (0.04 m sunk)
    # walls as one box + mono-pitch roof slab sloping back
    box(mb, (0, yc, 0.16 + H2 / 2), (W, D, H2), 0, uv_scale=2.0, skip_bottom=True)
    # front gable band to the higher front edge
    mb2 = MB()
    rh = H1 - H2
    pts = [(-W / 2, yc - D / 2, 0.16 + H2), (W / 2, yc - D / 2, 0.16 + H2), (W / 2, yc - D / 2, 0.16 + H1), (-W / 2, yc - D / 2, 0.16 + H1)]
    ids = [mb.vert(p, (0, -1, 0)) for p in pts]; mb.face(ids, [(0, 0), (2.1, 0), (2.1, rh / 2), (0, rh / 2)], 0)
    for sx in (-1, 1):
        tri = [(sx * W / 2, yc - D / 2, 0.16 + H2), (sx * W / 2, yc + D / 2, 0.16 + H2), (sx * W / 2, yc - D / 2, 0.16 + H1)]
        if sx < 0: tri = [tri[0], tri[2], tri[1]]
        ids = [mb.vert(p, (sx, 0, 0)) for p in tri]; mb.face(ids, [(0, 0), (1.6, 0), (0, rh / 2)], 0)
    ang = math.atan2(rh, D)
    box(mb, (0, yc, 0.16 + (H1 + H2) / 2 + 0.05), (W + 0.4, D / math.cos(ang) + 0.4, 0.06), 0, uv_scale=2.0, rot=Matrix.Rotation(-ang, 3, "X"))
    box(mb, (0, yc - D / 2 - 0.01, 0.16 + 1.15), (2.2, 0.04, 2.3), 3, uv_scale=2.3)   # roll-up door
    box(mb, (0, yc - D / 2 - 0.02, 0.16 + 2.36), (2.4, 0.06, 0.12), 5)                  # door header (yellow)
    # caged work light above the door
    box(mb, (0, yc - D / 2 - 0.18, 0.16 + 2.62), (0.42, 0.3, 0.16), 2)
    box(mb, (0, yc - D / 2 - 0.2, 0.16 + 2.53), (0.34, 0.24, 0.03), 4)
    for x in (-0.18, 0, 0.18): box(mb, (x, yc - D / 2 - 0.2, 0.16 + 2.5), (0.015, 0.26, 0.015), 2)
    # W-beam guardrail in front (along X), posts every ~1.6 m
    yr = -2.2
    for k in range(5):
        x = -3.2 + k * 1.6; box(mb, (x, yr + 0.06, 0.38), (0.15, 0.1, 1.0), 2)
    for dz in (0.58, 0.72):
        box(mb, (0, yr - 0.01, dz), (6.8, 0.06, 0.12), 2, uv_scale=1.0)
    for x in (-3.4, 3.4): box(mb, (x, yr - 0.01, 0.65), (0.06, 0.12, 0.3), 5)          # yellow end caps
    mb.build(pid, [corr, conc, galv, door, lens, trim], smooth=False)
    b = (0, yc - D / 2 - 0.2, 0.16 + 2.5); anchor(pid + "_light_anchor", b)
    collider_box(pid + "_col", (0, yc, 0.16 + H1 / 2), (W + 0.2, D + 0.2, H1)); collider_box(pid + "_rail_col", (0, yr, 0.45), (6.9, 0.2, 0.9))
    export(pid, {"footprint_m": [6.9, 4.9], "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b), "lamp_colour": "#D9F2E6"})

def wetland_boardwalk_reeds(pid="wetland_boardwalk_reeds", L=4.0):
    """Wetland / Swamp Basin: 4 m boardwalk segment running along +Z (chain them end to end), cedar planks on posts, reed clumps both sides."""
    reset(); random.seed(12)
    cedar = mat_pbr("weathered_cedar", **dtex("weathered_cedar"), color=(1, 1, 1), roughness=0.82)
    post = mat_pbr("post_cedar_dark", **dtex("weathered_cedar"), color=(0.62, 0.58, 0.54), roughness=0.9)
    reed = mat_pbr("fol_reed_card", **dtex("reed_card", False), color=(1, 1, 1), roughness=0.75, alpha=True)
    mb = MB(); deck = 0.55; Wd = 1.4
    for x in (-0.55, 0.55):                                                      # stringers along Y
        box(mb, (x, 0, deck - 0.14), (0.1, L, 0.18), 1, uv_scale=1.0)
    y = -L / 2 + 0.08
    while y < L / 2 - 0.05:
        box(mb, (random.uniform(-0.02, 0.02), y, deck - 0.02), (Wd, 0.15, 0.04), 0, uv_scale=1.4, skip_bottom=True,
            rot=Matrix.Rotation(random.uniform(-0.02, 0.02), 3, "Z")); y += 0.17
    for yy in (-L / 2 + 0.25, L / 2 - 0.25):
        for x in (-0.55, 0.55): box(mb, (x, yy, (deck - 0.25) / 2 - 0.3), (0.14, 0.14, deck - 0.25 + 0.6), 1)   # posts sink 0.6 m
    for x in (-0.72, 0.72): box(mb, (x, 0, deck + 0.07), (0.08, L, 0.1), 1, uv_scale=1.0)                      # kick rails
    for side in (-1, 1):                                                         # reed clumps, 3 per side, crossed cards
        for k in range(3):
            cx = side * random.uniform(1.15, 1.7); cy = -L / 2 + (k + 0.5) * L / 3 + random.uniform(-0.3, 0.3)
            h = random.uniform(1.4, 2.0); w = random.uniform(0.9, 1.3)
            for a in (0.0, math.pi / 2):
                a2 = a + random.uniform(-0.3, 0.3); sd = Vector((math.cos(a2), math.sin(a2), 0))
                card(mb, Vector((cx, cy, -0.15)), Vector((0, 0, 1)), sd, h, w, 2, Vector((-sd.y, sd.x, 0)))
    mb.build(pid, [cedar, post, reed])
    collider_box(pid + "_deck_col", (0, 0, deck / 2), (Wd, L, deck))
    export(pid, {"length_m": L, "deck_height_m": deck, "chain_axis": "+Z (segment spans z -2..+2)"})

def ridge_lantern_cairn(pid="ridge_lantern_cairn"):
    """High Ridge / Aethermoor Threshold: stacked lichen granite cairn with a brass lantern (gold glow) on top."""
    reset(); random.seed(5)
    gran = mat_pbr("granite_lichen", **dtex("granite_lichen"), color=(1, 1, 1), roughness=0.88)
    brass = mat_pbr("aged_brass", color=lin("#B08A3E"), roughness=0.32, metallic=1.0)
    lens = mat_pbr("lens_brass_FFC870", color=lin("#FFC870"), roughness=0.2, emission=lin("#FFC870"), emission_strength=6.0)
    teal = mat_pbr("aether_teal_inlay", color=lin("#3FC6B4"), roughness=0.3, emission=lin("#3FC6B4"), emission_strength=1.2)
    z = -0.15
    specs = [(1.5, 1.3, 0.5), (1.2, 1.05, 0.42), (0.95, 0.85, 0.38), (0.75, 0.7, 0.32), (0.6, 0.55, 0.28)]
    for i, (sx, sy, sz) in enumerate(specs):
        stone(f"{pid}_stone{i}", (sx, sy, sz), 3 + i * 5, gran, (random.uniform(-0.04, 0.04), random.uniform(-0.04, 0.04), z + sz * 0.42), random.uniform(0, 3))
        z += sz * 0.8
    mb = MB(); top = z - 0.02
    tube(mb, [Vector((0, 0, top - 0.05)), Vector((0, 0, top + 0.12))], [0.13, 0.11], 10, 0, u_rep=1, v_len=1)   # brass socket
    disc(mb, (0, 0, top + 0.12), 0.11, 10, 0)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        tube(mb, [Vector((0.1 * math.cos(a), 0.1 * math.sin(a), top + 0.12)), Vector((0.1 * math.cos(a), 0.1 * math.sin(a), top + 0.5))], [0.012, 0.012], 5, 0, u_rep=1, v_len=1)
    tube(mb, [Vector((0, 0, top + 0.14)), Vector((0, 0, top + 0.31)), Vector((0, 0, top + 0.48))], [0.055, 0.08, 0.055], 10, 1, u_rep=1, v_len=1)
    tube(mb, [Vector((0, 0, top + 0.5)), Vector((0, 0, top + 0.62)), Vector((0, 0, top + 0.72))], [0.14, 0.07, 0.015], 10, 0, u_rep=1, v_len=1)
    tube(mb, [Vector((0, 0, top + 0.72)), Vector((0, 0, top + 0.8))], [0.02, 0.02], 6, 0, u_rep=1, v_len=1)
    box(mb, (0, -0.70, 0.12), (0.34, 0.03, 0.2), 2, rot=Matrix.Rotation(math.radians(-25), 3, "X"))   # teal Aethermoor rune plaque on the base, front
    mb.build(pid + "_lantern", [brass, lens, teal])
    b = (0, 0, top + 0.31); anchor(pid + "_light_anchor", b)
    collider_cyl(pid + "_col", z + 0.15, 0.7, -0.15, seg=10)
    export(pid, {"height_m": round(top + 0.8, 2), "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFC870", "climbable": True})

BUILD = {
    "fir_a": lambda: fir("fir_a", H=28.0, h0=7.0, Rmax=4.8, seed=21, whorl=0.4, nbr=8),
    "fir_b": lambda: fir("fir_b", H=19.0, h0=2.4, Rmax=3.6, seed=34, trunk_r=0.3, whorl=0.42, nbr=6),
    "alder": lambda: alder("alder"),
    "fern_cluster": lambda: fern(),
    "boulder_a": lambda: boulder("boulder_a", (2.4, 1.8, 1.5), 3, "mossy_rock"),
    "boulder_b": lambda: boulder("boulder_b", (1.4, 1.15, 0.85), 8, "rock_pitted_mossy"),
    "trailhead_sign": lambda: trailhead_sign(),
    "footbridge": lambda: footbridge(),
    "sodium_streetlamp": lambda: streetlamp(),
    "campus_banner_post": lambda: campus_banner_post(),
    "industrial_utility_shed": lambda: industrial_utility_shed(),
    "wetland_boardwalk_reeds": lambda: wetland_boardwalk_reeds(),
    "ridge_lantern_cairn": lambda: ridge_lantern_cairn(),
}
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for pid in (argv or list(BUILD)):
    BUILD[pid]()
