"""Mara hair: long hair pulled back into a messy bun. Connected strip cards flow over the scalp from the hairline to
the hair tie, wrapped strips cover the bun, a few loose wisps at the temples and nape. Brow strands as for Jules.
Cards follow the face shape keys (nearest body vertex offsets) and are skinned to the head bone.
Run: blender -b mara_build.blend --python s8m_hair_mara.py"""
import bpy, bmesh, numpy as np, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
PRE = "Mara"
TEX = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), "textures"))
rig = bpy.data.objects[PRE + "_Rig"]; body = bpy.data.objects[PRE + "_Body"]
rnd = np.random.default_rng(11)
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
def finish(o, verts, mat):
    o.data.materials.append(mat)
    o.shape_key_add(name="Basis")
    near = np.array([kd.find(Vector(p))[1] for p in verts])
    for k in keys[1:]:
        sk = o.shape_key_add(name=k.name); sk.data.foreach_set("co", (verts + KD[k.name][near]).astype(np.float32).ravel())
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
hair = bpy.data.objects[PRE + "_Hair"]; bun = bpy.data.objects[PRE + "_HairBun"]; tie = bpy.data.objects[PRE + "_HairTie"]
hbvh, HV, HT = bvh_of(hair); bbvh, BV, BT = bvh_of(bun)
tie_c = np.array([tie.matrix_world @ v.co for v in tie.data.vertices]).mean(0)
bun_c = BV.mean(0)
bdir = bun_c - tie_c; bdir /= np.linalg.norm(bdir)
e1 = np.cross(bdir, [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(bdir, e1)
def on_scalp(p, off):
    loc, n, _, _ = hbvh.find_nearest(Vector(p)); n = np.array(n)
    return np.array(loc) + n * off, n
strips = []
# ear centres: strips whose path would bridge over an ear are dropped (they float as ghost panels)
_eg = body.vertex_groups["ears"].index
_ev = np.array([body.matrix_world @ v.co for v in bme.vertices if any(g.group == _eg and g.weight > 0.3 for g in v.groups)])
EARS = [_ev[_ev[:, 0] > 0].mean(0), _ev[_ev[:, 0] < 0].mean(0)]
# ---- scalp strips: roots spread over the hairline and the scalp, all heading for the hair tie ----
P0, _ = sample(HV, HT, 2600)
# hairline bias: boundary verts of the shell
bm = bmesh.new(); bm.from_mesh(hair.data)
edge_v = np.array([hair.matrix_world @ v.co for v in bm.verts if v.is_boundary]); bm.free()
edge_pick = edge_v[rnd.choice(len(edge_v), min(450, len(edge_v)))]
P0 = np.vstack([P0, edge_pick + rnd.normal(0, 0.002, edge_pick.shape)])
sel = []; kd2 = KDTree(len(P0))
for i, p in enumerate(P0): kd2.insert(Vector(p), i)
kd2.balance(); taken = np.zeros(len(P0), bool)
for i in rnd.permutation(len(P0)):
    if taken[i]: continue
    sel.append(i)
    for (_, j, _) in kd2.find_range(Vector(P0[i]), 0.0080): taken[j] = True
roots = P0[sel]
_eL = rig.matrix_world @ rig.data.bones["eye.L"].head_local
K = 9
for r in roots:
    is_front = (r[1] < _eL.y + 0.038) and (r[2] < _eL.z + 0.058)
    if is_front:
        # keep coverage, but start the strip 1.2 cm back toward the bun so the forehead edge is soft
        r = r + 0.012 * (tie_c - r) / (np.linalg.norm(tie_c - r) + 1e-9)
    ang = rnd.uniform(0, 2 * math.pi); rad = rnd.uniform(0.010, 0.022)
    end = tie_c + (e1 * math.cos(ang) + e2 * math.sin(ang)) * rad - bdir * 0.004
    if np.linalg.norm(end - r) < 0.03: continue
    layer = rnd.uniform(0.0012, 0.0055)
    P, N = [], []
    for k in range(K):
        t = k / (K - 1)
        q = r + (end - r) * t
        p, n = on_scalp(q, layer + 0.0025 * t)
        if k == K - 1: p = end + n * 0.002
        P.append(p); N.append(n)
    P = np.array(P); N = np.array(N)
    if min(np.linalg.norm(P - e, axis=1).min() for e in EARS) < 0.034: continue
    d0 = P[1] - P[0]; d0 /= np.linalg.norm(d0) + 1e-9
    P[0] = P[0] - d0 * 0.004 - N[0] * 0.0015          # root starts just past the shell edge, tucked to the skin
    # slight lateral wave so the strips don't look combed by a robot
    side = np.cross(N[K // 2], (P[-1] - P[0]) / (np.linalg.norm(P[-1] - P[0]) + 1e-9))
    P += np.outer(np.sin(np.linspace(0, math.pi, K)) * rnd.normal(0, 0.003), side)
    w0 = rnd.uniform(0.008, 0.013) if is_front else rnd.uniform(0.011, 0.017)
    Wd = w0 * np.interp(np.linspace(0, 1, K), [0, 0.1, 0.8, 1], [0.75, 1.0, 0.85, 0.22 if is_front else 0.45])
    strips.append((P, N, Wd, *col(int(rnd.integers(4)))))
n_scalp = len(strips)
# ---- soft, uneven fringe: a few loose pieces that fell forward, not a blunt cut (Peyton, Dec 4) ----
front_edge = edge_v[(edge_v[:, 1] < _eL.y + 0.050) & (edge_v[:, 2] > _eL.z - 0.005)]
n_fringe = min(90, len(front_edge))
for p in front_edge[rnd.choice(len(front_edge), n_fringe, replace=False)] if n_fringe else []:
    loc, n, _, _ = hbvh.find_nearest(Vector(p)); n = np.array(n); p = np.array(loc) + n * 0.0014
    down = np.array([rnd.normal(0, 0.45), -0.30, -1.0]); down = down - n * min(0.35, float(np.dot(down, n))); down /= np.linalg.norm(down)
    p = p - down * 0.014                                  # root starts 14 mm up inside the hair, so there is no loose triangle on the forehead
    L = 0.014 + float(rnd.choice((0.006, 0.010, 0.014, 0.020, 0.026)))
    KF = 6
    P = np.array([p + down * L * t + n * (0.003 * t * (1 - t) * 4) for t in np.linspace(0, 1, KF)])
    Wd = np.interp(np.linspace(0, 1, KF), [0, 0.5, 1], [rnd.uniform(0.0040, 0.0060), rnd.uniform(0.0030, 0.0045), 0.0006])
    strips.append((P, np.repeat(n[None], KF, 0), Wd, *col(int(rnd.integers(4)))))
# ---- bun: wrapped strips around the bun ----
for i in range(46):
    ax = rnd.normal(size=3); ax /= np.linalg.norm(ax)
    a1 = np.cross(ax, [0.3, 0.5, 0.8]); a1 /= np.linalg.norm(a1); a2 = np.cross(ax, a1)
    start = rnd.uniform(0, 2 * math.pi); span = rnd.uniform(math.pi * 0.9, math.pi * 1.6); KB = 12
    P, N = [], []
    for k in range(KB):
        th = start + span * k / (KB - 1)
        q = bun_c + (a1 * math.cos(th) + a2 * math.sin(th)) * 0.07
        loc, n, _, _ = bbvh.find_nearest(Vector(q)); n = np.array(n)
        P.append(np.array(loc) + n * rnd.uniform(0.0015, 0.0045)); N.append(n)
    P = np.array(P); N = np.array(N)
    strips.append((P, N, np.full(KB, rnd.uniform(0.016, 0.026)) * np.interp(np.linspace(0, 1, KB), [0, 0.15, 0.85, 1], [0.6, 1, 1, 0.5]), *col(int(rnd.integers(4)))))
# a few loose ends sticking out of the bun (messy)
for i in range(22):
    d = rnd.normal(size=3); d -= bdir * np.dot(d, bdir) * 0.3; d /= np.linalg.norm(d)
    loc, n, _, _ = bbvh.find_nearest(Vector(bun_c + d * 0.08)); n = np.array(n); p0 = np.array(loc)
    t = np.cross(n, rnd.normal(size=3)); t /= np.linalg.norm(t)
    P = np.array([p0 - n * 0.004 + t * 0.012 * s + n * 0.022 * s * s for s in np.linspace(0, 1, 5)])
    N = np.array([np.cross(t, np.cross(n, t)) for _ in range(5)])
    strips.append((P, N, np.linspace(0.010, 0.004, 5), *col(int(rnd.integers(4)))))
# ---- loose wisps: temples and nape ----
eL = rig.matrix_world @ rig.data.bones["eye.L"].head_local
for sx in (1, -1):
    for i in range(3):
        q = np.array([sx * (abs(eL.x) + 0.040 + 0.006 * i), eL.y + 0.030 + 0.004 * i, eL.z + 0.030])
        p0, n = on_scalp(q, 0.002)
        P = [p0]
        for k in range(1, 6):
            t = k / 5
            q2 = p0 + np.array([sx * 0.004 * t, -0.004 * t, -0.050 * t]) + n * (0.005 * t)
            loc, nn, _, _ = BVHTree.FromPolygons([Vector(x) for x in BW], [tuple(x) for x in np.array([[0, 1, 2]])]).find_nearest(Vector(q2)) if False else (None, n, None, None)
            P.append(q2 + rnd.normal(0, 0.0015, 3))
        P = np.array(P); N = np.repeat(n[None], len(P), 0)
        strips.append((P, N, np.linspace(0.0028, 0.0012, len(P)), *col(int(rnd.integers(4)))))
nape = [p for p in edge_v if p[2] < eL.z - 0.07 and p[1] > eL.y + 0.10]
for p in [nape[j] for j in rnd.choice(len(nape), min(8, len(nape)), replace=False)] if nape else []:
    n = body_normal_at(p); n /= np.linalg.norm(n)
    P = np.array([p + n * 0.002 + np.array([0, 0.002, -0.012]) * k / 3 for k in range(4)])
    strips.append((P, np.repeat(n[None], 4, 0), np.linspace(0.006, 0.003, 4), *col(int(rnd.integers(4)))))
print("STRIPS scalp", n_scalp, "total", len(strips))
hm = card_mat(PRE + "_HairCards", PRE.lower() + "_hair_cards_rgba.png", 0.6, 0.1)
build_strips(PRE + "_HairCards", strips, hm)
for nd in bpy.data.materials[PRE + "_Hair"].node_tree.nodes:
    if nd.type == "BSDF_PRINCIPLED": nd.inputs["Roughness"].default_value = 0.85
    if nd.type == "MIX" and nd.data_type == "RGBA":      # the shell is now only the base under the cards: one flat dark tone, no speckle
        nd.inputs[6].default_value = (0.032, 0.010, 0.009, 1); nd.inputs[7].default_value = (0.032, 0.010, 0.009, 1)
# ---------- brow strands (same method as Jules, her colour, finer) ----------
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
    P, _ = sample(V, T, 130)
    quads = []; uvs = []
    for p in P:
        n = body_normal_at(p); n /= np.linalg.norm(n)
        f = (abs(p[0]) - xin) / (xout - xin + 1e-6)
        ang = math.radians(70 - 95 * f + rnd.normal(0, 8))
        d = np.array([side * math.cos(ang), 0.0, math.sin(ang)]); d = d - n * np.dot(d, n); d /= np.linalg.norm(d)
        bb = np.cross(n, d); L = rnd.uniform(0.0050, 0.0075) * (1.0 - 0.3 * f); w = 0.0010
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
