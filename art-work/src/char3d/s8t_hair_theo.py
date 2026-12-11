"""LONG-HAIR CARD GENERATOR (Theo*, shoulder-length loose hair, middle parting, tucked behind the ears).
Re-usable for any character on this pipeline: change the PARAMS block.
Method: every strand is a path simulated with a tiny "drape" model. Roots are spread over the scalp shell. A strand moves a
fixed step in a direction (gravity + a sideways/back bias that depends on where it starts + waypoints that carry it over the top
of the ear and behind it) and is then pushed out of the body, the tee and the scalp shell to a clearance that grows along its length
(volume). Sliding along the surface falls out of that for free: no hand-placed curves. Each path is resampled to a connected card
(strip) and skinned with a head -> neck -> upper-back weight ramp, so the ends do not tilt with the head. A few face-framing
pieces fall in front of the ears, plus hairline wisps. Brow strands as for Jules and Mara.
Cards follow the face shape keys (nearest body vertex, faded out away from the face).
Run: blender -b theo_build.blend --python s8t_hair_theo.py"""
import bpy, bmesh, numpy as np, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
PRE = "Theo"
TEX = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), "textures"))
rig = bpy.data.objects[PRE + "_Rig"]; body = bpy.data.objects[PRE + "_Body"]
rnd = np.random.default_rng(23)
_rm = rig.matrix_world
HEAD_Z0 = (_rm @ rig.data.bones["eye.L"].head_local).z; NECK_Z = (_rm @ rig.data.bones["neck_01"].head_local).z
for _n in (PRE + "_HairCards", PRE + "_BrowStrands_L", PRE + "_BrowStrands_R"):
    if bpy.data.objects.get(_n): bpy.data.objects.remove(bpy.data.objects[_n])
for _m in (PRE + "_HairCards", PRE + "_BrowStrands"):
    if bpy.data.materials.get(_m): bpy.data.materials.remove(bpy.data.materials[_m])
def world_tris(o):
    me = o.data; mw = o.matrix_world; V = np.array([mw @ v.co for v in me.vertices]); tris = []
    for p in me.polygons:
        vs = list(p.vertices)
        for i in range(1, len(vs) - 1): tris.append((vs[0], vs[i], vs[i + 1]))
    return V, np.array(tris)
def bvh_of(o):
    V, T = world_tris(o); return BVHTree.FromPolygons([Vector(x) for x in V], [tuple(x) for x in T]), V, T
def sample(V, T, count):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    cr = np.cross(b - a, c - a); area = np.linalg.norm(cr, axis=1); nrm = cr / (area[:, None] + 1e-12)
    idx = rnd.choice(len(T), count, p=area / area.sum())
    u, v = rnd.random(count), rnd.random(count); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    return a[idx] + (b[idx] - a[idx]) * u[:, None] + (c[idx] - a[idx]) * v[:, None], nrm[idx]
bme = body.data; nb = len(bme.vertices); bmw = np.array(body.matrix_world); bR = bmw[:3, :3]
keys = bme.shape_keys.key_blocks
def kco(k):
    a = np.empty(nb * 3, np.float32); k.data.foreach_get("co", a); return a.reshape(nb, 3) @ bR.T + bmw[:3, 3]
BW = kco(keys[0]); KD = {k.name: kco(k) - BW for k in keys[1:]}
kd = KDTree(nb)
for i, p in enumerate(BW): kd.insert(Vector(p), i)
kd.balance()
def body_normal_at(p):
    j = kd.find(Vector(p))[1]; return np.array(body.matrix_world.to_3x3() @ bme.vertices[j].normal).astype(float)
def finish(o, verts, mat, ramp=True):
    o.data.materials.append(mat)
    o.shape_key_add(name="Basis")
    near = np.array([kd.find(Vector(p))[1] for p in verts])
    dist = np.array([kd.find(Vector(p))[2] for p in verts])
    # face shape keys only move hair that is close to the face and above the jaw
    fall = np.clip(1.0 - (dist - 0.018) / 0.030, 0, 1) * np.clip((verts[:, 2] - (HEAD_Z0 - 0.04)) / 0.04, 0, 1)
    for k in keys[1:]:
        sk = o.shape_key_add(name=k.name); sk.data.foreach_set("co", (verts + KD[k.name][near] * fall[:, None] + 5e-5).astype(np.float32).ravel())   # +0.05 mm on every vertex: a key with no change at all exports as an empty sparse accessor, which Godot reads as garbage (black patches)
    if ramp:
        z = verts[:, 2]
        wh = np.clip((z - (NECK_Z + 0.01)) / 0.07, 0, 1); rest = 1 - wh
        wn = rest * np.clip((z - (NECK_Z - 0.05)) / 0.05, 0, 1); ws = rest - wn
        for nm_, w_ in (("head", wh), ("neck_01", wn), ("spine_03", ws)):
            vg = o.vertex_groups.new(name=nm_)
            for i in np.where(w_ > 0.002)[0]: vg.add([int(i)], float(w_[i]), "REPLACE")
    else:
        vg = o.vertex_groups.new(name="head"); vg.add(list(range(len(verts))), 1.0, "REPLACE")
    am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig; o.parent = rig
def build_strips(name, strips, mat):
    """strips: list of (points (K,3), normals (K,3), widths (K,), u0, u1). v runs 0 (root) .. 1 (tip)."""
    verts, faces, uv = [], [], []
    for P, N, Wd, u0, u1 in strips:
        K = len(P); base = len(verts)
        for k in range(K):
            d = P[min(k + 1, K - 1)] - P[max(k - 1, 0)]; d /= np.linalg.norm(d) + 1e-9
            b = np.cross(N[k], d); b /= np.linalg.norm(b) + 1e-9
            verts += [P[k] - b * Wd[k] / 2, P[k] + b * Wd[k] / 2]
            v = 0.02 + 0.96 * k / (K - 1); uv += [(u0, v), (u1, v)]
        for k in range(K - 1):
            a0 = base + 2 * k; faces.append((a0, a0 + 1, a0 + 3, a0 + 2))
    verts = np.array(verts)
    me = bpy.data.meshes.new(name); me.from_pydata(verts.tolist(), [], faces); me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices: uvl.data[li].uv = uv[me.loops[li].vertex_index]
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    finish(o, verts, mat)
    print("HAIR", name, len(strips), "strips", len(faces) * 2, "tris")
    return o
def card_mat(name, img, rough, spec):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, img)); t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], P.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], P.inputs["Alpha"])
    P.inputs["Roughness"].default_value = rough; P.inputs["Specular IOR Level"].default_value = spec
    try: m.surface_render_method = "DITHERED"
    except Exception: pass
    return m
def col(k):  # one of the 4 texture variants (2048x1024 atlas, 4 columns)
    return k / 4 + 0.006, (k + 1) / 4 - 0.006

# ================= PARAMS =================
PARAMS = dict(
    n_root_spacing=0.0112,      # metres between scalp roots (card count scales with 1/spacing^2)
    n_front_frame=9,            # face-framing pieces per side, in front of the ear
    tip_back=(-0.175, -0.075),   # tip height of back hair relative to the neck base (m): shoulder blades .. collar
    tip_side=(-0.080, 0.000),   # tip height of the hair behind the ears
    volume=(0.003, 0.013),      # clearance range from the body along the length (layering)
    width=(0.0135, 0.0205),     # card width at full
    K=15,                       # points per card
    step=0.0125,
    part_x=0.0,                 # centre parting
)
PM = PARAMS
hair = bpy.data.objects[PRE + "_Hair"]; top = bpy.data.objects.get(PRE + "_Top")
# collision world = body + tee + scalp shell (merged BVH)
def merged_bvh(objs):
    Vs, Ts, off = [], [], 0
    for o in objs:
        V, T = world_tris(o); Vs.append(V); Ts.append(T + off); off += len(V)
    V = np.vstack(Vs); T = np.vstack(Ts)
    return BVHTree.FromPolygons([Vector(x) for x in V], [tuple(x) for x in T])
cbvh = merged_bvh([body, top, hair])
hbvh, HV, HT = bvh_of(hair)
_eg = body.vertex_groups["ears"].index
_ev = np.array([body.matrix_world @ v.co for v in bme.vertices if any(g.group == _eg and g.weight > 0.3 for g in v.groups)])
EAR = {1: _ev[_ev[:, 0] > 0], -1: _ev[_ev[:, 0] < 0]}
EARC = {s: EAR[s].mean(0) for s in (1, -1)}; EARTOP = {s: EAR[s][:, 2].max() for s in (1, -1)}
eL = rig.matrix_world @ rig.data.bones["eye.L"].head_local; Ez = float(eL.z)
hc = HV.mean(0); cy = float(hc[1])
print("EAR", {s: tuple(np.round(EARC[s], 3)) for s in (1, -1)}, "ear top", {s: round(float(EARTOP[s]), 3) for s in (1, -1)}, "Ez", round(Ez, 3), "NECK_Z", round(float(NECK_Z), 3))
def norm(v): return v / (np.linalg.norm(v) + 1e-9)
def push_out(q, clr):
    for _ in range(3):
        loc, n, idx, d = cbvh.find_nearest(Vector(q))
        if loc is None: break
        loc = np.array(loc); n = np.array(n); n = n / (np.linalg.norm(n) + 1e-9)
        if np.dot(q - loc, n) < clr:
            q = loc + n * clr
        else:
            break
    return q
def drape(root, n0, sx, group, tip_z, layer, rnd):
    """Simulated path. group: 'F' front, 'S' side, 'R' rear, 'Fr' face-framing (falls in front of the ear)."""
    A = {"F": 0.95, "S": 0.55, "R": 0.40, "Fr": 0.55}[group]; B = {"F": 0.60, "S": 0.55, "R": 0.0, "Fr": 0.0}[group]
    ear = EARC[sx]; etop = float(EARTOP[sx])
    wps = []
    if group in ("F", "S"):
        wps = [np.array([sx * (abs(ear[0]) + 0.004), ear[1] - 0.004, etop + 0.016]), np.array([sx * (abs(ear[0]) - 0.004), ear[1] + 0.040, ear[2] + 0.012])]
    base_clr = rnd.uniform(0.0014, 0.0075)       # thickness of the hair mass at the scalp: breaks up coplanar cards
    p = np.array(root, float); P = [p.copy()]; N = [np.array(n0, float)]
    w_i = 0
    for i in range(80):
        t_ = min(1.0, i / 60.0)
        clr = base_clr + layer * (t_ ** 0.8)
        if w_i < len(wps):
            tgt = wps[w_i]; d = tgt - p
            if np.linalg.norm(d) < 0.018: w_i += 1
            g = norm(d * 1.0) * 1.0 + np.array([0, 0, -0.25])
        else:
            high = float(np.clip((p[2] - (Ez + 0.02)) / 0.09, 0, 1))            # still on top of the head: slide outward/back
            lat = sx * A * high if group != "Fr" else sx * 0.10 * high
            g = np.array([lat * (1.0 if abs(p[0]) < 0.075 else 0.3), (B * high if group != "R" else 0.20 * high) + 0.12 * (1 - high), -1.0])
            if group == "R":
                rad = np.array([p[0] - hc[0], p[1] - cy, 0.0]); g = g + norm(rad) * 0.55 * high
        q = push_out(p + norm(g) * PM["step"], clr)
        loc, n, _, _ = cbvh.find_nearest(Vector(q)); n = np.array(n); n = n / (np.linalg.norm(n) + 1e-9)
        if np.dot(n, q - np.array(loc)) < 0: n = -n
        P.append(q); N.append(n); p = q
        if p[2] <= tip_z and w_i >= len(wps): break
    return np.array(P), np.array(N)
def resample(P, N, K):
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)]); u = np.linspace(0, s[-1], K)
    Q = np.array([np.interp(u, s, P[:, j]) for j in range(3)]).T; M = np.array([np.interp(u, s, N[:, j]) for j in range(3)]).T
    M /= np.linalg.norm(M, axis=1, keepdims=True) + 1e-9
    return Q, M, s[-1]
strips = []
# ---- roots: poisson-ish over the scalp shell ----
P0, _ = sample(HV, HT, 6000)
sel = []; kd2 = KDTree(len(P0))
for i, p in enumerate(P0): kd2.insert(Vector(p), i)
kd2.balance(); taken = np.zeros(len(P0), bool)
for i in rnd.permutation(len(P0)):
    if taken[i]: continue
    sel.append(i)
    for (_, j, _) in kd2.find_range(Vector(P0[i]), PM["n_root_spacing"]): taken[j] = True
roots = P0[sel]
print("ROOTS", len(roots))
n_drop = 0
for r in roots:
    sx = 1 if (r[0] - PM["part_x"] + rnd.normal(0, 0.0015)) > 0 else -1
    loc, n0, _, _ = hbvh.find_nearest(Vector(r)); n0 = np.array(n0)
    r = np.array(loc) + n0 * 0.002
    front = r[1] < ear_y if (ear_y := EARC[sx][1]) is not None else False
    if r[1] < cy - 0.03 and r[2] > Ez + 0.04: grp = "F"
    elif r[1] < EARC[sx][1] + 0.035: grp = "S"
    else: grp = "R"
    # the very front edge: start 1.2 cm back so the hairline is soft
    if grp == "F" and r[1] < (cy - 0.075) and r[2] < Ez + 0.075:
        pass
    tip = float(NECK_Z) + (rnd.uniform(*PM["tip_back"]) if grp == "R" else rnd.uniform(*PM["tip_side"]))
    layer = rnd.uniform(*PM["volume"])
    Pth, Nth = drape(r, n0, sx, grp, tip, layer, rnd)
    if len(Pth) < 6: n_drop += 1; continue
    Q, M, Ln = resample(Pth, Nth, PM["K"])
    # slight lateral wave so the cards do not look combed
    d_ = np.gradient(Q, axis=0); side_ = np.cross(M, d_); side_ /= np.linalg.norm(side_, axis=1, keepdims=True) + 1e-9
    wv = np.sin(np.linspace(0, math.pi * rnd.uniform(1.0, 2.0), PM["K"]) + rnd.uniform(0, 6)) * rnd.normal(0, 0.0022)
    Q = Q + side_ * wv[:, None] * np.clip(np.linspace(-0.2, 1.2, PM["K"]), 0, 1)[:, None]
    w0 = rnd.uniform(*PM["width"]) * (0.8 if grp == "F" else 1.0)
    Wd = w0 * np.interp(np.linspace(0, 1, PM["K"]), [0, 0.08, 0.7, 1], [0.55, 1.0, 0.95, 0.40])
    strips.append((Q, M, Wd, *col(int(rnd.integers(4)))))
print("STRIPS body", len(strips), "dropped", n_drop)
# ---- face-framing pieces: fall in front of each ear from the temple ----
nfr = 0
for sx in (1, -1):
    for i in range(PM["n_front_frame"]):
        q = np.array([sx * (abs(eL.x) + 0.040 + 0.004 * rnd.random()), eL.y + 0.012 - 0.006 * rnd.random(), Ez + 0.050 + 0.020 * rnd.random()])
        loc, n0, _, _ = hbvh.find_nearest(Vector(q)); n0 = np.array(n0); root = np.array(loc) + n0 * 0.002
        Pth, Nth = drape(root, n0, sx, "Fr", float(NECK_Z) + 0.075 + rnd.uniform(-0.02, 0.04), rnd.uniform(0.004, 0.010), rnd)
        if len(Pth) < 5: continue
        Q, M, Ln = resample(Pth, Nth, 11)
        Wd = rnd.uniform(0.0075, 0.012) * np.interp(np.linspace(0, 1, 11), [0, 0.1, 0.7, 1], [0.6, 1.0, 0.8, 0.3])
        strips.append((Q, M, Wd, *col(int(rnd.integers(4))))); nfr += 1
print("FRAMING", nfr)
# ---- hairline wisps: short soft pieces along the front edge so it is not a hard line ----
bm = bmesh.new(); bm.from_mesh(hair.data)
edge_v = np.array([hair.matrix_world @ v.co for v in bm.verts if v.is_boundary]); bm.free()
front_edge = edge_v[(edge_v[:, 1] < eL.y + 0.060) & (edge_v[:, 2] > Ez + 0.025)]
nw = 0
for p in front_edge[rnd.choice(len(front_edge), min(60, len(front_edge)), replace=False)] if len(front_edge) else []:
    loc, n, _, _ = hbvh.find_nearest(Vector(p)); n = np.array(n); p = np.array(loc) + n * 0.0012
    sx = 1 if p[0] > 0 else -1
    d = norm(np.array([sx * 0.55 + rnd.normal(0, 0.2), 0.8 + rnd.normal(0, 0.15), -0.25])); d = norm(d - n * np.dot(d, n))
    Lw = float(rnd.choice((0.010, 0.014, 0.018, 0.024)))
    Pw = np.array([p + d * Lw * t + n * (0.0035 * t * (1 - t) * 4) for t in np.linspace(0, 1, 5)])
    strips.append((Pw, np.repeat(n[None], 5, 0), np.linspace(rnd.uniform(0.0030, 0.0045), 0.0012, 5), *col(int(rnd.integers(4))))); nw += 1
print("WISPS", nw)
# ---- nape / ends: a few loose ends sticking out of the lower layer ----
hm = card_mat(PRE + "_HairCards", PRE.lower() + "_hair_cards_rgba.png", 0.6, 0.1)
build_strips(PRE + "_HairCards", strips, hm)
for nd in bpy.data.materials[PRE + "_Hair"].node_tree.nodes:
    if nd.type == "BSDF_PRINCIPLED": nd.inputs["Roughness"].default_value = 0.85
    if nd.type == "MIX" and nd.data_type == "RGBA":      # the shell is only the base under the cards: one flat near-black tone
        nd.inputs[6].default_value = (0.013, 0.010, 0.009, 1); nd.inputs[7].default_value = (0.013, 0.010, 0.009, 1)

# ---------- brow strands (same method as Jules and Mara, his colour, fuller) ----------
bm_ = card_mat(PRE + "_BrowStrands", PRE.lower() + "_brow_strand_rgba.png", 0.7, 0.12)
def build_quads(name, quads, uvs, mat):
    me = bpy.data.meshes.new(name); N = len(quads); verts = quads.reshape(-1, 3)
    me.from_pydata(verts.tolist(), [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(N)]); me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for i, poly in enumerate(me.polygons):
        for j, li in enumerate(poly.loop_indices): uvl.data[li].uv = uvs[i, j]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); finish(o, verts, mat)
    print("HAIR", name, N, "cards")
for side, nm in ((1, PRE + "_Brow_L"), (-1, PRE + "_Brow_R")):
    bo = bpy.data.objects[nm]; V, T = world_tris(bo)
    xs = np.abs(V[:, 0]); xin, xout = xs.min(), xs.max()
    P, _ = sample(V, T, 175)
    quads = []; uvs = []
    for p in P:
        n = body_normal_at(p); n /= np.linalg.norm(n)
        f = (abs(p[0]) - xin) / (xout - xin + 1e-6)
        ang = math.radians(70 - 95 * f + rnd.normal(0, 8))
        d = np.array([side * math.cos(ang), 0.0, math.sin(ang)]); d = d - n * np.dot(d, n); d /= np.linalg.norm(d)
        bb = np.cross(n, d); L = rnd.uniform(0.0055, 0.0085) * (1.0 - 0.3 * f); w = 0.0012
        base = p + n * 0.0006; tip = base + d * L + n * 0.0007
        quads.append([base - bb * w / 2, base + bb * w / 2, tip + bb * w / 2, tip - bb * w / 2]); uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    build_quads(nm.replace("Brow", "BrowStrands"), np.array(quads), np.array(uvs), bm_)
nt = bpy.data.materials[PRE + "_Brows"].node_tree
for nd in nt.nodes:
    if nd.type == "BSDF_PRINCIPLED" and nd.inputs["Alpha"].is_linked and nd.inputs["Alpha"].links[0].from_node.type != "MATH":
        src = nd.inputs["Alpha"].links[0].from_socket
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.55
        nt.links.new(src, mm.inputs[0]); nt.links.new(mm.outputs[0], nd.inputs["Alpha"])
bpy.ops.wm.save_mainfile()
