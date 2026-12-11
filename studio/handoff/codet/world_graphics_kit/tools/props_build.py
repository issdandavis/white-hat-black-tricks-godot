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

# ------------------------------------------------------------------ town shells + micro-path props (Dec 10; textures ours: textures/town)
TT = os.path.join(KIT, "textures", "town")
def ttex(name, nor=True):
    d = dict(diff=os.path.join(TT, name + ".png"))
    if nor and os.path.exists(os.path.join(TT, name + "_nrm.png")): d["nor"] = os.path.join(TT, name + "_nrm.png")
    return d
def tmats():
    """shared town material set; Godot keys on the names: win_* = mood-driven window glow, sign_* = swappable sign row,
    awning_* = swappable awning cloth, lens_* = lamp lens (lamp_color)."""
    return dict(
        brick=mat_pbr("town_brick_weathered", **ttex("brick_weathered"), color=(1, 1, 1), roughness=0.88),
        clap=mat_pbr("town_clapboard_paint", **ttex("clapboard_paint"), color=(1, 1, 1), roughness=0.8),
        conc=mat_pbr("town_concrete_cast", **ttex("concrete_cast"), color=(1, 1, 1), roughness=0.9),
        trim=mat_pbr("town_trim_paint_cream", color=lin("#D8D0BC"), roughness=0.6),
        wood=mat_pbr("town_storefront_paint_dark", color=lin("#23302A"), roughness=0.5),
        shop=mat_pbr("win_shop", **ttex("shop_window", False), color=(1, 1, 1), roughness=0.08),
        sash=mat_pbr("win_sash", **ttex("sash_windows", False), color=(1, 1, 1), roughness=0.08),
        awn=mat_pbr("awning_canvas", **ttex("awning_canvas", False), color=(1, 1, 1), roughness=0.92),
        sign=mat_pbr("sign_boards", **ttex("sign_boards", False), color=(1, 1, 1), roughness=0.55),
        roof=mat_pbr("town_roof_membrane", color=lin("#2B2B2C"), roughness=0.85),
        shingle=mat_pbr("town_roof_shingle", color=lin("#3A3C40"), roughness=0.8),
        steel=mat_pbr("town_steel_black", color=lin("#1E2022"), roughness=0.45, metallic=0.8),
        galv=mat_pbr("galvanized_steel", color=(0.56, 0.57, 0.57), roughness=0.42, metallic=0.85),
    )
def wcard(mb, c, w, h, mat, face, uv=(0, 0, 1, 1)):
    """window/sign card centred at c on a wall facing face ('-y','+y','+x','-x'), bottom at c.z - h/2"""
    side, nrm = {"-y": ((1, 0, 0), (0, -1, 0)), "+y": ((-1, 0, 0), (0, 1, 0)), "+x": ((0, 1, 0), (1, 0, 0)), "-x": ((0, -1, 0), (-1, 0, 0))}[face]
    card(mb, Vector(c) - Vector((0, 0, h / 2)), Vector((0, 0, 1)), Vector(side), h, w, mat, nrm, uv)
SASH = [(0, 0.5, 0.5, 1), (0.5, 0.5, 1, 1), (0, 0, 0.5, 0.5), (0.5, 0, 1, 0.5)]   # lit curtain, lit blind, dark, TV glow
def sash_window(mb, c, face, w, h, mi, k, depth=0.06):
    """punched sash window: glass card (atlas cell k), concrete lintel + sill proud of the wall"""
    n = {"-y": Vector((0, -1, 0)), "+y": Vector((0, 1, 0)), "+x": Vector((1, 0, 0)), "-x": Vector((-1, 0, 0))}[face]
    along = Vector((abs(n.y), abs(n.x), 0))
    c = Vector(c); wcard(mb, c + n * 0.012, w, h, mi["sash"], face, SASH[k % 4])
    sz = lambda a, b, t: (a * along.x + b * abs(n.x), a * along.y + b * abs(n.y), t)
    box(mb, c + n * depth + Vector((0, 0, h / 2 + 0.11)), sz(w + 0.3, 0.14, 0.22), mi["conc"], uv_scale=2.0)   # lintel
    box(mb, c + n * 0.09 + Vector((0, 0, -h / 2 - 0.04)), sz(w + 0.2, 0.2, 0.08), mi["conc"], uv_scale=2.0)   # sill
def build_mb(pid, mi, mb):
    names = list(mi.keys()); ob = mb.build(pid, [mi[k] for k in names]); return ob
class TMB(MB):
    """MB keyed by material objects (slot index assigned on first use)"""
    def __init__(s): super().__init__(); s.mats = []
    def face(s, idx, uvs, mat=0):
        if not isinstance(mat, int):
            if mat not in s.mats: s.mats.append(mat)
            mat = s.mats.index(mat)
        super().face(idx, uvs, mat)
    def done(s, name, smooth=False): return s.build(name, s.mats, smooth=smooth)
def hull_collider(name, pts):
    bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=vs)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name + "-convcolonly", me); bpy.context.scene.collection.objects.link(ob); return ob
def awning(mb, mi, x0, x1, y_wall, z_top, proj, drop, mat=None, axis="x", sign=-1):
    """sloped fabric awning along a wall: axis='x' -> wall in the XZ plane at y_wall, projects toward sign*Y;
    axis='y' -> wall at x=y_wall, projects toward sign*X. Valance strip + 2 steel brackets."""
    m = mat or mi["awn"]; ang = math.atan2(drop, proj); L = math.hypot(proj, drop); W = x1 - x0; mid = (x0 + x1) / 2
    if axis == "x":
        c = (mid, y_wall + sign * proj / 2, z_top - drop / 2)
        box(mb, c, (W, L, 0.04), m, uv_scale=2.4, rot=Matrix.Rotation(-sign * ang, 3, "X"))
        wcard(mb, (mid, y_wall + sign * (proj + 0.02), z_top - drop - 0.14), W, 0.28, m, "-y" if sign < 0 else "+y")
        for x in (x0 + 0.1, x1 - 0.1):
            tube(mb, [Vector((x, y_wall, z_top - drop - 0.45)), Vector((x, y_wall + sign * proj, z_top - drop))], [0.018, 0.018], 6, mi["steel"], u_rep=1, v_len=1)
    else:
        c = (y_wall + sign * proj / 2, mid, z_top - drop / 2)
        box(mb, c, (L, W, 0.04), m, uv_scale=2.4, rot=Matrix.Rotation(sign * ang, 3, "Y"))
        wcard(mb, (y_wall + sign * (proj + 0.02), mid, z_top - drop - 0.14), W, 0.28, m, "+x" if sign > 0 else "-x")
        for y in (x0 + 0.1, x1 - 0.1):
            tube(mb, [Vector((y_wall, y, z_top - drop - 0.45)), Vector((y_wall + sign * proj, y, z_top - drop))], [0.018, 0.018], 6, mi["steel"], u_rep=1, v_len=1)
def sign_uv(row): return (0.0, 1 - (row + 1) / 4, 1.0, 1 - row / 4)

def town_storefront_brick(pid="town_storefront_brick"):
    """2-storey weathered brick storefront (10 x 14 m): recessed entry between two display windows, striped fabric awning,
    painted sign band, three punched sash windows upstairs, brick parapet with concrete coping; flat roof. Front = +Z."""
    reset(); mi = tmats(); mb = TMB(); W, D, F = 10.0, 14.0, -7.0
    box(mb, (0, 0, 6.3), (W, D, 4.2), mi["brick"], skip_bottom=True)                          # upper storey mass
    box(mb, (0, 0.7, 2.1), (W, D - 1.4, 4.2), mi["brick"], skip_bottom=True)                  # ground floor mass (front set back)
    for x in (-4.65, 4.65): box(mb, (x, F + 0.7, 2.1), (0.7, 1.4, 4.2), mi["brick"])          # end piers
    box(mb, (0, F + 0.7, 3.75), (W - 1.4, 1.4, 0.9), mi["brick"])                             # band behind the sign
    for x0, x1 in ((-4.3, -0.9), (0.9, 4.3)):                                                 # display windows on bulkheads
        xc = (x0 + x1) / 2; w = x1 - x0
        box(mb, (xc, F + 0.7, 0.3), (w, 1.4, 0.6), mi["wood"])
        box(mb, (xc, F + 0.7, 1.95), (w, 1.4, 2.7), mi["wood"])
        wcard(mb, (xc, F - 0.012, 1.95), w - 0.16, 2.58, mi["shop"], "-y")
        s = 1 if xc < 0 else -1                                                                 # glass return into the alcove
        wcard(mb, (x1 + 0.012 if xc < 0 else x0 - 0.012, F + 0.7, 1.95), 1.24, 2.58, mi["shop"], "+x" if xc < 0 else "-x", (0.3, 0, 0.7, 1))
        box(mb, (xc, F - 0.03, 3.3), (w, 0.1, 0.08), mi["wood"])                               # transom bar
    box(mb, (0, F + 1.37, 1.2), (1.2, 0.06, 2.4), mi["wood"])                                  # door (recessed 1.4 m)
    wcard(mb, (0, F + 1.335, 1.45), 0.8, 1.5, mi["shop"], "-y", (0.35, 0.2, 0.65, 0.8))
    box(mb, (0, F + 0.7, 0.02), (1.8, 1.4, 0.04), mi["conc"], uv_scale=2.0)                    # entry floor
    box(mb, (0, F - 0.07, 3.75), (8.8, 0.14, 0.9), mi["wood"])                                 # sign board + painted sign
    wcard(mb, (0, F - 0.145, 3.75), 8.5, 0.82, mi["sign"], "-y", sign_uv(0))
    awning(mb, mi, -4.2, 4.2, F - 0.02, 3.25, 1.6, 0.7)
    for i, x in enumerate((-3.0, 0.0, 3.0)): sash_window(mb, (x, F, 6.15), "-y", 1.15, 1.9, mi, (i * 3 + 1) % 4)
    for i, x in enumerate((-3.0, 0.0, 3.0)): sash_window(mb, (x, -F, 6.15), "+y", 1.0, 1.7, mi, i + 2)
    box(mb, (2.5, -F + 0.04, 1.1), (1.0, 0.08, 2.2), mi["wood"])                               # back (alley) door
    sash_window(mb, (-2.0, -F, 1.9), "+y", 1.2, 1.0, mi, 2)
    box(mb, (0, F - 0.08, 8.32), (W + 0.3, 0.3, 0.24), mi["conc"], uv_scale=2.0)              # cornice
    for c, s in (((0, F + 0.15, 8.9), (W, 0.3, 1.0)), ((0, -F - 0.15, 8.75), (W, 0.3, 0.7)),
                 ((-W / 2 + 0.15, 0, 8.75), (0.3, D, 0.7)), ((W / 2 - 0.15, 0, 8.75), (0.3, D, 0.7))):
        box(mb, c, s, mi["brick"])                                                             # parapet walls
    box(mb, (0, F + 0.15, 9.45), (W + 0.1, 0.45, 0.1), mi["conc"], uv_scale=2.0)              # coping
    box(mb, (0, 0, 8.45), (W - 0.6, D - 0.6, 0.08), mi["roof"])                                # roof membrane
    box(mb, (2.6, 3.0, 8.9), (1.4, 1.0, 0.9), mi["galv"])                                       # rooftop unit
    mb.done(pid)
    b = (0, F - 1.1, 3.0); anchor(pid + "_light_anchor", b)
    collider_box(pid + "_col", (0, 0, 4.7), (W, D, 9.4))
    export(pid, {"footprint_m": [W, D], "height_m": 9.5, "front": "+Z", "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b),
                 "lamp_colour": "#FFC98A", "sign_row": 0, "storeys": 2})

def town_corner_shop_clapboard(pid="town_corner_shop_clapboard"):
    """1-storey timber clapboard corner shop (9 x 11 m), false front with painted sign, gable roof behind, shop windows on
    the front and the +X (corner) side, red striped awning wrapping both. Café / laundromat feel. Front = +Z."""
    reset(); mi = tmats(); mi["awn"] = mat_pbr("awning_canvas_red", **ttex("awning_canvas_red", False), color=(1, 1, 1), roughness=0.92)
    mb = TMB(); W, D, F = 9.0, 11.0, -5.5
    box(mb, (0, 0, 0.12), (W + 0.2, D + 0.2, 0.64), mi["conc"], uv_scale=2.0, skip_bottom=True)   # foundation (sinks 0.2 m)
    box(mb, (0, 0, 2.45), (W, D, 4.0), mi["clap"], uv_scale=1.2, skip_bottom=True)
    box(mb, (0, F + 0.125, 5.65), (W, 0.25, 2.4), mi["clap"], uv_scale=1.2)                   # false front
    box(mb, (0, F + 0.1, 6.92), (W + 0.3, 0.45, 0.16), mi["trim"])                             # cap
    for x in (-W / 2 + 0.06, W / 2 - 0.06): box(mb, (x, F - 0.03, 3.7), (0.16, 0.12, 6.4), mi["trim"])   # corner boards
    box(mb, (W / 2 - 0.06, -F, 2.45), (0.16, 0.16, 4.0), mi["trim"])
    ang = math.atan2(1.95, 4.7); L = math.hypot(4.7, 1.95)
    for s in (-1, 1): box(mb, (s * 2.35, 0.2, 5.46), (L + 0.3, D + 0.4, 0.1), mi["shingle"], rot=Matrix.Rotation(s * ang, 3, "Y"))
    t = [mb.vert((4.5, -F, 4.45), (0, 1, 0)), mb.vert((-4.5, -F, 4.45), (0, 1, 0)), mb.vert((0, -F, 6.3), (0, 1, 0))]
    mb.face(t, [(0, 0), (9 / 1.2, 0), (4.5 / 1.2, 1.85 / 1.2)], mi["clap"])                     # back gable
    # front: big shop window + glass door at the corner
    box(mb, (-1.35, F - 0.05, 0.75), (5.3, 0.12, 0.6), mi["wood"])
    wcard(mb, (-1.35, F - 0.012, 2.1), 5.1, 2.3, mi["shop"], "-y")
    box(mb, (-1.35, F - 0.06, 3.3), (5.3, 0.14, 0.1), mi["trim"])
    box(mb, (2.55, F - 0.03, 1.55), (1.1, 0.08, 2.3), mi["wood"]); wcard(mb, (2.55, F - 0.075, 1.85), 0.7, 1.4, mi["shop"], "-y", (0.6, 0.2, 0.9, 0.8))
    wcard(mb, (0, F - 0.075, 5.4), 7.8, 0.92, mi["sign"], "-y", sign_uv(1))
    box(mb, (0, F - 0.03, 5.4), (8.1, 0.06, 1.1), mi["trim"])
    # corner side (+X): two shop windows
    for yc in (-2.6, 1.0):
        box(mb, (W / 2 + 0.05, yc, 0.75), (0.12, 3.0, 0.6), mi["wood"])
        wcard(mb, (W / 2 + 0.012, yc, 2.1), 2.8, 2.3, mi["shop"], "+x", (0.1, 0, 0.9, 1))
    sash_window(mb, (-2.5, -F, 2.2), "+y", 1.0, 1.4, mi, 2); box(mb, (2.0, -F + 0.04, 1.55), (1.0, 0.08, 2.2), mi["wood"])
    sash_window(mb, (-W / 2, 0.0, 2.2), "-x", 1.0, 1.4, mi, 0)
    awning(mb, mi, -4.4, 4.4, F - 0.02, 3.45, 1.5, 0.65)
    awning(mb, mi, -5.3, 3.0, W / 2 + 0.02, 3.45, 1.5, 0.65, axis="y", sign=1)
    mb.done(pid)
    b = (0, F - 1.0, 3.0); anchor(pid + "_light_anchor", b)
    collider_box(pid + "_col", (0, 0, 3.5), (W, D, 7.0))
    export(pid, {"footprint_m": [W, D], "height_m": 7.0, "front": "+Z", "corner_side": "+X", "light_anchor_blender": list(b),
                 "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFC98A", "sign_row": 1, "storeys": 1})

def town_walkup_apartments(pid="town_walkup_apartments"):
    """3-storey brick + cast-concrete walk-up apartment block (14 x 12 m): concrete plinth and belt courses, recessed
    entry with stoop and canopy, 13 lit/dark sash windows per long side, steel fire-escape balconies on +X, parapet."""
    reset(); mi = tmats(); mb = TMB(); W, D, F = 14.0, 12.0, -6.0
    box(mb, (0, 0, 0.2), (W + 0.2, D + 0.2, 0.8), mi["conc"], uv_scale=2.0, skip_bottom=True)
    box(mb, (0, 0, 5.55), (W, D, 9.9), mi["brick"], skip_bottom=True)
    for z in (3.9, 7.2): box(mb, (0, 0, z), (W + 0.12, D + 0.12, 0.25), mi["conc"], uv_scale=2.0)
    box(mb, (0, 0, 10.62), (W + 0.4, D + 0.4, 0.3), mi["conc"], uv_scale=2.0)
    for c, s in (((0, F + 0.15, 11.1), (W, 0.3, 0.7)), ((0, -F - 0.15, 11.1), (W, 0.3, 0.7)),
                 ((-W / 2 + 0.15, 0, 11.1), (0.3, D, 0.7)), ((W / 2 - 0.15, 0, 11.1), (0.3, D, 0.7))):
        box(mb, c, s, mi["brick"])
    box(mb, (0, 0, 10.8), (W - 0.6, D - 0.6, 0.06), mi["roof"])
    box(mb, (-3.5, 2.0, 11.8), (3.0, 3.0, 2.2), mi["brick"]); box(mb, (3.0, -1.5, 11.3), (1.8, 1.2, 1.0), mi["galv"])
    k = 0
    for fl, zc in enumerate((2.45, 5.75, 9.05)):
        for x in (-5.2, -2.6, 2.6, 5.2) + ((0.0,) if fl else ()):
            sash_window(mb, (x, F, zc), "-y", 1.1, 1.75, mi, (k * 7 + fl) % 4); k += 1
        for x in (-5.2, -2.6, 0.0, 2.6, 5.2):
            sash_window(mb, (x, -F, zc), "+y", 1.1, 1.75, mi, (k * 5 + 1) % 4); k += 1
        for y in (-3.5, 0.0, 3.5):
            sash_window(mb, (W / 2, y, zc), "+x", 1.0, 1.6, mi, (k * 3) % 4); k += 1
            sash_window(mb, (-W / 2, y, zc), "-x", 1.0, 1.6, mi, (k * 3 + 2) % 4); k += 1
    box(mb, (0, F + 0.02, 1.85), (1.6, 0.08, 2.5), mi["wood"]); wcard(mb, (0, F - 0.03, 2.3), 1.2, 1.2, mi["shop"], "-y", (0.3, 0.3, 0.7, 0.7))
    box(mb, (0, F - 0.7, 3.25), (2.8, 1.5, 0.15), mi["conc"], uv_scale=2.0)                     # canopy
    for i in range(3): box(mb, (0, F - 1.0 + i * 0.4 - 0.2 + 0.2, (i + 1) * 0.1), (2.6, 0.4 + 0.0, (i + 1) * 0.2), mi["conc"], uv_scale=2.0)
    for s in (-1, 1): tube(mb, [Vector((s * 1.35, F - 1.2, 0.2)), Vector((s * 1.35, F - 1.2, 1.1)), Vector((s * 1.35, F - 0.1, 1.5))], [0.022] * 3, 6, mi["steel"], u_rep=1, v_len=1)
    for zf in (3.9, 7.2):                                                                        # fire-escape balconies (+X)
        box(mb, (W / 2 + 0.55, 0, zf + 0.05), (1.1, 4.2, 0.06), mi["steel"])
        for y in (-2.1, 2.1): tube(mb, [Vector((W / 2 + 1.1, y, zf)), Vector((W / 2 + 1.1, y, zf + 1.0))], [0.02, 0.02], 5, mi["steel"], u_rep=1, v_len=1)
        tube(mb, [Vector((W / 2, -2.1, zf + 1.0)), Vector((W / 2 + 1.1, -2.1, zf + 1.0)), Vector((W / 2 + 1.1, 2.1, zf + 1.0)), Vector((W / 2, 2.1, zf + 1.0))], [0.022] * 4, 5, mi["steel"], u_rep=1, v_len=1)
    a = math.atan2(3.3, 3.8); box(mb, (W / 2 + 0.55, 0.0, 5.6), (0.7, math.hypot(3.3, 3.8), 0.05), mi["steel"], rot=Matrix.Rotation(a, 3, "X"))
    mb.done(pid)
    b = (0, F - 0.9, 3.0); anchor(pid + "_light_anchor", b)
    collider_box(pid + "_col", (0, 0, 5.7), (W, D, 11.4)); collider_box(pid + "_stoop_col", (0, F - 0.6, 0.3), (2.6, 1.2, 0.6))
    export(pid, {"footprint_m": [W, D], "height_m": 12.9, "front": "+Z", "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b),
                 "lamp_colour": "#FFD9A8", "storeys": 3})

def town_utility_shopfront(pid="town_utility_shopfront"):
    """Compact industrial / utility shopfront for the north flats edge (13 x 10 m): corrugated steel walls on a concrete
    plinth, roll-up door with yellow bollards, lit office window, personnel door, caged mercury wall light, painted
    sign on the front parapet, downspout. Front = +Z."""
    reset(); mi = tmats(); mb = TMB(); W, D, F = 13.0, 10.0, -5.0
    corr = mat_pbr("corrugated_paint", **dtex("corrugated_paint"), color=(1, 1, 1), roughness=0.62, metallic=0.35)
    door = mat_pbr("rollup_door_grey", color=(0.30, 0.31, 0.30), roughness=0.55, metallic=0.5)
    yel = mat_pbr("safety_yellow_paint", color=lin("#E0B020"), roughness=0.55)
    lens = mat_pbr("lens_mercury_D9F2E6", color=lin("#D9F2E6"), roughness=0.25, emission=lin("#D9F2E6"), emission_strength=5.0)
    box(mb, (0, 0, 0.1), (W + 0.2, D + 0.2, 0.6), mi["conc"], uv_scale=2.0, skip_bottom=True)
    box(mb, (0, 0, 3.1), (W, D, 5.4), corr, uv_scale=4.0, skip_bottom=True)
    box(mb, (0, F + 0.1, 6.2), (W, 0.2, 0.8), corr, uv_scale=4.0)
    box(mb, (0, 0.3, 5.95), (W + 0.4, D + 0.8, 0.1), mi["galv"], rot=Matrix.Rotation(math.radians(-2.0), 3, "X"))
    box(mb, (-3.0, F - 0.05, 2.3), (3.8, 0.1, 3.8), door); box(mb, (-3.0, F - 0.12, 4.32), (4.1, 0.25, 0.3), mi["galv"])
    for x in (-5.15, -0.85): tube(mb, [Vector((x, F - 0.5, 0)), Vector((x, F - 0.5, 1.1))], [0.1, 0.1], 10, yel, u_rep=1, v_len=1)
    box(mb, (2.5, F - 0.04, 2.1), (2.8, 0.08, 1.6), mi["galv"]); wcard(mb, (2.5, F - 0.09, 2.1), 2.6, 1.4, mi["shop"], "-y", (0, 0.15, 1, 0.75))
    box(mb, (5.0, F - 0.04, 1.5), (1.0, 0.08, 2.2), mi["wood"])
    box(mb, (0.5, F - 0.08, 5.2), (9.2, 0.1, 1.25), mi["wood"]); wcard(mb, (0.5, F - 0.14, 5.2), 9.0, 1.12, mi["sign"], "-y", sign_uv(3))
    box(mb, (5.0, F - 0.16, 3.05), (0.32, 0.3, 0.2), mi["galv"]); box(mb, (5.0, F - 0.2, 2.86), (0.24, 0.22, 0.16), lens)   # caged wall light
    tube(mb, [Vector((6.35, F - 0.08, 0.4)), Vector((6.35, F - 0.08, 5.8))], [0.05, 0.05], 8, mi["galv"], u_rep=1, v_len=2)
    mb.done(pid)
    b = (5.0, F - 0.45, 2.8); anchor(pid + "_light_anchor", b)
    collider_box(pid + "_col", (0, 0, 3.3), (W, D, 6.6))
    export(pid, {"footprint_m": [W, D], "height_m": 6.6, "front": "+Z", "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b),
                 "lamp_colour": "#D9F2E6", "sign_row": 3, "storeys": 1})

# ---- micro-path kit
def hillside_stair_flight(pid="hillside_stair_flight"):
    """Seattle-style public concrete stairway, one module: 12 risers (0.18 m) x 0.30 m treads + 1.2 m landing = 4.8 m run,
    2.16 m rise, 2.2 m clear width. Climbs toward local -Z (Godot); chain modules end to end (next origin = +2.16 up,
    4.8 m along -Z). Cast-concrete cheek walls reach 3 m below the nosing line so slopes never show a gap; galvanized
    pipe handrails both sides. Ramp-shaped convex collider (31 deg) so a CharacterBody walks it."""
    reset(); mi = tmats(); mb = TMB(); n, r, t, Wd, L = 12, 0.18, 0.30, 2.2, 1.2
    nose = mat_pbr("stair_nosing_worn", color=lin("#77756F"), roughness=0.8)
    for k in range(n):
        top = r * (k + 1); y0 = t * k
        box(mb, (0, y0 + t / 2, top - 1.5), (Wd, t, 3.0), mi["conc"], uv_scale=2.0, skip_bottom=True)
        box(mb, (0, y0 + 0.02, top + 0.004), (Wd, 0.04, 0.012), nose)
    H, S = r * n, t * n
    box(mb, (0, S + L / 2, H - 1.5), (Wd, L, 3.0), mi["conc"], uv_scale=2.0, skip_bottom=True)
    ang = math.atan2(H, S); Ls = math.hypot(S, H)
    for s in (-1, 1):
        x = s * (Wd / 2 + 0.11)
        box(mb, (x, S / 2, H / 2 + 0.2 - 1.45), (0.22, Ls + 0.3, 3.2), mi["conc"], uv_scale=2.0, rot=Matrix.Rotation(ang, 3, "X"))
        box(mb, (x, S + L / 2, H + 0.2 - 1.45), (0.22, L, 2.9), mi["conc"], uv_scale=2.0)
        rail = [Vector((x, -0.25, 0.9)), Vector((x, S, H + 0.9)), Vector((x, S + L, H + 0.9))]
        tube(mb, rail, [0.024] * 3, 8, mi["galv"], u_rep=1, v_len=1)
        for yp in (0.15, S * 0.5, S - 0.1, S + L - 0.15):
            zb = (yp / S) * H + 0.2 if yp <= S else H + 0.2
            zr = (yp / S) * H + 0.9 if yp <= S else H + 0.9
            tube(mb, [Vector((x, yp, zb)), Vector((x, yp, zr))], [0.022, 0.022], 6, mi["galv"], u_rep=1, v_len=1)
    mb.done(pid)
    hw = Wd / 2 + 0.22
    hull_collider(pid + "_col", [(sx * hw, y, z) for sx in (-1, 1) for (y, z) in ((0, 0.0), (0, -1.0), (S, H), (S + L, H), (S + L, H - 1.0), (S, H - 1.0))])
    for s in (-1, 1): collider_box(pid + f"_rail{'L' if s < 0 else 'R'}_col", (s * (Wd / 2 + 0.11), (S + L) / 2, (H + 0.9) / 2 + 0.4), (0.12, S + L, 0.5))
    export(pid, {"rise_m": round(H, 3), "run_m": S + L, "climb_dir": "-Z", "width_m": Wd, "risers": n, "chain": "next origin = (0, +2.16, -4.8) local"})

def timber_path_steps(pid="timber_path_steps"):
    """Trail-crew timber steps (WTA-style): 5 cedar log risers with packed gravel treads, 1.4 m wide, 0.2 m rise x
    0.4 m tread = 2.0 m run, 1.0 m rise (a steep creek bank); climbs toward local -Z; chain like the stair flight.
    Rope-and-post rail on one side."""
    reset(); mi = tmats(); mb = TMB()
    ced = mat_pbr("weathered_cedar", **dtex("weathered_cedar"), color=(1, 1, 1), roughness=0.85)
    grav = mat_pbr("gravel_shoulder", **ttex("gravel_shoulder"), color=(1, 1, 1), roughness=0.95)
    n, r, t, Wd = 5, 0.2, 0.4, 1.4
    for k in range(n):
        top = r * (k + 1); y0 = t * k
        box(mb, (0, y0 + t / 2, top - 0.35), (Wd, t, 0.7), grav, uv_scale=1.5, skip_bottom=True)
        tube(mb, [Vector((-Wd / 2 - 0.15, y0 + 0.06, top - 0.04)), Vector((Wd / 2 + 0.15, y0 + 0.06, top - 0.04))], [0.09, 0.09], 8, ced, u_rep=1, v_len=1)
        for x in (-Wd / 2 - 0.05, Wd / 2 + 0.05):
            tube(mb, [Vector((x, y0 - 0.06, top - 0.5)), Vector((x, y0 - 0.06, top + 0.06))], [0.035, 0.035], 6, mi["galv"], u_rep=1, v_len=1)
    for y in (0.25, 1.85):
        z = (y / 2.0) * 1.0
        tube(mb, [Vector((Wd / 2 + 0.35, y, z - 0.3)), Vector((Wd / 2 + 0.35, y, z + 0.95))], [0.06, 0.055], 8, ced, u_rep=1, v_len=1)
    tube(mb, [Vector((Wd / 2 + 0.35, 0.25, 0.125 + 0.85)), Vector((Wd / 2 + 0.35, 1.85, 0.925 + 0.85))], [0.018, 0.018], 6, ced, u_rep=1, v_len=1)
    mb.done(pid)
    hull_collider(pid + "_col", [(sx * (Wd / 2), y, z) for sx in (-1, 1) for (y, z) in ((0, 0.0), (0, -0.6), (2.0, 1.0), (2.0, 0.4))])
    export(pid, {"rise_m": 1.0, "run_m": 2.0, "climb_dir": "-Z", "width_m": Wd, "chain": "next origin = (0, +1.0, -2.0) local"})

def alley_lane_segment(pid="alley_lane_segment"):
    """6 x 10 m patched-asphalt alley / street-stub slab (top 0.05 m above origin, 0.3 m thick so it rides small slopes)
    with a concrete centre gutter; chain along local Z."""
    reset(); mb = TMB()
    asp = mat_pbr("asphalt_patched", **ttex("asphalt_patched"), color=(1, 1, 1), roughness=0.9)
    gut = mat_pbr("alley_gutter_concrete", color=lin("#4A4946"), roughness=0.9)
    box(mb, (0, 0, -0.1), (6.0, 10.0, 0.3), asp, uv_scale=6.0, skip_bottom=True)
    box(mb, (0, 0, 0.051), (0.35, 10.0, 0.004), gut, uv_scale=2.0)
    mb.done(pid); collider_box(pid + "_col", (0, 0, -0.1), (6.0, 10.0, 0.3))
    export(pid, {"size_m": [6.0, 10.0], "top_m": 0.05, "chain": "along local Z, 10 m pitch"})

def alley_dumpster(pid="alley_dumpster"):
    """2 cu-yd front-load dumpster: painted green steel body with sloped front, two black plastic lids, side pockets, casters. Front = +Z."""
    reset(); mb = TMB()
    grn = mat_pbr("dumpster_green_paint", color=lin("#2F4A35"), roughness=0.55, metallic=0.4)
    lid = mat_pbr("dumpster_lid_black", color=lin("#151617"), roughness=0.6)
    stl = mat_pbr("town_steel_black", color=lin("#1E2022"), roughness=0.45, metallic=0.8)
    box(mb, (0, 0.1, 0.75), (1.9, 0.9, 1.1), grn); box(mb, (0, -0.42, 0.95), (1.9, 0.3, 0.7), grn, rot=Matrix.Rotation(math.radians(-14), 3, "X"))
    box(mb, (0, -0.5, 0.42), (1.9, 0.2, 0.45), grn)
    for x in (-0.47, 0.47): box(mb, (x, -0.02, 1.36), (0.92, 1.2, 0.05), lid, rot=Matrix.Rotation(math.radians(6), 3, "X"))
    for x in (-1.0, 1.0): box(mb, (x, 0, 0.75), (0.1, 0.35, 0.18), stl)
    for x in (-0.8, 0.8):
        for y in (-0.35, 0.4): tube(mb, [Vector((x, y, 0.0)), Vector((x, y, 0.2))], [0.06, 0.06], 8, stl, u_rep=1, v_len=1)
    mb.done(pid); collider_box(pid + "_col", (0, 0, 0.72), (1.9, 1.15, 1.44))
    export(pid, {"size_m": [1.9, 1.2, 1.45]})

def utility_box_pair(pid="utility_box_pair"):
    """Two street utility cabinets (power + telecom) on a concrete pad, with a gas meter stub. Front = +Z."""
    reset(); mi = tmats(); mb = TMB()
    cab = mat_pbr("utility_cabinet_paint", color=lin("#7C8574"), roughness=0.55, metallic=0.3)
    cab2 = mat_pbr("utility_cabinet_grey", color=lin("#8F9290"), roughness=0.5, metallic=0.3)
    box(mb, (0, 0, 0.04), (2.3, 1.0, 0.16), mi["conc"], uv_scale=2.0, skip_bottom=True)
    box(mb, (-0.55, 0, 0.84), (1.0, 0.55, 1.45), cab); box(mb, (-0.55, -0.285, 0.84), (0.01, 0.01, 1.3), mi["steel"])
    box(mb, (-0.55, -0.282, 0.84), (0.012, 0.012, 1.3), mi["steel"]); box(mb, (-0.38, -0.29, 0.9), (0.04, 0.03, 0.2), mi["steel"])
    box(mb, (-0.55, 0, 1.6), (1.06, 0.6, 0.06), cab)
    box(mb, (0.6, 0.02, 0.67), (0.7, 0.45, 1.1), cab2); box(mb, (0.6, 0.02, 1.25), (0.74, 0.5, 0.05), cab2)
    for k in range(5): box(mb, (0.6, -0.205, 0.4 + k * 0.05), (0.5, 0.02, 0.015), mi["steel"])
    mb.done(pid); collider_box(pid + "_col", (0, 0, 0.82), (2.3, 1.0, 1.64))
    export(pid, {"size_m": [2.3, 1.0, 1.64]})

def alley_lamp(pid="alley_lamp"):
    """Overhead alley light: galvanized pole (6.4 m) with a 1.5 m arm and an enamel RLM shade over the lane (arm reaches +Z).
    Warm older-sodium lens; WorldLighting switches it with the street lamps."""
    reset(); mi = tmats(); mb = TMB()
    shade = mat_pbr("rlm_shade_enamel", color=lin("#2E4A3C"), roughness=0.35, metallic=0.3)
    lens = mat_pbr("lens_alley_FFB46B", color=lin("#FFB46B"), roughness=0.25, emission=lin("#FFB46B"), emission_strength=5.0)
    tube(mb, [Vector((0, 0, -0.2)), Vector((0, 0, 6.4))], [0.075, 0.06], 10, mi["galv"], u_rep=1, v_len=2)
    tube(mb, [Vector((0, 0, 6.1)), Vector((0, -0.8, 6.3)), Vector((0, -1.5, 6.3))], [0.035] * 3, 6, mi["galv"], u_rep=1, v_len=1)
    tube(mb, [Vector((0, -1.5, 6.32)), Vector((0, -1.5, 6.14)), Vector((0, -1.5, 5.98))], [0.06, 0.22, 0.36], 14, shade, u_rep=1, v_len=1)
    disc(mb, (0, -1.5, 6.0), 0.17, 12, lens, z_up=False)
    mb.done(pid, smooth=True)
    b = (0, -1.5, 5.9); anchor(pid + "_light_anchor", b)
    collider_cyl(pid + "_col", 6.4, 0.09)
    export(pid, {"height_m": 6.4, "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFB46B"})

def dead_end_barrier(pid="dead_end_barrier"):
    """Street-end barricade: 4.2 m Type-III-style barrier, three rails with yellow/black 45-degree stripes on white steel
    posts, plus a separate post with the yellow DEAD END diamond and a NO OUTLET plate (at +X). Front = +Z."""
    reset(); mi = tmats(); mb = TMB()
    sig = mat_pbr("road_signs", **ttex("road_signs", False), color=(1, 1, 1), roughness=0.45)
    wht = mat_pbr("barrier_white_paint", color=lin("#E4E2DA"), roughness=0.5, metallic=0.2)
    for x in (-1.9, 1.9):
        box(mb, (x, 0, 0.75), (0.1, 0.1, 1.9), wht); box(mb, (x, 0, 0.03), (0.5, 0.6, 0.06), mi["conc"])
    for z in (0.6, 1.0, 1.4):
        box(mb, (0, 0, z), (4.2, 0.04, 0.2), wht)
        for k in range(7):
            x0 = -2.1 + k * 0.6 + 0.3
            wcard(mb, (x0, -0.022, z), 0.6, 0.2, sig, "-y", (0, 0.5, 0.5, 0.5 + 0.5 / 3))
            wcard(mb, (x0, 0.022, z), 0.6, 0.2, sig, "+y", (0, 0.5, 0.5, 0.5 + 0.5 / 3))
    sx = 2.75
    box(mb, (sx, 0, 1.25), (0.06, 0.06, 2.7), mi["galv"])
    c = Vector((sx, -0.04, 2.25)); R = 0.54                                    # diamond (0.76 m sides)
    q = [mb.vert(c + Vector(v), (0, -1, 0)) for v in ((0, 0, -R), (R, 0, 0), (0, 0, R), (-R, 0, 0))]
    mb.face(q, [(0.75, 0.53), (0.97, 0.75), (0.75, 0.97), (0.53, 0.75)], sig)
    q2 = [mb.vert(c + Vector((0, 0.008, 0)) + Vector(v), (0, 1, 0)) for v in ((0, 0, -R), (-R, 0, 0), (0, 0, R), (R, 0, 0))]
    mb.face(q2, [(0, 0), (1, 0), (1, 1), (0, 1)], mi["galv"])
    wcard(mb, (sx, -0.04, 1.45), 0.55, 0.42, sig, "-y", (0.0, 0.07, 0.5, 0.44))
    box(mb, (sx, -0.03, 1.45), (0.57, 0.012, 0.44), mi["galv"])
    mb.done(pid)
    collider_box(pid + "_col", (0, 0, 0.8), (4.2, 0.3, 1.6)); collider_cyl(pid + "_post_col", 2.6, 0.05)
    bpy.data.objects[pid + "_post_col-convcolonly"].location.x = sx
    export(pid, {"width_m": 4.2, "sign_post_x": sx})

def sidewalk_segment(pid="sidewalk_segment"):
    """2.0 x 6.0 m broom-finished concrete sidewalk slab with scored joints, top 0.15 m (curb face on local -X = road side).
    Chain along local Z, 6 m pitch."""
    reset(); mb = TMB()
    sw = mat_pbr("sidewalk_concrete", **ttex("sidewalk_concrete"), color=(1, 1, 1), roughness=0.85)
    cb = mat_pbr("curb_concrete_worn", color=lin("#8C8A84"), roughness=0.8)
    box(mb, (0, 0, -0.1), (2.0, 6.0, 0.5), sw, uv_scale=1.5, skip_bottom=True)
    box(mb, (-0.925, 0, 0.152), (0.15, 6.0, 0.006), cb)
    mb.done(pid); collider_box(pid + "_col", (0, 0, -0.1), (2.0, 6.0, 0.5))
    export(pid, {"size_m": [2.0, 6.0], "top_m": 0.15, "road_side": "-X", "chain": "along local Z, 6 m pitch"})

def sidewalk_end_ramp(pid="sidewalk_end_ramp"):
    """Where the sidewalk just stops: 2.5 m more slab, a 1:12 curb ramp down to grade, a yellow truncated-dome warning pad,
    then 4 m of loose gravel shoulder. Starts at local z=+3 (abuts a sidewalk_segment), ends at z=-8.9 (Godot)."""
    reset(); mb = TMB()
    sw = mat_pbr("sidewalk_concrete", **ttex("sidewalk_concrete"), color=(1, 1, 1), roughness=0.85)
    cb = mat_pbr("curb_concrete_worn", color=lin("#8C8A84"), roughness=0.8)
    sig = mat_pbr("road_signs", **ttex("road_signs", False), color=(1, 1, 1), roughness=0.45)
    grav = mat_pbr("gravel_shoulder", **ttex("gravel_shoulder"), color=(1, 1, 1), roughness=0.95)
    box(mb, (0, -1.75, -0.1), (2.0, 2.5, 0.5), sw, uv_scale=1.5, skip_bottom=True)
    box(mb, (-0.925, -1.75, 0.152), (0.15, 2.5, 0.006), cb)
    y0, y1, zb = -0.5, 1.3, -0.35                                               # ramp: top 0.15 -> 0.0 over 1.8 m
    P = lambda x, y, z: mb.vert((x, y, z), (0, 0, 1))
    for (a, b2) in (((-1, y0, 0.15), (1, y1, 0.0)),):
        v = [P(-1, y0, 0.15), P(1, y0, 0.15), P(1, y1, 0.0), P(-1, y1, 0.0)]
        mb.face(v, [(0, 0), (2 / 1.5, 0), (2 / 1.5, 1.8 / 1.5), (0, 1.8 / 1.5)], sw)
    for x, nx in ((-1, -1), (1, 1)):
        v = [mb.vert((x, y0, 0.15), (nx, 0, 0)), mb.vert((x, y1, 0.0), (nx, 0, 0)), mb.vert((x, y1, zb), (nx, 0, 0)), mb.vert((x, y0, zb), (nx, 0, 0))]
        if nx < 0: v.reverse()
        mb.face(v, [(0, 0), (1, 0), (1, 0.3), (0, 0.3)], sw)
    box(mb, (0, 1.6, -0.09), (2.0, 0.6, 0.2), sig)                              # warning pad body
    q = [mb.vert(v, (0, 0, 1)) for v in ((-1, 1.3, 0.012), (1, 1.3, 0.012), (1, 1.9, 0.012), (-1, 1.9, 0.012))]
    mb.face(q, [(0.5, 0.02), (1.0, 0.02), (1.0, 0.17), (0.5, 0.17)], sig)
    box(mb, (0.1, 3.9 + 1.0, -0.04), (2.4, 6.0, 0.1), grav, uv_scale=1.5, skip_bottom=True)    # gravel shoulder
    mb.done(pid)
    collider_box(pid + "_col", (0, -1.75, -0.1), (2.0, 2.5, 0.5))
    hull_collider(pid + "_ramp_col", [(x, y, z) for x in (-1, 1) for (y, z) in ((y0, 0.15), (y1, 0.0), (y1, -0.3), (y0, -0.3))])
    export(pid, {"length_m": 10.9, "top_m": 0.15, "road_side": "-X", "joins": "abut a sidewalk_segment's local -Z end with this prop's local +Z end (origin 3 m in)"})

# ------------------------------------------------------------------ academy / backroom / origin props (Dec 10; textures ours: textures/academy)
AT = os.path.join(KIT, "textures", "academy")
def atex(name, nor=True):
    d = dict(diff=os.path.join(AT, name + ".png"))
    if nor and os.path.exists(os.path.join(AT, name + "_nrm.png")): d["nor"] = os.path.join(AT, name + "_nrm.png")
    return d
def mat_emit_tex(name, path, strength=2.0, roughness=0.3):
    """emissive texture material (base colour + emission from the same image) -> glTF emissiveTexture"""
    m = mat_pbr(name, diff=path, color=(1, 1, 1), roughness=roughness); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    return m
def poly(mb, pts, n, mat, uvs):
    """planar polygon with outward normal n; winding fixed to CCW seen from outside"""
    P = [Vector(p) for p in pts]; N = Vector(n)
    acc = Vector((0, 0, 0))
    for i in range(len(P)): acc += P[i].cross(P[(i + 1) % len(P)])
    if acc.dot(N) < 0: P = P[::-1]; uvs = uvs[::-1]
    ids = [mb.vert(p, N) for p in P]; mb.face(ids, uvs, mat)
def quad_n(mb, a, b, c, d, mat, uv=((0, 0), (1, 0), (1, 1), (0, 1)), n=None):
    a, b, c, d = Vector(a), Vector(b), Vector(c), Vector(d)
    nn = Vector(n) if n is not None else (b - a).cross(d - a).normalized()
    poly(mb, [a, b, c, d], nn, mat, list(uv))
def cyl(mb, c, r, h, seg, mat, top=True, bottom=False, top_mat=None):
    c = Vector(c); tube(mb, [c, c + Vector((0, 0, h))], [r, r], seg, mat, u_rep=1, v_len=max(h, 0.05))
    if top: disc(mb, (c.x, c.y, c.z + h), r, seg, top_mat if top_mat is not None else mat, True)
    if bottom: disc(mb, (c.x, c.y, c.z), r, seg, mat, False)

def tv_news_monitor(pid="tv_news_monitor"):
    """55-inch-class flat news TV (1.25 x 0.72 m panel) on a slim counter foot, with a VESA wall bracket on the back
    (wall-mount: hang so the back plate touches the wall; counter-mount: stand on the foot). Screen material
    'screen_news' (UV 0..1) is replaced in Godot by shaders/news_screen.gdshader (scrolling HARBOR NEWS ticker, LIVE blink).
    Origin bottom-centre of the foot, screen faces +Z."""
    reset(); mb = TMB()
    bez = mat_pbr("tv_bezel_black", color=lin("#121315"), roughness=0.35, metallic=0.2)
    back = mat_pbr("tv_back_plastic", color=lin("#26282B"), roughness=0.6)
    scr = mat_emit_tex("screen_news", os.path.join(AT, "news_panel.png"), strength=1.6, roughness=0.12)
    alu = mat_pbr("tv_foot_alu", color=(0.55, 0.56, 0.58), roughness=0.3, metallic=0.9)
    led = mat_pbr("emit_tv_led_red", color=lin("#FF2A2A"), roughness=0.4, emission=lin("#FF2A2A"), emission_strength=3.0)
    zc = 0.14 + 0.37
    box(mb, (0, 0, zc), (1.27, 0.045, 0.74), bez)                                   # panel + bezel
    box(mb, (0, 0.045, zc - 0.03), (1.0, 0.05, 0.5), back)                           # electronics hump
    box(mb, (0, 0.085, zc - 0.03), (0.32, 0.03, 0.32), alu)                          # VESA wall plate
    quad_n(mb, (-0.615, -0.0232, zc - 0.345), (0.615, -0.0232, zc - 0.345), (0.615, -0.0232, zc + 0.345), (-0.615, -0.0232, zc + 0.345), scr, n=(0, -1, 0))
    box(mb, (0.55, -0.024, zc - 0.36), (0.012, 0.004, 0.006), led)                  # standby LED
    box(mb, (0, 0.02, 0.075), (0.07, 0.035, 0.15), alu)                              # neck
    box(mb, (0, 0.0, 0.006), (0.42, 0.24, 0.012), alu)                               # foot plate
    mb.done(pid)
    collider_box(pid + "_col", (0, 0.02, zc), (1.27, 0.12, 0.74)); collider_box(pid + "_foot_col", (0, 0, 0.07), (0.42, 0.24, 0.14))
    export(pid, {"size_m": [1.27, 0.24, 0.88], "screen_material": "screen_news", "screen_size_m": [1.23, 0.69],
                 "screen_centre_godot": [0, round(zc, 3), 0.023], "wall_plate_back_godot_z": -0.1,
                 "front": "+Z"})

def arcade_cabinet_spy(pid="arcade_cabinet_spy"):
    """Upright retro-modern arcade cabinet for our original spy game 'Dead Drop: Daybreak': lofted body along a side
    profile, side panels with coral T-moulding and agent side art, 1-player joystick + 3 buttons, CRT 'screen_arcade'
    (UV 0..1; Godot swaps in news_screen.gdshader mode 1 = attract sweep), emissive marquee, coin door.
    Origin bottom-centre, player side (screen) faces +Z."""
    reset(); mb = TMB()
    body = mat_pbr("cab_body_black", color=lin("#16171B"), roughness=0.45)
    side = mat_pbr("cab_side_art", **atex("arcade_side", False), color=(1, 1, 1), roughness=0.4)
    tm = mat_pbr("cab_tmould_coral", color=lin("#FF3D6B"), roughness=0.35)
    panel = mat_pbr("cab_control_panel", color=lin("#22252C"), roughness=0.5, metallic=0.3)
    crt = mat_emit_tex("screen_arcade", os.path.join(AT, "arcade_screen.png"), strength=1.8, roughness=0.08)
    marq = mat_emit_tex("emit_arcade_marquee", os.path.join(AT, "arcade_marquee.png"), strength=2.2, roughness=0.2)
    btn = [mat_pbr("cab_button_" + c, color=lin(h), roughness=0.25, emission=lin(h), emission_strength=0.6) for c, h in (("gold", "#FFCC40"), ("coral", "#FF3D6B"), ("teal", "#40E6C8"))]
    coin = mat_pbr("emit_coin_slot", color=lin("#FF3030"), roughness=0.3, emission=lin("#FF3030"), emission_strength=2.5)
    stl = mat_pbr("town_steel_black", color=lin("#1E2022"), roughness=0.45, metallic=0.8)
    # side profile (y, z): front = -y. Closed loop, CCW not required (poly() fixes winding)
    P = [(-0.36, 0.0), (-0.36, 0.84), (-0.52, 0.93), (-0.50, 0.99), (-0.30, 1.02), (-0.20, 1.58), (-0.36, 1.64), (-0.36, 1.88), (0.42, 1.88), (0.42, 0.0)]
    seg_mat = [body, panel, panel, panel, body, body, marq, body, body, None]   # material per segment P[i] -> P[i+1]
    hw = 0.33
    for i in range(len(P)):
        (y0, z0), (y1, z1) = P[i], P[(i + 1) % len(P)]
        m = seg_mat[i]
        if m is None: continue
        L = math.hypot(y1 - y0, z1 - z0)
        nrm = Vector((0, z1 - z0, -(y1 - y0))).normalized()
        if nrm.dot(Vector((0, (y0 + y1) / 2 - 0.0, (z0 + z1) / 2 - 0.95))) < 0: nrm = -nrm
        uv = ((0, 0), (1, 0), (1, 1), (0, 1)) if m is marq else ((0, 0), (2 * hw, 0), (2 * hw, L), (0, L))
        if m is marq:   # marquee: u across x, v up
            quad_n(mb, (-hw, y0, z0), (hw, y0, z0), (hw, y1, z1), (-hw, y1, z1), m, uv=((1, 1), (0, 1), (0, 0), (1, 0)) if z1 < z0 else ((0, 0), (1, 0), (1, 1), (0, 1)), n=nrm)
        else:
            quad_n(mb, (-hw, y0, z0), (hw, y0, z0), (hw, y1, z1), (-hw, y1, z1), m, uv=uv, n=nrm)
    # side panels (outer at +-0.36, thickness 0.03) + coral T-moulding strip around the edge
    ys = [p[0] for p in P]; zs = [p[1] for p in P]; ymin, ymax = min(ys), max(ys)
    for sx in (-1, 1):
        x_out = sx * 0.36; x_in = sx * hw
        uvs = [((y - ymin) / (ymax - ymin) if sx > 0 else 1 - (y - ymin) / (ymax - ymin), z / 1.88) for (y, z) in P]
        poly(mb, [(x_out, y, z) for (y, z) in P], (sx, 0, 0), side, uvs)
        for i in range(len(P) - 1):   # last segment = floor, no moulding
            (y0, z0), (y1, z1) = P[i], P[(i + 1) % len(P)]
            nrm = Vector((0, z1 - z0, -(y1 - y0))).normalized()
            if nrm.dot(Vector((0, (y0 + y1) / 2, (z0 + z1) / 2 - 0.95))) < 0: nrm = -nrm
            off = nrm * 0.004
            quad_n(mb, (x_in, y0 + off.y, z0 + off.z), (x_out, y0 + off.y, z0 + off.z), (x_out, y1 + off.y, z1 + off.z), (x_in, y1 + off.y, z1 + off.z), tm, n=nrm)
    # CRT: recessed card on the screen slope (P[4] -> P[5]) with a black bezel frame around it
    (ya, za), (yb, zb) = P[4], P[5]; t0, t1 = 0.08, 0.92
    ny = Vector((0, -(zb - za), (yb - ya))).normalized()   # outward (towards -y / up)
    if ny.y > 0: ny = -ny
    pa = Vector((0, ya + (yb - ya) * t0, za + (zb - za) * t0)) + ny * 0.003; pb = Vector((0, ya + (yb - ya) * t1, za + (zb - za) * t1)) + ny * 0.003
    quad_n(mb, (-0.27, pa.y, pa.z), (0.27, pa.y, pa.z), (0.27, pb.y, pb.z), (-0.27, pb.y, pb.z), crt, n=ny)
    # glass sheen card would cost a transparent pass; skipped (screen is glossy already)
    # controls on the panel top (P[2]->P[3]->P[4] region ~ z 0.99)
    pz = 0.995
    cyl(mb, (-0.15, -0.44, pz - 0.01), 0.012, 0.09, 8, stl, top=False)
    tube(mb, [Vector((-0.15, -0.44, pz + 0.08)), Vector((-0.15, -0.44, pz + 0.115))], [0.02, 0.022], 10, btn[1], u_rep=1, v_len=0.1)
    disc(mb, (-0.15, -0.44, pz + 0.115), 0.022, 10, btn[1])
    for k, bx in enumerate((0.04, 0.12, 0.20)):
        cyl(mb, (bx, -0.42 - 0.015 * k, pz - 0.005), 0.022, 0.018, 10, btn[k])
    # coin door on the kick panel
    box(mb, (0, -0.365, 0.52), (0.26, 0.012, 0.3), stl)
    for cx in (-0.06, 0.06): box(mb, (cx, -0.373, 0.58), (0.03, 0.006, 0.06), coin)
    box(mb, (0, 0.0, 0.02), (0.7, 0.76, 0.04), stl, skip_bottom=True)                 # plinth shadow gap
    mb.done(pid)
    hull_collider(pid + "_col", [(x, y, z) for x in (-0.36, 0.36) for (y, z) in P])
    export(pid, {"size_m": [0.72, 0.94, 1.88], "screen_material": "screen_arcade", "marquee_material": "emit_arcade_marquee",
                 "game_title": "Dead Drop: Daybreak (original)", "front": "+Z", "player_stand_godot": [0, 0, 0.95]})

def backroom_booth_lamp(pid="backroom_booth_lamp"):
    """Backroom nook: 1.1 m round walnut table on a cast pedestal, two curved oxblood tufted-leather booth seats facing
    each other across it (-X and +X, 115-degree arcs), and a low banker's-green glass pendant on a brass rod from a
    2.7 m ceiling canopy. The bulb (emit_booth_bulb) sits at light_anchor; Godot adds the warm amber key there.
    Front (+Z) is the open side the camera frames (two-shot). Origin bottom-centre (table centre on the floor)."""
    reset(); mb = TMB()
    wal = mat_pbr("booth_walnut", **atex("walnut_wood"), color=(1, 1, 1), roughness=0.42)
    lea = mat_pbr("booth_leather_oxblood", **atex("booth_leather"), color=(1, 1, 1), roughness=0.5)
    iron = mat_pbr("booth_cast_iron", color=lin("#1A1A1C"), roughness=0.5, metallic=0.8)
    brass = mat_pbr("booth_brass", color=lin("#B08A3E"), roughness=0.28, metallic=1.0)
    glass = mat_pbr("bankers_green_glass", color=lin("#1E5A3C"), roughness=0.12, emission=lin("#1E5A3C"), emission_strength=0.5)
    inner = mat_pbr("booth_shade_inner", color=lin("#F2E7CF"), roughness=0.6, emission=lin("#FFC27A"), emission_strength=1.2)
    bulb = mat_pbr("emit_booth_bulb", color=lin("#FFC27A"), roughness=0.2, emission=lin("#FFB25E"), emission_strength=8.0)
    # table
    cyl(mb, (0, 0, 0.72), 0.55, 0.04, 32, wal, top=True, bottom=True)
    tube(mb, [Vector((0, 0, 0.0)), Vector((0, 0, 0.06)), Vector((0, 0, 0.12)), Vector((0, 0, 0.66)), Vector((0, 0, 0.72))], [0.32, 0.3, 0.07, 0.06, 0.12], 16, iron, u_rep=1, v_len=0.7)
    disc(mb, (0, 0, 0.0), 0.32, 16, iron, False)
    # booth seats: arcs centred on -X and +X
    def arc_seat(cdeg, span=115.0, r0=0.82, r1=1.36, rb=1.20, seg=14):
        a0 = math.radians(cdeg - span / 2); a1 = math.radians(cdeg + span / 2)
        A = [a0 + (a1 - a0) * k / seg for k in range(seg + 1)]
        def P(r, a, z): return Vector((r * math.cos(a), r * math.sin(a), z))
        for k in range(seg):
            a, b = A[k], A[k + 1]; ua, ub = k / seg * 2.4, (k + 1) / seg * 2.4
            quad_n(mb, P(r0, a, 0.46), P(r0, b, 0.46), P(rb, b, 0.46), P(rb, a, 0.46), lea, uv=((ua, 0), (ub, 0), (ub, 0.6), (ua, 0.6)), n=(0, 0, 1))  # cushion top
            quad_n(mb, P(r0, a, 0.0), P(r0, b, 0.0), P(r0, b, 0.46), P(r0, a, 0.46), wal, uv=((ua, 0), (ub, 0), (ub, 0.46), (ua, 0.46)), n=-P(1, (a + b) / 2, 0))  # seat front
            m = (a + b) / 2
            quad_n(mb, P(rb, a, 0.46), P(rb, b, 0.46), P(rb + 0.06, b, 1.12), P(rb + 0.06, a, 1.12), lea, uv=((ua, 0.6), (ub, 0.6), (ub, 1.5), (ua, 1.5)), n=-P(1, m, -0.1))  # back cushion
            quad_n(mb, P(rb + 0.06, a, 1.12), P(rb + 0.06, b, 1.12), P(r1, b, 1.16), P(r1, a, 1.16), wal, n=(0, 0, 1))   # cap
            quad_n(mb, P(r1, a, 0.0), P(r1, b, 0.0), P(r1, b, 1.16), P(r1, a, 1.16), wal, uv=((ua, 0), (ub, 0), (ub, 1.16), (ua, 1.16)), n=P(1, m, 0))  # shell
        for a, sgn in ((A[0], -1), (A[-1], 1)):   # end panels
            t = Vector((-math.sin(a), math.cos(a), 0)) * sgn
            poly(mb, [P(r0, a, 0.0), P(r1, a, 0.0), P(r1, a, 1.16), P(rb + 0.06, a, 1.12), P(rb, a, 0.46), P(r0, a, 0.46)], t, wal,
                 [(0, 0), (0.54, 0), (0.54, 1.16), (0.44, 1.12), (0.38, 0.46), (0, 0.46)])
        # colliders: 3 boxes along the arc
        for j in range(3):
            am = a0 + (a1 - a0) * (j + 0.5) / 3; rm = (r0 + r1) / 2
            cb = collider_box(pid + "_seat%d_%d_col" % (int(cdeg) % 360, j), (0, 0, 0.58), ((r1 - r0), 2 * rm * math.sin((a1 - a0) / 6) + 0.1, 1.16))
            cb.rotation_euler.z = am; cb.location = (rm * math.cos(am), rm * math.sin(am), 0.0)
    arc_seat(180.0); arc_seat(0.0)
    # pendant: canopy at 2.7 m, brass rod, green glass dome shade, bulb
    disc(mb, (0, 0, 2.69), 0.09, 12, brass, False); cyl(mb, (0, 0, 2.66), 0.09, 0.03, 12, brass, top=False)
    cyl(mb, (0, 0, 1.52), 0.008, 1.14, 6, brass, top=False)
    prof = [(0.03, 1.53), (0.08, 1.51), (0.17, 1.46), (0.24, 1.38), (0.27, 1.33)]
    tube(mb, [Vector((0, 0, z)) for (_, z) in prof], [r for (r, _) in prof], 20, glass, u_rep=1, v_len=0.3)
    tube(mb, [Vector((0, 0, z - 0.004)) for (_, z) in prof[::-1]], [r - 0.006 for (r, _) in prof[::-1]], 20, inner, u_rep=1, v_len=0.3)
    tube(mb, [Vector((0, 0, 1.33)), Vector((0, 0, 1.335))], [0.27, 0.272], 20, brass, u_rep=1, v_len=0.1)
    tube(mb, [Vector((0, 0, 1.36)), Vector((0, 0, 1.40)), Vector((0, 0, 1.44))], [0.03, 0.045, 0.02], 10, bulb, u_rep=1, v_len=0.1)
    mb.done(pid)
    collider_cyl(pid + "_table_col", 0.76, 0.55)
    b = (0, 0, 1.38); anchor(pid + "_light_anchor", b)
    export(pid, {"size_m": [2.72, 2.0, 2.7], "seat_height_m": 0.46, "table_height_m": 0.76, "ceiling_m": 2.7,
                 "light_anchor_blender": list(b), "light_anchor_godot": g_anchor(b), "lamp_colour": "#FFB25E",
                 "sit_points_godot": [[-1.0, 0.46, 0.0], [1.0, 0.46, 0.0]], "front": "+Z (open side, camera)"})

def origin_locker_trunk(pid="origin_locker_trunk"):
    """Seeded-origin footlocker: 0.9 x 0.5 x 0.46 m painted plywood trunk with brass corners, two side handles, a hasp,
    a wrap-around trim band and an emblem plate (front + lid). Trim/emblem use material 'trim_origin' on
    textures/academy/origin_trims.png row 0 (Flats Local). Godot: set uv1_offset.y = row/3 on a duplicate of that
    material for row 1 (Campus Scholar) or row 2 (Arcade Runner) - see AcademySetpiece.set_origin_variant().
    Origin bottom-centre, hasp/front faces +Z."""
    reset(); mb = TMB()
    paint = mat_pbr("trunk_paint_olive", color=lin("#3F4636"), roughness=0.7)
    brass = mat_pbr("booth_brass", color=lin("#B08A3E"), roughness=0.28, metallic=1.0)
    trim = mat_pbr("trim_origin", diff=os.path.join(AT, "origin_trims.png"), color=(1, 1, 1), roughness=0.55)
    stl = mat_pbr("town_steel_black", color=lin("#1E2022"), roughness=0.45, metallic=0.8)
    W, D, H, HL = 0.9, 0.5, 0.46, 0.12
    box(mb, (0, 0, (H - HL) / 2), (W, D, H - HL), paint, uv_scale=0.5)
    box(mb, (0, 0, H - HL / 2 + 0.003), (W + 0.012, D + 0.012, HL), paint, uv_scale=0.5)
    # trim band (right half of the atlas row, v 2/3..1 in Blender UV = row 0 at the top of the image)
    v0, v1 = 2 / 3 + 0.02, 1 - 0.02
    z0, z1 = 0.17, 0.25
    for (a, b, n) in (((-W / 2, -D / 2), (W / 2, -D / 2), (0, -1, 0)), ((W / 2, -D / 2), (W / 2, D / 2), (1, 0, 0)), ((W / 2, D / 2), (-W / 2, D / 2), (0, 1, 0)), ((-W / 2, D / 2), (-W / 2, -D / 2), (-1, 0, 0))):
        o = Vector(n) * 0.004
        quad_n(mb, (a[0] + o.x, a[1] + o.y, z0), (b[0] + o.x, b[1] + o.y, z0), (b[0] + o.x, b[1] + o.y, z1), (a[0] + o.x, a[1] + o.y, z1), trim, uv=((0.5, v0), (1.0, v0), (1.0, v1), (0.5, v1)), n=n)
    # emblem plates (left half of the row): front centre and lid top
    e = 0.16
    quad_n(mb, (-e / 2 + 0.25, -D / 2 - 0.006, 0.12), (e / 2 + 0.25, -D / 2 - 0.006, 0.12), (e / 2 + 0.25, -D / 2 - 0.006, 0.12 + e), (-e / 2 + 0.25, -D / 2 - 0.006, 0.12 + e), trim, uv=((0, 2 / 3), (0.5, 2 / 3), (0.5, 1), (0, 1)), n=(0, -1, 0))
    quad_n(mb, (-0.13, -0.13, H + 0.0045), (0.13, -0.13, H + 0.0045), (0.13, 0.13, H + 0.0045), (-0.13, 0.13, H + 0.0045), trim, uv=((0, 2 / 3), (0.5, 2 / 3), (0.5, 1), (0, 1)), n=(0, 0, 1))
    # brass corners, hasp, handles
    for sx in (-1, 1):
        for sy in (-1, 1):
            for z in (0.0375, H - 0.035):
                box(mb, (sx * (W / 2 - 0.03), sy * (D / 2 - 0.03), z), (0.075, 0.075, 0.075), brass)
        box(mb, (sx * (W / 2 + 0.012), 0, 0.3), (0.02, 0.05, 0.05), stl)
        tube(mb, [Vector((sx * (W / 2 + 0.03), -0.07, 0.28)), Vector((sx * (W / 2 + 0.05), 0, 0.26)), Vector((sx * (W / 2 + 0.03), 0.07, 0.28))], [0.009] * 3, 6, stl, u_rep=1, v_len=0.2)
    box(mb, (0, -D / 2 - 0.012, H - HL + 0.01), (0.07, 0.02, 0.12), brass)
    box(mb, (0, -D / 2 - 0.02, H - HL - 0.02), (0.035, 0.02, 0.045), stl)
    mb.done(pid)
    collider_box(pid + "_col", (0, 0, H / 2), (W + 0.02, D + 0.02, H))
    export(pid, {"size_m": [0.92, 0.52, 0.47], "trim_material": "trim_origin", "variants": {"0": "harbor_flats_local", "1": "campus_hill_scholar", "2": "arcade_backroom_runner"},
                 "variant_rule": "duplicate trim_origin, set uv1_offset.y = row / 3.0", "front": "+Z"})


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
    "town_storefront_brick": lambda: town_storefront_brick(),
    "town_corner_shop_clapboard": lambda: town_corner_shop_clapboard(),
    "town_walkup_apartments": lambda: town_walkup_apartments(),
    "town_utility_shopfront": lambda: town_utility_shopfront(),
    "hillside_stair_flight": lambda: hillside_stair_flight(),
    "timber_path_steps": lambda: timber_path_steps(),
    "alley_lane_segment": lambda: alley_lane_segment(),
    "alley_dumpster": lambda: alley_dumpster(),
    "utility_box_pair": lambda: utility_box_pair(),
    "alley_lamp": lambda: alley_lamp(),
    "dead_end_barrier": lambda: dead_end_barrier(),
    "sidewalk_segment": lambda: sidewalk_segment(),
    "sidewalk_end_ramp": lambda: sidewalk_end_ramp(),
    "tv_news_monitor": lambda: tv_news_monitor(),
    "arcade_cabinet_spy": lambda: arcade_cabinet_spy(),
    "backroom_booth_lamp": lambda: backroom_booth_lamp(),
    "origin_locker_trunk": lambda: origin_locker_trunk(),
}
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
for pid in (argv or list(BUILD)):
    BUILD[pid]()
