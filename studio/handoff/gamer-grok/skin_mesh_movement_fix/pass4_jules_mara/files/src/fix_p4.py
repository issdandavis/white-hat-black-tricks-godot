"""Dec 16 pass 4 (Graphy 2): stylized head sculpt + solid sculpted hair + clean collar for Jules and Mara.
pass-3 glb -> pass-4 glb. Rig (55 bones), bone names, the 38 face shape-key names, clip names: unchanged.
usage: blender -b --python fix_p4.py -- <src.glb> <dst.glb> <char> <report.json>
 a sculpt : a smooth spatial warp F (eyes 10-14% larger with their lids, jaw/chin taper, fuller lips, narrower
            nose with a lifted tip, Mara's forehead shortened) is applied to EVERY shape key of every head mesh,
            so each expression still deforms cleanly (a closed lid maps onto the scaled eye, etc.). Then
            normal-direction sculpt deltas (cheekbones, brow ridge, upper-lid crease, under-eye fill) are added to
            Basis and every key alike, and carried to brows/lashes/hair/cap by nearest-skin transfer.
 b hair   : jagged alpha hair cards removed; solid sculpted clumps (open lens ribbons with strand grooves, UVs
            along the strand for the Kajiya hair shader) laid on the scalp shell. Mara: swept up into the bun +
            curtain bangs + face-framing locks. Jules: rows of short tapered tufts under the cap + sideburns.
 c collar : Jules's hoodie neck rim gets a smooth rib band (Fourier-fitted rim, tube) over the saw-tooth edge."""
import bpy, sys, json, math, bmesh, os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, CH, REP = argv[:4]
P = CH.capitalize(); rep = {"char": CH}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
M = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig}
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0); return t * t * (3 - 2 * t)
def gs(d2, s): return np.exp(-d2 / (2 * s * s))
def keys_of(o):
    me = o.data; n = len(me.vertices)
    if me.shape_keys:
        out = []
        for kb in me.shape_keys.key_blocks:
            a = np.empty(n * 3, np.float32); kb.data.foreach_get("co", a); out.append(a.reshape(n, 3).astype(np.float64))
        return out
    a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); return [a.reshape(n, 3).astype(np.float64)]
def put_keys(o, K):
    me = o.data
    if me.shape_keys:
        for kb, X in zip(me.shape_keys.key_blocks, K): kb.data.foreach_set("co", X.astype(np.float32).ravel())
    me.vertices.foreach_set("co", K[0].astype(np.float32).ravel()); me.update()
def world(o, X): mw = np.array(o.matrix_world); return X @ mw[:3, :3].T + mw[:3, 3]
def local(o, X): mi = np.array(o.matrix_world.inverted()); return X @ mi[:3, :3].T + mi[:3, 3]
def wnormals(o):
    me = o.data; n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", a)
    N = a.reshape(n, 3) @ np.array(o.matrix_world)[:3, :3].T; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
# ---------------------------------------------------------------- landmarks (rest pose, world)
body = M[P + "_Body"]
def wco(o): return world(o, keys_of(o)[0])
EC = {s: wco(M[P + "_Eye_" + s]).mean(0) for s in ("L", "R")}
ER = float(np.linalg.norm(wco(M[P + "_Eye_L"]) - EC["L"], axis=1).max())
ez = float(EC["L"][2]); ey = float(EC["L"][1]); ex = float(abs(EC["L"][0]) + abs(EC["R"][0])) / 2
Mo = wco(M[P + "_Mouth"]); mz = float((Mo[:, 2].min() + Mo[:, 2].max()) / 2); my = float(Mo[:, 1].min())
hb = rig.data.bones["head"]; hy = float((rig.matrix_world @ hb.head_local).y); hz = float((rig.matrix_world @ hb.head_local).z)
nb = rig.data.bones["neck_01"]; nz = float((rig.matrix_world @ nb.head_local).z)
Bw = wco(body)
sel = (np.abs(Bw[:, 0]) < 0.004) & (Bw[:, 2] > mz + 0.01) & (Bw[:, 2] < ez - 0.005)
tip = Bw[sel][np.argmin(Bw[sel][:, 1])]; tz = float(tip[2]); ty = float(tip[1])
cz = mz - 0.04
rep["landmarks"] = dict(ez=ez, ey=ey, ex=ex, ER=ER, mz=mz, my=my, hy=hy, hz=hz, nz=nz, tip=[tz, ty], cz=cz)
print("LM", rep["landmarks"])
PR = {
 "jules": dict(eye_s=1.13, lid_open=1.12, crease=0.0009, cheek=0.0022, hollow=0.0009, under=0.0018, jaw=0.12, mouth_up=0.0025, corner_up=0.0012, chin_fwd=0.0032, chin_up=0.0,
               nose_n=0.10, nose_up=0.0010, lip_z=0.06, lip_fwd=0.0, brow=0.0024, temple=0.05, fore_z=0.0, smile_corner=0.0006),
 "mara": dict(eye_s=1.17, lid_open=1.12, crease=0.0009, cheek=0.0028, hollow=0.0, under=0.0012, jaw=0.12, mouth_up=0.0015, corner_up=0.0010, chin_fwd=0.0, chin_up=0.0035,
              nose_n=0.13, nose_up=0.0018, lip_z=0.14, lip_fwd=0.0007, brow=0.0009, temple=0.045, fore_z=0.07, smile_corner=0.0008),
}[CH]
rep["params"] = PR
# ---------------------------------------------------------------- a: warp F (applied to every key's coords)
def F(X):
    X0 = X.copy(); X = X.copy(); x, y, z = X[:, 0], X[:, 1], X[:, 2]
    reye = np.minimum(np.linalg.norm(X0 - EC["L"], axis=1), np.linalg.norm(X0 - EC["R"], axis=1))
    front = ss(hy + 0.02, hy - 0.05, y)                     # 1 on the face, 0 behind the ears
    head = ss(nz + 0.01, cz - 0.004, z)                     # 0 on the neck, 1 from the chin up
    # Mara: shorten the forehead (front-weighted compression above the brow) + narrower temples (both)
    zb = ez + 0.03
    if PR["fore_z"] > 0:
        w = front * ss(zb, zb + 0.02, z) * ss(hy - 0.02, hy - 0.08, y)
        z[:] = z - w * PR["fore_z"] * (z - zb)
    wt = front * ss(ez - 0.015, ez + 0.02, z) * head
    x[:] = x * (1 - PR["temple"] * wt * ss(hy - 0.0, hy - 0.06, y))
    # jaw/chin taper: 0 at the cheekbones, full from the mouth down, fading out on the neck
    wj = (1 - ss(ez - 0.035, mz - 0.006, z)) * head * ss(hy + 0.03, hy - 0.02, y)
    x[:] = x * (1 - PR["jaw"] * wj)
    # chin
    wc = gs(x * x, 0.018) * gs((z - cz) ** 2, 0.014) * front
    y[:] = y - PR["chin_fwd"] * wc
    wu = (1 - ss(cz - 0.02, mz - 0.005, z)) * head * front
    z[:] = z + PR["chin_up"] * wu
    # nose: narrower wings, slightly lifted tip
    wn = gs((z - (tz + 0.002)) ** 2, 0.011) * (1 - ss(0.018, 0.03, np.abs(x))) * ss(ty + 0.035, ty + 0.012, y)
    x[:] = x * (1 - PR["nose_n"] * wn)
    wtip = gs((x * x + (y - ty) ** 2 + (z - tz) ** 2), 0.007)
    z[:] = z + PR["nose_up"] * wtip; y[:] = y + 0.4 * PR["nose_up"] * wtip
    # lips: fuller (vertical scale about the lip line) and a touch forward
    wl = gs(x * x, 0.022) * gs((z - mz) ** 2, 0.011) * ss(my + 0.04, my + 0.01, y)
    z[:] = mz + (z - mz) * (1 + PR["lip_z"] * wl)
    y[:] = y - PR["lip_fwd"] * wl
    # shorter philtrum (mouth block lifted) + friendly up-turned corners
    wm = gs(x * x, 0.030) * gs((z - mz) ** 2, 0.016) * ss(my + 0.05, my + 0.015, y)
    z[:] = z + PR["mouth_up"] * wm
    wk = (gs((x - 0.026) ** 2, 0.008) + gs((x + 0.026) ** 2, 0.008)) * gs((z - mz) ** 2, 0.008) * ss(my + 0.05, my + 0.015, y)
    z[:] = z + PR["corner_up"] * wk
    # the eye sockets only get the eye scale below (the rigid eyeball can't follow the other warps)
    meye = ss(ER * 1.5, ER * 2.9, reye)[:, None]
    X[:] = X0 + (X - X0) * meye
    # eyes + lids: radial scale about each eye centre (lids/lashes follow, closed lids stay closed)
    for s in ("L", "R"):
        c = EC[s]; D = X - c; r = np.linalg.norm(D, axis=1)
        # lid opening: rotate lid points round the eye centre toward a taller opening (they stay on the eyeball sphere)
        wo = (1 - ss(ER * 1.5, ER * 2.5, r)) * (1 - ss(0.35 * ER, 0.95 * ER, np.abs(D[:, 0])))   # open the middle, keep the corners sealed
        Do = D * np.array([1.0, 1.0, 1.0])[None, :]; Do[:, 2] *= 1 + (PR["lid_open"] - 1) * wo
        D = Do / np.maximum(np.linalg.norm(Do, axis=1, keepdims=True), 1e-9) * r[:, None]
        w = 1 - ss(ER * 1.45, ER * 2.6, r)
        X[:] = c + D * (1 + (PR["eye_s"] - 1) * w)[:, None]
    return X
# ---------------------------------------------------------------- normal-direction sculpt deltas (index based, Body)
def bumps(Xw, N):
    x, y, z = Xw[:, 0], Xw[:, 1], Xw[:, 2]
    front = ss(hy + 0.0, hy - 0.06, y)
    amp = np.zeros(len(Xw)); crease = np.zeros(len(Xw))
    # keep the lid margins on the eyeball: no normal push within ~1.2 eye radii (the margin normals point INTO the eye)
    reye = np.minimum(np.linalg.norm(Xw - EC["L"], axis=1), np.linalg.norm(Xw - EC["R"], axis=1))
    m_eye = ss(ER * 1.2, ER * 1.75, reye); m_cr = ss(ER * 1.12, ER * 1.3, reye)
    for sx in (1, -1):
        e = EC["L"] if sx > 0 else EC["R"]
        dx = x - e[0]; dz = z - e[2]
        # cheekbone: high and slightly outside the eye
        amp += PR["cheek"] * gs((x - sx * (ex + 0.020)) ** 2 + (z - (ez - 0.024)) ** 2, 0.012)
        amp -= PR["hollow"] * gs((x - sx * (ex + 0.020)) ** 2 + (z - (ez - 0.052)) ** 2, 0.010)
        # under-eye fill (kills the dark socket smudge)
        amp += PR["under"] * gs(dx * dx * 0.6 + (dz + 0.025 * PR["eye_s"]) ** 2, 0.0075)
        # brow ridge
        amp += PR["brow"] * gs((x - sx * (ex - 0.002)) ** 2 * 0.5 + (z - (ez + 0.026)) ** 2, 0.010)
        # upper-lid crease: thin inward groove on an arc above the eye
        rr = np.sqrt(dx * dx + (dz * 1.25) ** 2); rc = ER * PR["eye_s"] * 1.18
        crease -= PR["crease"] * gs((rr - rc) ** 2, 0.0016) * ss(0.002, 0.008, dz) * (1 - ss(0.012, 0.022, np.abs(dx) - 0.004))
        # smile corners: tiny tuck at the mouth corners (friendly resting mouth)
        amp -= PR["smile_corner"] * gs((x - sx * 0.026) ** 2 + (z - (mz + 0.001)) ** 2, 0.004)
    return N * ((amp * m_eye + crease * m_cr) * front)[:, None]
HEADOBJ = [n for n in M if any(k in n for k in ("_Body", "_Eye_", "Brow", "Lashes", "_Mouth", "_Hair", "_Cap"))]
rep["warped"] = HEADOBJ
# body first (so its deltas can be transferred)
Kb = keys_of(body); B0w = world(body, Kb[0]); Nb = wnormals(body)
Dn = bumps(B0w, Nb)
B1w = F(B0w) + Dn
Dtot = B1w - B0w
newK = [local(body, F(world(body, K)) + Dn) for K in Kb]
put_keys(body, newK)
kd = KDTree(len(B0w))
for i, p in enumerate(B0w): kd.insert(Vector(p), i)
kd.balance()
def transfer(Xw):   # nearest-skin delta of the normal sculpt (not the warp, which every mesh gets exactly)
    out = np.zeros_like(Xw)
    for i, p in enumerate(Xw):
        hits = kd.find_n(Vector(p), 4); ws = 0; acc = np.zeros(3)
        for co, j, d in hits:
            w = 1.0 / (d + 1e-4); acc += Dn[j] * w; ws += w
        dmin = hits[0][2]
        out[i] = acc / ws * (1 - ss(0.006, 0.02, dmin))
    return out
for nm in HEADOBJ:
    if nm == body.name: continue
    o = M[nm]; K = keys_of(o); X0 = world(o, K[0])
    T = 0 if "_Eye_" in nm else transfer(X0)
    if "_Eye_" in nm:   # rigid eyeball: uniform scale about its own centre (keeps the eye bone pivot)
        c = X0.mean(0); put_keys(o, [local(o, c + (world(o, K_) - c) * PR["eye_s"]) for K_ in K]); continue
    put_keys(o, [local(o, F(world(o, K_)) + T) for K_ in K])
rep["sculpt_max_move_mm"] = float(np.linalg.norm(Dtot, axis=1).max() * 1000)
rep["sculpt_mean_face_move_mm"] = float(np.linalg.norm(Dtot[np.linalg.norm(Dtot, axis=1) > 1e-5], axis=1).mean() * 1000)
# landmarks after the warp
EC2 = {s: wco(M[P + "_Eye_" + s]).mean(0) for s in ("L", "R")}
rep["eye_centre_shift_mm"] = float(max(np.linalg.norm(EC2[s] - EC[s]) for s in EC) * 1000)

# ---------------------------------------------------------------- shared: scalp surface + clump builder
def bvh_world(objs):
    V = []; Fc = []; off = 0
    for o in objs:
        X = wco(o); V += [Vector(p) for p in X]; Fc += [[off + i for i in p.vertices] for p in o.data.polygons]; off += len(X)
    return BVHTree.FromPolygons(V, Fc)
hc = np.array([0.0, hy + 0.004, ez + 0.022])
def hdir(theta_deg, elev_deg):
    t = math.radians(theta_deg); e = math.radians(elev_deg)
    return np.array([math.sin(t) * math.cos(e), -math.cos(t) * math.cos(e), math.sin(e)])
def surf(tree, d, far=0.35):
    d = d / np.linalg.norm(d); o = hc + d * far
    hit = tree.ray_cast(Vector(o), Vector(-d))
    if hit[0] is None: return None
    return np.array(hit[0])
def point_at(tree, theta, ztarget):
    lo, hi = -75.0, 88.0
    for _ in range(30):
        m = (lo + hi) / 2; p = surf(tree, hdir(theta, m))
        if p is None: hi = m; continue
        if p[2] < ztarget: lo = m
        else: hi = m
    return (lo + hi) / 2
def sphdir(p):
    d = p - hc; return d / np.linalg.norm(d)
def slerp(a, b, t):
    om = math.acos(max(-1, min(1, float(a @ b))))
    if om < 1e-5: return a
    return (math.sin((1 - t) * om) * a + math.sin(t * om) * b) / math.sin(om)
def smooth1(a, k=2):
    out = a.copy()
    for i in range(len(a)):
        lo, hi = max(0, i - k), min(len(a), i + k + 1); out[i] = a[lo:hi].mean(0)
    return out

class Builder:
    def __init__(s): s.V = []; s.Fc = []; s.UV = []; s.n = 0
    def ribbon(s, path, width, thick, ncross=9, lift=0.0, groove=0.18, inset=0.0012, uoff=0.0):
        """open lens ribbon over the scalp along path (list of (point, outward normal)); width/thick per point"""
        L = len(path); base = len(s.V)
        pts = np.array([p for p, _ in path])
        for i in range(L):
            p, nrm = path[i]
            T = pts[min(i + 1, L - 1)] - pts[max(i - 1, 0)]; T /= np.linalg.norm(T)
            Nn = nrm - T * (nrm @ T); Nn /= np.linalg.norm(Nn); Bn = np.cross(T, Nn)
            for j in range(ncross):
                u = -1 + 2 * j / (ncross - 1)
                h = thick[i] * (1 - u * u) ** 0.7 * (1 - groove * (0.5 + 0.5 * math.cos(3 * math.pi * u))) - inset
                q = p + Nn * (lift + h) + Bn * (u * width[i] / 2)
                s.V.append(q); s.UV.append((uoff + (u + 1) / 2 * 0.1, i / (L - 1)))
        for i in range(L - 1):
            for j in range(ncross - 1):
                a = base + i * ncross + j
                s.Fc.append([a, a + 1, a + 1 + ncross, a + ncross])
        s.n += 1
def append_geo(o, bld, wsrc, uvsrc=None):
    """append builder geometry to mesh object o (no shape keys); skin weights + optional uv from nearest vertex of wsrc"""
    Sw = wco(wsrc); kd2 = KDTree(len(Sw))
    for i, p in enumerate(Sw): kd2.insert(Vector(p), i)
    kd2.balance()
    sw = [[(wsrc.vertex_groups[g.group].name, g.weight) for g in v.groups] for v in wsrc.data.vertices]
    suv = None
    if uvsrc is not None:
        me2 = wsrc.data; uvl = me2.uv_layers.active.data; suv = np.zeros((len(me2.vertices), 2))
        for l in me2.loops: suv[l.vertex_index] = uvl[l.index].uv
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    dl = bm.verts.layers.deform.verify(); uvl = bm.loops.layers.uv.verify()
    Vl = local(o, np.array(bld.V)); nv = []
    for i, p in enumerate(Vl):
        v = bm.verts.new(Vector(p)); nv.append(v)
        _, j, _ = kd2.find(Vector(bld.V[i]))
        for gname, w in sw[j]:
            if gname not in o.vertex_groups: o.vertex_groups.new(name=gname)
            v[dl][o.vertex_groups[gname].index] = w
    bm.verts.ensure_lookup_table()
    for f in bld.Fc:
        try:
            fc = bm.faces.new([nv[k] for k in f]); fc.smooth = True; fc.material_index = 0
            for lp, k in zip(fc.loops, f):
                if suv is not None:
                    _, j, _ = kd2.find(Vector(bld.V[k])); u0 = suv[j]
                    lp[uvl].uv = (u0[0] + (bld.UV[k][0] % 0.1) * 0.05, u0[1] + bld.UV[k][1] * 0.02)
                else:
                    lp[uvl].uv = bld.UV[k]
        except ValueError:
            pass
    bm.to_mesh(me); bm.free(); me.update()
    return len(bld.V), len(bld.Fc)
def delete_cards(o, keep_fn):
    """delete connected card islands whose centroid fails keep_fn (shape keys preserved via bmesh)"""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    X = world(o, keys_of(o)[0]); seen = set(); kill = []; kept = 0; isl = 0; comps = []
    for v in bm.verts:
        if v.index in seen: continue
        st = [v]; comp = []; seen.add(v.index)
        while st:
            u = st.pop(); comp.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen: seen.add(w.index); st.append(w)
        isl += 1; comps.append(comp)
        c = X[[u.index for u in comp]].mean(0)
        if keep_fn(c): kept += 1
        else: kill += comp
    if kept == 0 and comps:   # keep one hidden island so the node and its 38 morph targets survive export
        best = max(comps, key=lambda cc: X[[u.index for u in cc]][:, 2].mean()); ks = set(u.index for u in best)
        kill = [u for u in kill if u.index not in ks]; kept = 1
    bmesh.ops.delete(bm, geom=kill, context="VERTS")
    bm.to_mesh(me); bm.free(); me.update()
    return isl, kept

# ---------------------------------------------------------------- b: hair
if CH == "mara":
    shell = M["Mara_Hair"]; bun = M["Mara_HairBun"]
    tree = bvh_world([body, shell])
    Bu = wco(bun); bc = (Bu.min(0) + Bu.max(0)) / 2
    isl, kept = delete_cards(M["Mara_HairCards"], lambda c: np.linalg.norm(c - bc) < 0.03)
    if kept == 0:
        isl, kept = 0, 0
    rep["cards_islands"] = isl; rep["cards_kept_under_bun"] = kept
    db = sphdir(bc)
    HL = [(0, 0.046), (25, 0.045), (45, 0.038), (62, 0.026), (75, 0.016), (88, 0.016), (100, 0.022), (112, 0.012), (128, -0.012), (150, -0.045), (180, -0.058)]
    def hz_at(th):
        a = abs(th); xs = [h[0] for h in HL]; return ez + float(np.interp(a, xs, [h[1] for h in HL]))
    bld = Builder(); rng = np.random.default_rng(7)
    layers = [(0.0, 64, 0.0), (0.0018, 46, 0.012)]   # (extra lift, clump count, start offset up from hairline)
    for li, (lift, nc, up) in enumerate(layers):
        for k in range(nc):
            th = -180 + 360 * (k + 0.5 * li + rng.uniform(-0.15, 0.15)) / nc
            el = point_at(tree, th, hz_at(th) + up)
            ds = hdir(th, el)
            # end: a ring round the bun base, entered from the clump's own side
            side = ds - db * (ds @ db); side /= max(np.linalg.norm(side), 1e-6)
            de = db * 0.93 + side * 0.36; de /= np.linalg.norm(de)
            L = 20; path = []; W = []; Tk = []
            w0 = rng.uniform(0.014, 0.019) * (1.0 if abs(th) < 120 else 1.15); t0 = rng.uniform(0.0042, 0.0055)
            for i in range(L):
                t = i / (L - 1); d = slerp(ds, de, t ** 0.9)
                p = surf(tree, d)
                if p is None: p = hc + d * 0.09
                path.append([p, d]); tt = ss(0.0, 0.10, t) * (1 - 0.45 * ss(0.75, 1.0, t))
                W.append(w0 * (0.72 + 0.28 * ss(0.0, 0.12, t)) * (1 - 0.5 * ss(0.8, 1.0, t))); Tk.append(t0 * max(tt, 0.08))
            P_ = smooth1(np.array([p for p, _ in path]), 2); path = [(P_[i], path[i][1]) for i in range(L)]
            bld.ribbon(path, W, Tk, lift=0.0010 + lift, uoff=0.1 * (bld.n % 10))
    # curtain bangs (from a soft centre part, sweeping over the temples) and face-framing locks
    def guided(ctrl, off, w0, t0, n=22, taper_tip=True):
        th = np.array([c[0] for c in ctrl]); zz = np.array([c[1] for c in ctrl]); s = np.linspace(0, 1, len(ctrl))
        path = []; W = []; Tk = []
        for i in range(n):
            t = i / (n - 1); a = float(np.interp(t, s, th)); zt = ez + float(np.interp(t, s, zz))
            el = point_at(tree, a, zt); d = hdir(a, el); p = surf(tree, d)
            path.append([p + d * off, d])
            W.append(w0 * (0.8 + 0.2 * ss(0, 0.15, t)) * ((1 - 0.8 * ss(0.55, 1.0, t)) if taper_tip else 1))
            Tk.append(t0 * (0.5 + 0.5 * ss(0, 0.15, t)) * ((1 - 0.6 * ss(0.6, 1, t)) if taper_tip else 1))
        P_ = smooth1(np.array([p for p, _ in path]), 2); path = [(P_[i], path[i][1]) for i in range(n)]
        bld.ribbon(path, W, Tk, lift=0.0, uoff=0.1 * (bld.n % 10), inset=0.0006)
    for sg in (1, -1):
        guided([(sg * 4, 0.080), (sg * 20, 0.047), (sg * 38, 0.040), (sg * 55, 0.030), (sg * 70, 0.014), (sg * 84, -0.002)], 0.0034, 0.022, 0.0048)
        guided([(sg * 9, 0.074), (sg * 26, 0.052), (sg * 44, 0.044), (sg * 60, 0.032), (sg * 76, 0.012)], 0.0050, 0.015, 0.0040)
        guided([(sg * 62, 0.034), (sg * 69, 0.006), (sg * 72, -0.022), (sg * 71, -0.048), (sg * 67, -0.068)], 0.0058, 0.017, 0.0044)
        guided([(sg * 70, 0.026), (sg * 77, -0.002), (sg * 80, -0.028), (sg * 78, -0.054)], 0.0066, 0.012, 0.0036)
    nv, nf = append_geo(bun, bld, shell, None)
    rep["hair"] = {"clumps": bld.n, "verts": nv, "faces": nf, "target": "Mara_HairBun (Kajiya strand shader, UV.y along strand)"}
if CH == "jules":
    shell = M["Jules_Hair"]; cap = M["Jules_Cap"]
    tree = bvh_world([body, shell])
    Cw = wco(cap)
    def cap_rim(th):
        d = np.degrees(np.arctan2(Cw[:, 0] - hc[0], -(Cw[:, 1] - hc[1])))
        s = np.abs(((d - th + 180) % 360) - 180) < 8
        return float(Cw[s][:, 2].min()) if s.any() else ez + 0.05
    isl, kept = delete_cards(M["Jules_HairCards"], lambda c: c[2] > cap_rim(float(np.degrees(np.arctan2(c[0] - hc[0], -(c[1] - hc[1]))))) + 0.012)
    rep["cards_islands"] = isl; rep["cards_kept_under_cap"] = kept
    HL = [(60, 0.016), (68, -0.004), (78, -0.020), (86, -0.010), (93, 0.020), (110, 0.026), (120, 0.004), (135, -0.030), (155, -0.056), (180, -0.064)]
    def hz_at(th):
        a = abs(th); xs = [h[0] for h in HL]; return ez + float(np.interp(a, xs, [h[1] for h in HL]))
    # flat sculpted strips: from under the cap rim down to a tapered, staggered hairline (no scale-like tufts)
    bld = Builder(); rng = np.random.default_rng(11); ntuft = 0
    for sg in (1, -1):
        for row in (0, 1):
            th = 60.0 + row * 2.7
            while th <= 180.0 - row * 2.7:
                a0_ = sg * th; top = cap_rim(a0_) + 0.007; bot = hz_at(th) - 0.002 + row * 0.005 + rng.uniform(-0.002, 0.002)
                if top - bot < 0.008: th += 5.4; continue
                sweep = sg * (3.0 if th < 140 else 1.0)
                L = 12; path = []; W = []; Tk = []
                for i in range(L):
                    t = i / (L - 1); a = a0_ + sweep * t
                    el = point_at(tree, a, top + (bot - top) * t); d = hdir(a, el); path.append([surf(tree, d), d])
                    W.append(0.0135 * (1 - 0.75 * ss(0.55, 1.0, t))); Tk.append(0.0024 * (1 - 0.6 * ss(0.65, 1.0, t)))
                P_ = smooth1(np.array([p for p, _ in path]), 1); path = [(P_[i], path[i][1]) for i in range(L)]
                bld.ribbon(path, W, Tk, ncross=7, lift=0.0006 + 0.0007 * row, groove=0.25, inset=0.0008, uoff=0.1 * (bld.n % 10)); ntuft += 1
                th += 5.4
    nv, nf = append_geo(shell, bld, shell, uvsrc=True)
    rep["hair"] = {"tufts": ntuft, "verts": nv, "faces": nf, "target": "Jules_Hair"}
    # ------------------------------------------------------------ c: hoodie neckline: smooth the saw-tooth top edge + rib band
    hood = M["Jules_Hoodie"]; K = keys_of(hood); Xh = world(hood, K[0])
    cyn = float(Xh[(Xh[:, 2] > 1.50) & (np.abs(Xh[:, 0]) < 0.12)][:, 1].mean())
    rad = np.hypot(Xh[:, 0], Xh[:, 1] - cyn); ang = np.arctan2(Xh[:, 0], Xh[:, 1] - cyn)
    band = (Xh[:, 2] > 1.50) & (rad < 0.11)
    NB = 72; tops = []; angs = []; rads = []
    for k in range(NB):
        lo = -math.pi + 2 * math.pi * k / NB; s_ = band & (ang >= lo) & (ang < lo + 2 * math.pi / NB)
        if s_.sum() < 2: continue
        idx = np.where(s_)[0]; j = idx[np.argmax(Xh[idx, 2])]
        tops.append(Xh[j, 2]); angs.append(ang[j]); rads.append(rad[idx].max())
    tops = np.array(tops); angs = np.array(angs); rads = np.array(rads)
    Hh = 3
    def basis_(a): return np.stack([np.ones_like(a)] + [f(k * a) for k in range(1, Hh + 1) for f in (np.cos, np.sin)], -1)
    cz_ = np.linalg.lstsq(basis_(angs), tops, rcond=None)[0]; cr_ = np.linalg.lstsq(basis_(angs), rads, rcond=None)[0]
    rep["collar_top_jag_mm_before"] = float(np.abs(basis_(angs) @ cz_ - tops).max() * 1000)
    rim = basis_(ang[band]) @ cz_ - 0.0015      # smooth rim height per vertex angle
    zb = Xh[band, 2]; lo_ = rim - 0.014
    # compress everything above (rim - 14 mm) into [rim - 14 mm, rim]: the top edge becomes the smooth fitted curve
    m_ = zb > lo_; zn = zb.copy()
    top_local = np.maximum(zb, rim)
    for k_ in range(1):
        pass
    # per-vertex: map [lo_, zmax_bin] -> [lo_, rim]
    zmax = np.zeros_like(zb)
    bins = ((ang[band] + math.pi) / (2 * math.pi) * NB).astype(int) % NB
    for k in range(NB):
        s_ = bins == k
        if s_.any(): zmax[s_] = zb[s_].max()
    span = np.maximum(zmax - lo_, 1e-6)
    zn[m_] = lo_[m_] + (zb[m_] - lo_[m_]) / span[m_] * (rim[m_] - lo_[m_])
    Xh2 = Xh.copy(); Xb = Xh2[band]; Xb[:, 2] = zn; Xh2[band] = Xb
    put_keys(hood, [local(hood, Xh2)])
    # rib band: a rolled ribbed tube along the fitted rim (outer radius), covering the edge
    NS = 144; bldc = Builder(); NC = 10
    for i in range(NS):
        a = -math.pi + 2 * math.pi * i / NS; bv_ = basis_(np.array([a]))[0]
        r = float(bv_ @ cr_); zz = float(bv_ @ cz_) - 0.0035
        out = np.array([math.sin(a), math.cos(a), 0.0]); p = np.array([0.0, cyn, zz]) + out * r
        for j in range(NC):
            q = 2 * math.pi * j / NC
            bldc.V.append(p + out * (-0.0010 + 0.0040 * math.cos(q)) + np.array([0, 0, 0.0052 * math.sin(q)]))
            bldc.UV.append((j / NC * 0.1, i / NS))
    for i in range(NS):
        for j in range(NC):
            a = i * NC + j; b = i * NC + (j + 1) % NC; a2 = ((i + 1) % NS) * NC + j; b2 = ((i + 1) % NS) * NC + (j + 1) % NC
            bldc.Fc.append([a, a2, b2, b])
    nv, nf = append_geo(hood, bldc, hood, uvsrc=True)
    rep["collar"] = {"band_verts_smoothed": int(m_.sum()), "rib_verts": nv, "rib_faces": nf, "fourier_harmonics": Hh}
    # tee collar: it floated 3 cm above the hoodie, inside the jaw. Seat it as a thin band hugging the neck just above the rim
    tee = M["Jules_TeeCollar"]; Xt = wco(tee); tb = bvh_world([body])
    zc = float(Xt[:, 2].mean()); front_rim = float(basis_(np.array([math.pi]))[0] @ cz_)
    Xn = Xt.copy(); Xn[:, 2] = front_rim - 0.016 + (Xt[:, 2] - zc) * 0.55   # sits inside the hoodie neck (the rib band is the visible collar)
    for i, p in enumerate(Xn):
        out = np.array([p[0], p[1] - cyn, 0.0]); out /= max(np.linalg.norm(out), 1e-6)
        h = tb.ray_cast(Vector((0.0, cyn, p[2])) + Vector(out) * 0.2, Vector(-out))
        if h[0] is not None: Xn[i] = np.array(h[0]) + out * 0.0022
    put_keys(tee, [local(tee, Xn)])
    rep["tee_collar"] = {"moved_down_mm": float((zc - Xn[:, 2].mean()) * 1000)}


def swap_image(img, path):
    """replace a (packed) glTF image by the file at path, keeping its name so Godot extracts the same file name"""
    nm = img.name; img.name = nm + "_p3old"
    new = bpy.data.images.load(path); new.name = nm; new.colorspace_settings.name = img.colorspace_settings.name
    new.alpha_mode = img.alpha_mode; new.pack(); img.user_remap(new); return new
# ---------------------------------------------------------------- d: clean face albedo (remove mid-frequency mottling / smudges)
def gblur(A, sig):
    h, w = A.shape[:2]; fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.fftfreq(w)[None, :]
    G = np.exp(-2 * (math.pi ** 2) * (sig ** 2) * (fx * fx + fy * fy))
    if A.ndim == 2: return np.real(np.fft.ifft2(np.fft.fft2(A) * G))
    return np.stack([np.real(np.fft.ifft2(np.fft.fft2(A[..., c]) * G)) for c in range(A.shape[2])], -1)
fmat = [m for m in body.data.materials if "Face" in m.name][0]
img = None
cands = [nd.image for nd in fmat.node_tree.nodes if nd.type == "TEX_IMAGE" and nd.image is not None]
rep["face_images"] = [i.name for i in cands]
for im_ in cands:
    if "albedo" in im_.name.lower() or "basecolor" in im_.name.lower() or "base" in im_.name.lower():
        img = im_
if img is None and cands: img = cands[0]
if img is not None:
    w_, h_ = img.size; px = np.array(img.pixels[:], dtype=np.float64).reshape(h_, w_, 4)
    rgb = px[..., :3]; lum = rgb.mean(-1); mask = (lum > 0.03).astype(np.float64)
    def nblur(A, sg):
        num = gblur(A * mask[..., None], sg); den = gblur(mask, sg)[..., None]; return num / np.maximum(den, 1e-4)
    b_fine = nblur(rgb, 4.0 * w_ / 2048); b_broad = nblur(rgb, 56.0 * w_ / 2048)
    ratio = np.clip(b_fine / np.maximum(b_broad, 1e-4), 0.5, 2.0)
    k = 0.85
    out = rgb / ratio ** k
    out = rgb * (1 - mask[..., None]) + out * mask[..., None]
    rep["albedo_mottle_rms_before"] = float(np.sqrt(((np.log(ratio)) ** 2)[mask > 0].mean()))
    px[..., :3] = np.clip(out, 0, 1)
    os.makedirs(os.path.join(os.path.dirname(DST), "tex_" + CH), exist_ok=True)
    pth = os.path.join(os.path.dirname(DST), "tex_" + CH, img.name + ".png")   # keeps the image name -> same extracted file name in Godot
    tmp = bpy.data.images.new("p4_tmp_clean", w_, h_, alpha=True); tmp.pixels[:] = px.ravel().astype(np.float32)
    tmp.filepath_raw = pth; tmp.file_format = "PNG"; tmp.save(); bpy.data.images.remove(tmp)
    img = swap_image(img, pth)
    rep["albedo_clean"] = {"image": img.name, "size": [w_, h_], "k": k, "saved": pth}
# ---------------------------------------------------------------- e: Jules's brow card: one clean, defined brow shape (its painted alpha read as speckle)
if CH == "jules":
    bimg = [im for im in bpy.data.images if "brow" in im.name.lower() and "strand" not in im.name.lower()]
    import shutil
    CLEAN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "jules_brow_clean.png")   # made by brow_clean_p4.py
    for im in bimg:
        os.makedirs(os.path.join(os.path.dirname(DST), "tex_" + CH), exist_ok=True)
        tgt = os.path.join(os.path.dirname(DST), "tex_" + CH, im.name + ".png"); shutil.copy(CLEAN, tgt)
        swap_image(im, tgt)
        rep["brow_clean"] = {"image": im.name, "from": CLEAN}
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.export_scene.gltf(filepath=DST, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS",
                          export_morph=True, export_morph_normal=True, export_skins=True,
                          export_vertex_color="ACTIVE", export_image_format="AUTO", export_yup=True)
rep["export"] = "OK"; json.dump(rep, open(REP, "w"), indent=1, default=float); print("EXPORTED", DST)
