"""Event-outfit helpers (Jules, Dec 5). Costume pieces are built here as plain numpy meshes, skinned to Jules's 55-bone rig,
and exported as small glbs that carry the SAME armature (bone names identical) so the engine can re-parent the pieces
onto jules.glb's skeleton. Run via s17_outfits.py. Never save the blend you run this on."""
import bpy, bmesh, numpy as np, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
rig = bpy.data.objects["Jules_Rig"]
BL = [b.name for b in rig.data.bones]; BI = {n: i for i, n in enumerate(BL)}
D = os.path.dirname(bpy.data.filepath); TXO = os.path.join(D, "textures", "outfits")
os.makedirs(TXO, exist_ok=True)
rng = np.random.default_rng(17)
def bh(n): return np.array(rig.matrix_world @ rig.data.bones[n].head_local)
def bt(n): return np.array(rig.matrix_world @ rig.data.bones[n].tail_local)
def norm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
COLL = {}
def coll(name):
    if name not in COLL:
        c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); COLL[name] = c
    return COLL[name]
# ---------- source meshes (Jules clothes carry good weights already) ----------
def src(name):
    o = bpy.data.objects[name]; me = o.data; mw = np.array(o.matrix_world); n = len(me.vertices)
    V = np.array([v.co[:] for v in me.vertices]) @ mw[:3, :3].T + mw[:3, 3]
    F = [tuple(p.vertices) for p in me.polygons]
    W = np.zeros((n, len(BL)))
    for v in me.vertices:
        for g in v.groups:
            nm = o.vertex_groups[g.group].name
            if nm in BI: W[v.index, BI[nm]] = g.weight
    return {"V": V, "F": F, "W": W, "N": vnormals(V, F)}
def vnormals(V, F):
    N = np.zeros_like(V)
    for f in F:
        a, b, c = V[f[0]], V[f[1]], V[f[2]]; n = np.cross(b - a, c - a)
        for i in f: N[i] += n
    return norm(N)
def wsum(S, names): return sum(S["W"][:, BI[n]] for n in names)
ARM_L = ["upperarm_l", "lowerarm_l", "hand_l"]; ARM_R = ["upperarm_r", "lowerarm_r", "hand_r"]
def sub(S, vmask, off=0.0):
    """faces whose vertices are all in vmask -> new piece, vertices moved along normals by off (scalar or per-vertex array)"""
    keep = [f for f in S["F"] if all(vmask[i] for i in f)]
    used = sorted({i for f in keep for i in f}); remap = {o: n for n, o in enumerate(used)}
    off = np.broadcast_to(np.asarray(off, float), (len(S["V"]),))
    V = S["V"][used] + S["N"][used] * off[used][:, None]
    return {"V": V, "F": [tuple(remap[i] for i in f) for f in keep], "W": S["W"][used].copy(), "N": S["N"][used]}
# ---------- primitives ----------
def merge(parts):
    V, F, W = [], [], []; base = 0
    for p in parts:
        V.append(p["V"]); F += [tuple(i + base for i in f) for f in p["F"]]; W.append(p["W"]); base += len(p["V"])
    return {"V": np.vstack(V), "F": F, "W": np.vstack(W)}
def rigid(V, F, bone, bone2=None, mix=0.0):
    W = np.zeros((len(V), len(BL))); W[:, BI[bone]] = 1.0 - mix
    if bone2: W[:, BI[bone2]] = mix
    return {"V": np.asarray(V, float), "F": F, "W": W}
def rot_to(a_to):
    """rotation matrix taking +Z to unit vector a_to"""
    z = np.array([0, 0, 1.0]); a = norm(a_to); v = np.cross(z, a); c = float(np.dot(z, a))
    if np.linalg.norm(v) < 1e-9: return np.eye(3) if c > 0 else np.diag([1, -1, -1.0])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3) + K + K @ K / (1 + c)
def Rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def sphere(c, r, R=None, nu=12, nv=7):
    r = np.broadcast_to(np.asarray(r, float), (3,)); V = [np.array([0, 0, r[2]])]; F = []
    for j in range(1, nv):
        th = math.pi * j / nv
        for i in range(nu): ph = 2 * math.pi * i / nu; V.append(np.array([r[0] * math.sin(th) * math.cos(ph), r[1] * math.sin(th) * math.sin(ph), r[2] * math.cos(th)]))
    V.append(np.array([0, 0, -r[2]])); V = np.array(V)
    for i in range(nu): F.append((0, 1 + i, 1 + (i + 1) % nu))
    for j in range(nv - 2):
        for i in range(nu):
            a = 1 + j * nu + i; b = 1 + j * nu + (i + 1) % nu; F.append((a, a + nu, b + nu, b))
    last = len(V) - 1
    for i in range(nu): F.append((last, 1 + (nv - 2) * nu + (i + 1) % nu, 1 + (nv - 2) * nu + i))
    if R is not None: V = V @ np.asarray(R).T
    return V + np.asarray(c, float), F
def tube(path, radii, n=8, cap=True, flat=1.0):
    path = np.asarray(path, float); K = len(path); radii = np.broadcast_to(np.asarray(radii, float), (K,))
    T = norm(np.gradient(path, axis=0)); up = np.array([0, 0, 1.0]); V = []
    for k in range(K):
        t = T[k]; u = up if abs(np.dot(t, up)) < 0.95 else np.array([1.0, 0, 0]); b1 = norm(np.cross(t, u)); b2 = np.cross(t, b1)
        for i in range(n): a = 2 * math.pi * i / n; V.append(path[k] + radii[k] * (b1 * math.cos(a) + flat * b2 * math.sin(a)))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(K - 1) for i in range(n)]
    V = np.array(V)
    if cap:
        for k in (0, K - 1):
            V = np.vstack([V, path[k]]); c = len(V) - 1
            for i in range(n):
                a, b = k * n + i, k * n + (i + 1) % n; F.append((c, b, a) if k == 0 else (c, a, b))
    return V, F
def grid(Pgrid):
    """Pgrid (rows, cols, 3) -> quads (open in both directions)"""
    r, c, _ = Pgrid.shape; V = Pgrid.reshape(-1, 3)
    F = [(i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j) for i in range(r - 1) for j in range(c - 1)]
    return V, F
def prism(poly, thick, origin, ex, ey, ez):
    """extrude a 2D polygon (list of (a,b)) along ez by thick (centred), frame ex,ey,ez. non-convex ok."""
    bm = bmesh.new(); vs = [bm.verts.new((0, 0, 0)) for _ in poly]
    for v, (a, b) in zip(vs, poly): v.co = Vector((a, b, 0))
    f = bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=[f])
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=thick)
    bm.verts.ensure_lookup_table(); P = np.array([v.co[:] for v in bm.verts]); P[:, 2] -= thick / 2
    F = [tuple(v.index for v in f.verts) for f in bm.faces]; bm.free()
    M = np.column_stack([ex, ey, ez]); return P @ M.T + np.asarray(origin, float), F
def quad_card(P0, P1, w0, w1, up, curve=0.0, K=6):
    """curved ribbon from P0 to P1 (double sided card)"""
    ts = np.linspace(0, 1, K); P = [P0 + (P1 - P0) * t + up * curve * math.sin(math.pi * t) for t in ts]
    T = norm(np.gradient(np.array(P), axis=0)); V = []
    for k, t in enumerate(ts):
        s = norm(np.cross(T[k], up)); w = w0 + (w1 - w0) * t
        V += [P[k] - s * w / 2, P[k] + s * w / 2]
    F = [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(K - 1)]
    return np.array(V), F
def dome_grid(center, rx, ry, zb, zt, prof, n=40, cut=None, arc=None):
    """helmet-like shell. zb: function of theta (0 = front, -Y) -> bottom z. prof: [(h 0..1, rho)], rho==0 closes the top.
    cut(theta,h)->True drops that quad. arc=(t0,t1) in radians keeps only that angular range (open sides)"""
    t0, t1 = (-math.pi, math.pi) if arc is None else arc
    full = arc is None; cols = n + (0 if full else 1); thetas = np.linspace(t0, t1, n, endpoint=not full) if not full else np.linspace(t0, t1, n, endpoint=False)
    V = []; R = len(prof)
    for hh, rho in prof:
        for th in thetas:
            z = zb(th) + (zt - zb(th)) * hh
            V.append((center[0] + rx * rho * math.sin(th), center[1] - ry * rho * math.cos(th), z))
    V = np.array(V); ncol = len(thetas); F = []
    for j in range(R - 1):
        for i in range(ncol if full else ncol - 1):
            i2 = (i + 1) % ncol; th_mid = thetas[i] + (thetas[1] - thetas[0]) / 2; hm = (prof[j][0] + prof[j + 1][0]) / 2
            if cut and cut(th_mid, hm): continue
            F.append((j * ncol + i, j * ncol + i2, (j + 1) * ncol + i2, (j + 1) * ncol + i))
    if prof[-1][1] == 0:
        pass  # rho 0 row collapses to a point ring: fine, degenerate quads become triangles
    return V, F
# ---------- materials ----------
def mat(name, color, rough=0.8, metal=0.0, img=None, emit=None, estr=0.0, alpha=1.0, spec=0.5):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = [n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"][0]
    P = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(P.outputs[0], out.inputs[0])
    c = tuple(int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)) if isinstance(color, str) else color
    lin = [(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c]
    P.inputs["Base Color"].default_value = (*lin, 1); P.inputs["Roughness"].default_value = rough; P.inputs["Metallic"].default_value = metal
    P.inputs["Alpha"].default_value = alpha
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img, check_existing=True); nt.links.new(t.outputs[0], P.inputs["Base Color"])
    if emit:
        e = tuple(int(emit[i:i + 2], 16) / 255 for i in (1, 3, 5)); P.inputs["Emission Color"].default_value = (*[(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in e], 1); P.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        try: m.surface_render_method = "BLENDED"
        except Exception: pass
    m.use_backface_culling = False
    return m
def uv_cyl(V, c=(0, -0.04), vs=1.0, us=1.0):
    return np.column_stack([(np.arctan2(V[:, 0] - c[0], -(V[:, 1] - c[1])) / (2 * math.pi) + 0.5) * us, V[:, 2] * vs])
def make(cname, name, piece, material, uvfn=None, solid=0.0, solid_off=-1.0, shade_smooth=True, extra_mats=None):
    V, F, W = piece["V"], piece["F"], piece["W"]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], [tuple(int(i) for i in f) for f in F]); me.update()
    o = bpy.data.objects.new(name, me); coll(cname).objects.link(o); me.materials.append(material)
    uv = me.uv_layers.new(name="UVMap")
    lv = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", lv)
    UV = uvfn(V[lv]) if uvfn else np.column_stack([V[lv, 0] * 3, V[lv, 2] * 3])
    if uvfn:
        for p in me.polygons:
            ls = list(p.loop_indices); u = UV[ls, 0]; ref = np.median(u); UV[ls, 0] = u - np.round(u - ref)
    uv.data.foreach_set("uv", UV.astype(np.float32).ravel())
    nz = W > 1e-3
    tot = W.sum(1, keepdims=True); W = W / np.maximum(tot, 1e-9)
    for bi in np.where(nz.any(0))[0]:
        vg = o.vertex_groups.new(name=BL[bi])
        for i in np.where(W[:, bi] > 1e-3)[0]: vg.add([int(i)], float(W[i, bi]), "REPLACE")
    if shade_smooth:
        for p in me.polygons: p.use_smooth = True
    if solid:
        s = o.modifiers.new("Solid", "SOLIDIFY"); s.thickness = solid; s.offset = solid_off; s.use_even_offset = True
    o.parent = rig; am = o.modifiers.new("Armature", "ARMATURE"); am.object = rig
    return o
