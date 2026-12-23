"""Dec 16 pass 3 (Graphy 2). pass-2 glb -> pass-3 glb. Rig, bone names, shape-key names, clip names, materials unchanged.
usage: blender -b --python fix_p3.py -- <src.glb> <dst.glb> <char> <outdir_for_bakes> <report.json>
 a rims   : Taubin-smooth every open garment rim (collars, hoodie neck, cap edge, cuffs) -> no saw-tooth edges
 b float  : accessories that hover over their host (Jules cap button) are seated onto the host surface
 c bun    : Mara_HairBun rebuilt as a smooth coiled bun (spiral strand ridges, ~2.3k verts) + bun-area hair cards
            that stair-stepped are trimmed (the solid coil now carries the silhouette)
 d bake   : the face UV island's rest-pose position + normal maps (1024^2) and face landmarks for the
            painted face-detail bake (bake_face_p3.py)"""
import bpy, sys, json, math, bmesh
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, CH, OUT, REP = argv[:5]
P = CH.capitalize(); rep = {"char": CH}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
M = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig}

def basis_co(o):
    me = o.data; n = len(me.vertices); a = np.empty(n * 3, np.float32)
    if me.shape_keys: me.shape_keys.key_blocks[0].data.foreach_get("co", a)
    else: me.vertices.foreach_get("co", a)
    return a.reshape(n, 3)
def set_all(o, X):
    me = o.data; X = X.astype(np.float32)
    if me.shape_keys:
        B = basis_co(o); D = X - B
        for kb in me.shape_keys.key_blocks:
            a = np.empty(len(me.vertices) * 3, np.float32); kb.data.foreach_get("co", a)
            kb.data.foreach_set("co", (a.reshape(-1, 3) + D).ravel())
    me.vertices.foreach_set("co", X.ravel()); me.update()
def world(o, X):
    mw = np.array(o.matrix_world); return X @ mw[:3, :3].T + mw[:3, 3]
def local(o, X):
    mi = np.array(o.matrix_world.inverted()); return X @ mi[:3, :3].T + mi[:3, 3]

def tree_of(o):
    X = world(o, basis_co(o)); return BVHTree.FromPolygons([Vector(x) for x in X], [list(p.vertices) for p in o.data.polygons])
# ------------------------------------------------------------------ a: rim smoothing
RIMS = ("Hoodie", "HoodRoll", "Cap", "Top", "TeeCollar", "Vest", "Apron")
OUTER = {"Top": ("Apron", "Vest")}   # pass-2 trimmed under-layers: their hidden hole rims are left alone
MAXMOVE = 0.005
rep["rims"] = {}
for nm, o in M.items():
    k = nm.split("_", 1)[1]
    if k not in RIMS or len(o.data.vertices) < 60: continue
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    bnb = {}
    for e in bm.edges:
        if e.is_boundary:
            a, b = e.verts[0].index, e.verts[1].index; bnb.setdefault(a, []).append(b); bnb.setdefault(b, []).append(a)
    ring = {}
    for vi in bnb:
        for e in bm.verts[vi].link_edges:
            w = e.other_vert(bm.verts[vi]).index
            if w not in bnb: ring.setdefault(w, []).append(vi)
    bm.free()
    if not bnb: rep["rims"][nm] = 0; continue
    X = basis_co(o).astype(np.float64); X0 = X.copy(); Xw = world(o, X0)
    # loops = connected boundary components; skip loops hidden under an outer garment
    comp = {}; cid = 0
    for s in bnb:
        if s in comp: continue
        st = [s]; comp[s] = cid
        while st:
            u = st.pop()
            for w in bnb[u]:
                if w not in comp: comp[w] = cid; st.append(w)
        cid += 1
    skip = set()
    outs = [M[n] for n in M if n.split("_", 1)[1] in OUTER.get(k, ())]
    if outs:
        trees = [tree_of(oo) for oo in outs]
        for ci in range(cid):
            vs = [v for v in comp if comp[v] == ci]
            near = sum(1 for v in vs if any((t.find_nearest(Vector(Xw[v]), 0.025)[0] is not None) for t in trees))
            if near >= 0.8 * len(vs): skip.add(ci)
    # neck/collar loops (around the neck bone, small) get a stronger pass: that's where the camera looks
    nb_z = (rig.matrix_world @ rig.data.bones["neck_01"].head_local).z
    neckloop = set()
    for ci in range(cid):
        if ci in skip: continue
        vs = [v for v in comp if comp[v] == ci]; Q = Xw[vs]
        if Q[:, 2].mean() > nb_z - 0.07 and np.ptp(Q[:, 0]) < 0.30: neckloop.add(ci)
    ids = np.array(sorted(v for v in bnb if comp[v] not in skip))
    if len(ids) == 0: rep["rims"][nm] = "all hidden"; continue
    idset = set(ids.tolist())
    nbs = [[w for w in bnb[i] if w in idset] or [i] for i in ids]
    def lap(X):
        return np.array([X[n].mean(0) for n in nbs]) - X[ids]
    jag0 = float(np.linalg.norm(lap(X), axis=1).mean())
    isneck = np.array([comp[i] in neckloop for i in ids])
    for it in range(40):
        w = np.where(isneck, 1.0, 1.0 if it < 12 else 0.0)[:, None]
        X[ids] += 0.55 * w * lap(X)
        X[ids] -= 0.58 * w * lap(X)
    D = X - X0
    mm = np.full(len(X), MAXMOVE); mm[ids[isneck]] = 0.009
    L = np.linalg.norm(D, axis=1); D = D * np.minimum(1.0, mm / np.maximum(L, 1e-9))[:, None]
    X = X0 + D
    for w, bs in ring.items():
        bs2 = [b_ for b_ in bs if b_ in idset]
        if bs2: X[w] += 0.5 * D[bs2].mean(0)
    jag1 = float(np.linalg.norm(lap(X), axis=1).mean())
    set_all(o, X)
    rep["rims"][nm] = {"loops": cid, "hidden_loops_skipped": len(skip), "rim_verts": len(ids), "neck_loops": len(neckloop), "lap_mm_before": round(jag0 * 1000, 3), "lap_mm_after": round(jag1 * 1000, 3), "max_move_mm": round(float(np.abs(D).max()) * 1000, 2)}
print("RIMS", json.dumps(rep["rims"]))

# ------------------------------------------------------------------ b: floating accessories
rep["float"] = {}
for acc, host in [("CapButton", "Cap"), ("CapPin", "Cap"), ("CapBraid", "Cap")]:
    a = M.get(P + "_" + acc); h = M.get(P + "_" + host)
    if not a or not h: continue
    t = tree_of(h); X = world(a, basis_co(a))
    gaps = [ (Vector(x) - t.find_nearest(Vector(x))[0]).length for x in X ]
    g = min(gaps)
    move = 0.0
    if acc == "CapButton":
        c = X.mean(0); zmin = X[:, 2].min()
        hit = t.ray_cast(Vector((c[0], c[1], zmin + 0.03)), Vector((0, 0, -1)))
        if hit[0] is not None:
            move = hit[0].z - zmin - 0.0012
            X[:, 2] += move; set_all(a, local(a, X))
    rep["float"][acc] = {"min_gap_mm": round(float(g) * 1000, 2), "moved_mm": round(float(move) * 1000, 2)}
print("FLOAT", rep["float"])

# ------------------------------------------------------------------ c: Mara bun
if CH == "mara":
    old = M["Mara_HairBun"]; Xo = world(old, basis_co(old))
    lo, hi = Xo.min(0), Xo.max(0); c = (lo + hi) / 2; R = (hi - lo) / 2
    hb = rig.data.bones["head"]; hc = np.array(rig.matrix_world @ ((hb.head_local + hb.tail_local) / 2))
    ax = c - hc; ax /= np.linalg.norm(ax)
    t1 = np.cross(ax, [1, 0, 0]); t1 /= np.linalg.norm(t1); t2 = np.cross(ax, t1)
    rad = float(R.mean()) * 1.04
    NU, NV = 64, 36; TW = 1.6   # azimuth segs, polar rings, coil twist (turns from pole to base)
    V = []; UVs = []
    for j in range(NV + 1):
        th = math.pi * j / NV
        for i in range(NU):
            ph = 2 * math.pi * i / NU
            ridge = math.sin(9 * ph + 2 * math.pi * TW * 9 * th / math.pi) * math.sin(th) ** 0.7
            fl = 1.0 - 0.16 * math.cos(th) ** 6 if th < math.pi / 2 else 1.0 - 0.10 * abs(math.cos(th)) ** 3
            r = rad * fl * (1 + 0.035 * ridge)
            d = math.cos(th) * ax + math.sin(th) * (math.cos(ph) * t1 + math.sin(ph) * t2)
            # the base side squashes into the head (hidden under the tie)
            if th > 0.62 * math.pi: d = d - ax * 0.25 * (th / math.pi - 0.62) / 0.38
            V.append(c + r * d)
            UVs.append(((ph / (2 * math.pi) + TW * th / math.pi) * 3.0, th / math.pi))
    bm = bmesh.new(); bv = [bm.verts.new(Vector(local(old, np.array([v]))[0])) for v in V]
    faces = []
    for j in range(NV):
        for i in range(NU):
            a_ = j * NU + i; b_ = j * NU + (i + 1) % NU; c_ = (j + 1) * NU + (i + 1) % NU; d_ = (j + 1) * NU + i
            f = bm.faces.new((bv[a_], bv[d_], bv[c_], bv[b_])); f.smooth = True; faces.append((f, (a_, d_, c_, b_)))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f, idx in faces:
        if not f.is_valid: continue
        for l, k in zip(f.loops, idx):
            u, v = UVs[k]
            if (idx.index(k) in (2, 3)) or True: l[uvl].uv = (u, v)
    # seam fix: faces crossing u wrap get +3
    for f, idx in faces:
        if not f.is_valid: continue
        us = [l[uvl].uv.x for l in f.loops]
        if max(us) - min(us) > 1.5:
            for l in f.loops:
                if l[uvl].uv.x < min(us) + 1.5: l[uvl].uv.x += 3.0
    me = old.data
    old_weights = []
    for v in me.vertices: old_weights.append([(old.vertex_groups[g.group].name, g.weight) for g in v.groups])
    for ul in list(me.uv_layers): pass
    bm.to_mesh(me); bm.free()
    if len(me.uv_layers) > 1:
        keep = me.uv_layers["UVMap"]; me.uv_layers.active = keep
    me.update()
    Xn = world(old, basis_co(old))
    for vi, x in enumerate(Xn):
        k = int(np.argmin(np.linalg.norm(Xo - x, axis=1)))
        for gname, w in old_weights[k]: old.vertex_groups[gname].add([vi], w, "REPLACE")
    for p in me.polygons: p.use_smooth = True
    rep["bun"] = {"old_verts": len(Xo), "new_verts": len(me.vertices), "center": c.round(4).tolist(), "radius_mm": round(rad * 1000, 1),
                  "material": [m.name for m in me.materials], "tex": [n.image.name for m in me.materials if m and m.use_nodes for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]}
    # trim the stair-stepped bun cards: hair-card faces fully inside the bun's outer half
    hcard = M["Mara_HairCards"]; Xh = world(hcard, basis_co(hcard))
    rel = Xh - c; dist = np.linalg.norm(rel, axis=1) / rad; along = rel @ ax / rad
    inside = (dist < 1.45) & (along > -0.45)
    bm = bmesh.new(); bm.from_mesh(hcard.data); bm.verts.ensure_lookup_table()
    kill = [f for f in bm.faces if all(inside[v.index] for v in f.verts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(hcard.data); bm.free(); hcard.data.update()
    rep["bun"]["cards_faces_trimmed"] = len(kill); rep["bun"]["cards_verts_after"] = len(hcard.data.vertices)
    print("BUN", rep["bun"])

# ------------------------------------------------------------------ d: face position-map bake + landmarks
body = M[P + "_Body"]; me = body.data
fi = [i for i, m in enumerate(me.materials) if m and "Face" in m.name][0]
Xb = world(body, basis_co(body)).astype(np.float32)
Nb = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", Nb); Nb = Nb.reshape(-1, 3) @ np.array(body.matrix_world)[:3, :3].T
me.calc_loop_triangles(); uv = me.uv_layers.active.data
RES = 1024
PM = np.zeros((RES, RES, 3), np.float32); NM = np.zeros((RES, RES, 3), np.float32); MK = np.zeros((RES, RES), np.uint8)
ntri = 0
for t in me.loop_triangles:
    if t.material_index != fi: continue
    ntri += 1
    q = np.array([[uv[l].uv.x * RES - 0.5, (1 - uv[l].uv.y) * RES - 0.5] for l in t.loops])
    x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int)
    x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, RES - 1), min(y1, RES - 1)
    if x1 < x0 or y1 < y0: continue
    gx, gy = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
    A, B, C = q; den = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
    if abs(den) < 1e-12: continue
    w0 = ((B[1] - C[1]) * (gx - C[0]) + (C[0] - B[0]) * (gy - C[1])) / den
    w1 = ((C[1] - A[1]) * (gx - C[0]) + (A[0] - C[0]) * (gy - C[1])) / den
    w2 = 1 - w0 - w1
    ins = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
    if not ins.any(): continue
    vs = list(t.vertices)
    p = w0[..., None] * Xb[vs[0]] + w1[..., None] * Xb[vs[1]] + w2[..., None] * Xb[vs[2]]
    n = w0[..., None] * Nb[vs[0]] + w1[..., None] * Nb[vs[1]] + w2[..., None] * Nb[vs[2]]
    yy, xx = gy[ins], gx[ins]
    PM[yy, xx] = p[ins]; NM[yy, xx] = n[ins]; MK[yy, xx] = 1
el = M[P + "_Eye_L"]; er = M[P + "_Eye_R"]; mo = M[P + "_Mouth"]
eL = world(el, basis_co(el)).mean(0); eR = world(er, basis_co(er)).mean(0); Xm = world(mo, basis_co(mo))
fv = np.unique(np.array([v for p in me.polygons if p.material_index == fi for v in p.vertices]))
F = Xb[fv]
mid = (eL + eR) / 2
cand = F[(np.abs(F[:, 0]) < 0.006) & (F[:, 2] < mid[2] - 0.01) & (F[:, 2] > Xm[:, 2].max() - 0.005)]
nose = cand[np.argmin(cand[:, 1])] if len(cand) else mid + np.array([0, -0.03, -0.035])
mouth_c = np.array([0.0, Xm[:, 1].min(), (Xm[:, 2].min() + Xm[:, 2].max()) / 2])
lipf = F[(np.abs(F[:, 0]) < 0.004) & (np.abs(F[:, 2] - mouth_c[2]) < 0.02)]
mouth_front = lipf[np.argmin(lipf[:, 1])] if len(lipf) else mouth_c
chin = F[(np.abs(F[:, 0]) < 0.006)]; chin = chin[chin[:, 2] < mouth_c[2] - 0.02]; chin = chin[np.argmin(chin[:, 1])] if len(chin) else mouth_c
LM = {"eye_l": eL.tolist(), "eye_r": eR.tolist(), "nose_tip": nose.tolist(), "mouth": mouth_c.tolist(), "mouth_front": mouth_front.tolist(), "chin": chin.tolist(),
      "mouth_halfwidth": float(np.abs(Xm[:, 0]).max()), "face_tris": ntri}
np.save(OUT + "/%s_pos.npy" % CH, PM); np.save(OUT + "/%s_nrm.npy" % CH, NM); np.save(OUT + "/%s_msk.npy" % CH, MK)
json.dump(LM, open(OUT + "/%s_landmarks.json" % CH, "w"), indent=1)
rep["landmarks"] = LM; print("LANDMARKS", json.dumps(LM))

bad = [i.name for i in bpy.data.images if i.size[0] <= 4 or (not i.has_data and not i.packed_file)]
if bad: print("MISSING_TEX", bad); sys.exit(1)
bpy.ops.export_scene.gltf(filepath=DST, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS",
                          export_morph=True, export_morph_normal=True, export_skins=True,
                          export_vertex_color="ACTIVE", export_image_format="AUTO", export_yup=True)
rep["export"] = "OK"; json.dump(rep, open(REP, "w"), indent=1); print("EXPORTED", DST)
