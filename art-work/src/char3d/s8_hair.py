"""v2 step 2: hair cards (short coily hair under and around the cap, sideburns, nape) and brow strand cards.
Cards follow the face shape keys (each card vertex copies its nearest body vertex's key offsets) and are skinned to the head bone."""
import bpy, bmesh, numpy as np, math, os, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
TEX = os.path.abspath(os.path.join(os.path.dirname(bpy.data.filepath), "textures"))
rig = bpy.data.objects["Jules_Rig"]; body = bpy.data.objects["Jules_Body"]
rnd = np.random.default_rng(5)
for _n in ("Jules_HairCards", "Jules_BrowStrands_L", "Jules_BrowStrands_R"):
    if bpy.data.objects.get(_n): bpy.data.objects.remove(bpy.data.objects[_n])
for _m in ("Jules_HairCards", "Jules_BrowStrands"):
    if bpy.data.materials.get(_m): bpy.data.materials.remove(bpy.data.materials[_m])
def world_tris(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = o.to_mesh() if False else o.data
    mw = o.matrix_world; V = np.array([mw @ v.co for v in me.vertices]); tris = []
    for p in me.polygons:
        vs = list(p.vertices)
        for i in range(1, len(vs) - 1): tris.append((vs[0], vs[i], vs[i + 1]))
    return V, np.array(tris)
def sample(V, T, count):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]
    cr = np.cross(b - a, c - a); area = np.linalg.norm(cr, axis=1); nrm = cr / (area[:, None] + 1e-12)
    idx = rnd.choice(len(T), count, p=area / area.sum())
    u, v = rnd.random(count), rnd.random(count); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]
    P = a[idx] + (b[idx] - a[idx]) * u[:, None] + (c[idx] - a[idx]) * v[:, None]
    return P, nrm[idx]
# body KD + per-key world deltas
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
def build(name, quads, uvs, mat):
    """quads: (N,4,3) world positions; uvs: (N,4,2)"""
    me = bpy.data.meshes.new(name); N = len(quads)
    verts = quads.reshape(-1, 3); faces = [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(N)]
    me.from_pydata(verts.tolist(), [], faces); me.update()
    uvl = me.uv_layers.new(name="UVMap")
    for i, poly in enumerate(me.polygons):
        for j, li in enumerate(poly.loop_indices): uvl.data[li].uv = uvs[i, j]
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    # shape keys from nearest body vertex
    o.shape_key_add(name="Basis")
    near = np.array([kd.find(Vector(p))[1] for p in verts])
    for k in keys[1:]:
        sk = o.shape_key_add(name=k.name); sk.data.foreach_set("co", (verts + KD[k.name][near]).astype(np.float32).ravel())
    vg = o.vertex_groups.new(name="head"); vg.add(list(range(len(verts))), 1.0, "REPLACE")
    am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig; o.parent = rig
    print("HAIR", name, N, "cards", 2 * N, "tris")
    return o
def card_mat(name, img, rough, spec, alpha_mul=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; P = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, img)); t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], P.inputs["Base Color"])
    if alpha_mul != 1.0:
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = alpha_mul
        nt.links.new(t.outputs["Alpha"], mm.inputs[0]); nt.links.new(mm.outputs[0], P.inputs["Alpha"])
    else:
        nt.links.new(t.outputs["Alpha"], P.inputs["Alpha"])
    P.inputs["Roughness"].default_value = rough; P.inputs["Specular IOR Level"].default_value = spec
    try: m.surface_render_method = "DITHERED"
    except Exception: pass
    return m
# ---------- scalp hair cards ----------
hair = bpy.data.objects["Jules_Hair"]; V, T = world_tris(hair)
cap_objs = [bpy.data.objects[n] for n in ("Jules_Cap", "Jules_CapBrim")]
caps = []
for co in cap_objs:
    cv, ct = world_tris(co); caps.append(BVHTree.FromPolygons([Vector(x) for x in cv], [tuple(x) for x in ct]))
P, Nn = sample(V, T, 9000)
keep = []
for i in range(len(P)):
    p = Vector(P[i]); n = Vector(Nn[i])
    hit = any(bv.ray_cast(p, n, 0.03)[0] is not None for bv in caps) or any(bv.ray_cast(p, Vector((0, 0, 1)), 0.02)[0] is not None for bv in caps[:1])
    if not hit: keep.append(i)
P, Nn = P[keep], Nn[keep]
# thin to an even density (~ 1 card per 0.6 cm^2)
sel = []; kd2 = KDTree(len(P))
for i, p in enumerate(P): kd2.insert(Vector(p), i)
kd2.balance(); taken = np.zeros(len(P), bool)
for i in rnd.permutation(len(P)):
    if taken[i]: continue
    sel.append(i)
    for (_, j, _) in kd2.find_range(Vector(P[i]), 0.0034): taken[j] = True
P, Nn = P[sel], Nn[sel]
grow = np.array([0.0, 0.35, -1.0]); grow /= np.linalg.norm(grow)
quads = []; uvs = []
for p, n in zip(P, Nn):
    n = n / np.linalg.norm(n)
    t = grow - n * np.dot(grow, n)
    if np.linalg.norm(t) < 1e-4: t = np.cross(n, [1, 0, 0])
    t /= np.linalg.norm(t); b = np.cross(n, t)
    a = math.radians(rnd.uniform(8, 26)); spin = rnd.uniform(-0.5, 0.5)
    t2 = t * math.cos(spin) + b * math.sin(spin); b2 = np.cross(n, t2)
    up = t2 * math.cos(a) + n * math.sin(a)
    w = rnd.uniform(0.009, 0.012); h = rnd.uniform(0.0075, 0.010)
    base = p - n * 0.0012
    q = [base - b2 * w / 2, base + b2 * w / 2, base + b2 * w / 2 + up * h, base - b2 * w / 2 + up * h]
    quads.append(q); k = rnd.integers(4)
    uvs.append([(k / 4 + 0.005, 0.0), ((k + 1) / 4 - 0.005, 0.0), ((k + 1) / 4 - 0.005, 1.0), (k / 4 + 0.005, 1.0)])
hm = card_mat("Jules_HairCards", "jules_hair_cards_rgba.png", 0.75, 0.08)
build("Jules_HairCards", np.array(quads), np.array(uvs), hm)
# darken the shell underneath (it is now the scalp-hair base)
for nd in bpy.data.materials["Jules_Hair"].node_tree.nodes:
    if nd.type == "BSDF_PRINCIPLED": nd.inputs["Roughness"].default_value = 0.85
# ---------- brow strands ----------
bm_ = card_mat("Jules_BrowStrands", "jules_brow_strand_rgba.png", 0.7, 0.12)
for side, nm in ((1, "Jules_Brow_L"), (-1, "Jules_Brow_R")):
    bo = bpy.data.objects[nm]; V, T = world_tris(bo)
    xs = np.abs(V[:, 0]); xin, xout = xs.min(), xs.max()
    P, _ = sample(V, T, 150)
    quads = []; uvs = []
    for p in P:
        n = body_normal_at(p); n /= np.linalg.norm(n)
        f = (abs(p[0]) - xin) / (xout - xin + 1e-6)              # 0 inner .. 1 outer
        ang = math.radians(75 - 95 * f + rnd.normal(0, 8))        # inner: up, outer: out and a bit down
        d = np.array([side * math.cos(ang), 0.0, math.sin(ang)])
        d = d - n * np.dot(d, n); d /= np.linalg.norm(d)
        bb = np.cross(n, d); L = rnd.uniform(0.0055, 0.0085) * (1.0 - 0.3 * f); w = 0.0011
        base = p + n * 0.0006
        tip = base + d * L + n * 0.0007
        quads.append([base - bb * w / 2, base + bb * w / 2, tip + bb * w / 2, tip - bb * w / 2])
        uvs.append([(0, 0), (1, 0), (1, 1), (0, 1)])
    build(nm.replace("Brow", "BrowStrands"), np.array(quads), np.array(uvs), bm_)
# old brow cards become the soft base layer under the strands
for nd in bpy.data.materials["Jules_Brows"].node_tree.nodes:
    if nd.type == "BSDF_PRINCIPLED" and nd.inputs["Alpha"].is_linked and nd.inputs["Alpha"].links[0].from_node.type != "MATH":
        src = nd.inputs["Alpha"].links[0].from_socket; nt = bpy.data.materials["Jules_Brows"].node_tree
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.55
        nt.links.new(src, mm.inputs[0]); nt.links.new(mm.outputs[0], nd.inputs["Alpha"])
bpy.ops.wm.save_mainfile()
