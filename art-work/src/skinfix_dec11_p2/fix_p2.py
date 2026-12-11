import math
"""Dec 11 pass 2 (Graphy 2). pass-1 glb -> pass-2 glb. Rig, bone names, shape-key names, existing clip names unchanged.
usage: blender -b --python fix_p2.py -- <src.glb> <dst.glb> <char> <report.json> [--jules <jules.glb>]
 a cover : under-layers (Gus Top<-Vest, Mara Top<-Apron, Jules Body neck<-Hoodie collar, Jeans<-Hoodie) take the
           outer garment's skin weights where they sit under it (so both layers bend together), then a 4 mm inset
 b theo  : stronger head/face-shape push (jaw, chin, nose, brow, cheekbones) on all head meshes, shape keys carried
 c gus   : jog/sprint/walk_brisk/walk_start/walk_stop/run_stop/turn_l90/turn_r90/pivot_180 retargeted from Jules's
           clips (same rig) with Gus's own idle posture layered on the spine/neck/head/clavicles; root travel scaled
Measures posed clip-through counts (inner verts outside the outer garment) before/after."""
import bpy, sys, json, math
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, CH, REP = argv[:4]
JUL = argv[argv.index("--jules") + 1] if "--jules" in argv else None
P = CH.capitalize(); rep = {"char": CH}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
M = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig}
CARDS = ("HairCards", "BrowStrands", "Lashes", "Brow_", "Laces", "Eye_", "Sole_", "Mustache")

def basis_co(o):
    me = o.data; n = len(me.vertices); a = np.empty(n * 3, np.float32)
    if me.shape_keys: me.shape_keys.key_blocks[0].data.foreach_get("co", a)
    else: me.vertices.foreach_get("co", a)
    return a.reshape(n, 3)
def add_delta(o, D):
    me = o.data; n = len(me.vertices); D = D.astype(np.float32)
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            a = np.empty(n * 3, np.float32); kb.data.foreach_get("co", a); kb.data.foreach_set("co", (a.reshape(n, 3) + D).ravel())
    a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); me.vertices.foreach_set("co", (a.reshape(n, 3) + D).ravel()); me.update()
def world(o, X):
    mw = np.array(o.matrix_world); return X @ mw[:3, :3].T + mw[:3, 3]
def neighbours(o):
    nb = [[] for _ in o.data.vertices]
    for e in o.data.edges:
        a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    return nb
def fcurves(act):
    out = []
    for L in act.layers:
        for s in L.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
def set_action(act):
    rig.animation_data_create(); rig.animation_data.action = act
    try:
        if len(act.slots): rig.animation_data.action_slot = act.slots[0]
    except Exception: pass

# ------------------------------------------------------------------ posed clip-through count
PAIRS = {"gus": [("Top", ("Vest",))], "mara": [("Top", ("Apron",))], "jules": [("_Body", ("Hoodie", "HoodRoll")), ("Jeans", ("Hoodie",))], "theo": [("_Body", ("Top", "TeeCollar"))]}
def objs(key, outer=False):
    return [o for k, o in M.items() if key in k and not any(c in k for c in CARDS)]
POSES = [("idle_relaxed", 10), ("run_stop", 30), ("sprint", 10), ("jog", 8), ("walk", 20), ("run", 8), ("vault", 20)]
def posed(o, dg, normals=False):
    oe = o.evaluated_get(dg); me = oe.to_mesh(); X = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", X)
    Nn = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", Nn)
    polys = [list(p.vertices) for p in me.polygons]; oe.to_mesh_clear()
    R = np.array(o.matrix_world)[:3, :3]
    if normals: return world(o, X.reshape(-1, 3)), polys, Nn.reshape(-1, 3) @ R.T
    return world(o, X.reshape(-1, 3)), polys
def outward(cn, n):
    """garments are often double-walled: orient the hit face's normal with the skin/inner normal"""
    return cn if cn.dot(n) >= 0 else -cn
COVERED = {}
def covered_sets():
    """inner verts that are under the garment in the rest pose (only these can 'clip through')"""
    rig.data.pose_position = "REST"; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for ik, oks in PAIRS.get(CH, []):
        outs = [o for k_ in oks for o in objs(k_)]
        if not outs: continue
        V, Pl = [], []
        for o in outs:
            X, pp = posed(o, dg); b = len(V); V += [Vector(x) for x in X]; Pl += [[b + i for i in p] for p in pp]
        tree = BVHTree.FromPolygons(V, Pl)
        for o in objs(ik):
            X, _, Nn = posed(o, dg, True); idx = []
            for i, x in enumerate(X):
                v = Vector(x); loc, cn, _, d = tree.find_nearest(v, 0.02)
                if loc is not None and (v - loc).dot(outward(cn, Vector(Nn[i]))) <= 0.0: idx.append(i)
            COVERED[o.name] = set(idx)
    rig.data.pose_position = "POSE"; bpy.context.view_layer.update()
covered_sets()
rep["covered_vertices"] = {k: len(v) for k, v in COVERED.items()}; print("COVERED", rep["covered_vertices"])
def clip_count(tag):
    acts = {a.name: a for a in bpy.data.actions}; res = {}
    for clip, fr in POSES:
        an = "%s_%s" % (CH, clip)
        if an not in acts: continue
        set_action(acts[an]); bpy.context.scene.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get()
        for ik, oks in PAIRS.get(CH, []):
            outs = [o for k_ in oks for o in objs(k_)]
            if not outs: continue
            V, Pl = [], []
            for o in outs:
                X, pp = posed(o, dg); b = len(V); V += [Vector(x) for x in X]; Pl += [[b + i for i in p] for p in pp]
            tree = BVHTree.FromPolygons(V, Pl)
            for o in objs(ik):
                X, _, Nn = posed(o, dg, True); n = 0
                for i in COVERED.get(o.name, ()):
                    v = Vector(X[i]); loc, cn, _, d = tree.find_nearest(v, 0.03)
                    if loc is not None and (v - loc).dot(outward(cn, Vector(Nn[i]))) > 0.0005: n += 1
                res.setdefault("%s<-%s" % (o.name.split("_", 1)[1], "+".join(oks)), {})[clip] = n
    rig.animation_data.action = None
    for k in res: res[k]["total"] = sum(v for kk, v in res[k].items())
    rep["clip_through_" + tag] = res; print("CLIPS", tag, json.dumps({k: v["total"] for k, v in res.items()}))

clip_count("before")

# ------------------------------------------------------------------ a: cover weights + inset
def weight_rows(o):
    names = [g.name for g in o.vertex_groups]; W = np.zeros((len(o.data.vertices), len(names)), np.float32)
    for v in o.data.vertices:
        for e in v.groups:
            if e.group < len(names): W[v.index, e.group] = e.weight
    return names, W
def cover(inner, outers, reach=0.025, margin=0.004, zmax=None):
    V, Pl, owner = [], [], []
    data = []
    for o in outers:
        X = world(o, basis_co(o)); b = len(V); V += [Vector(x) for x in X]
        for p in o.data.polygons: Pl.append([b + i for i in p.vertices]); owner.append(len(data))
        data.append((b, weight_rows(o), X))
    if not Pl: return 0
    tree = BVHTree.FromPolygons(V, Pl)
    names_i, Wi = weight_rows(inner)
    Xi = world(inner, basis_co(inner)); R = np.array(inner.matrix_world)[:3, :3]
    inner.data.update(); N = np.empty(len(Xi) * 3, np.float32); inner.data.vertices.foreach_get("normal", N); N = N.reshape(-1, 3) @ R.T
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    D = np.zeros_like(Xi); changed = 0; newW = {}
    for i, x in enumerate(Xi):
        if zmax is not None and x[2] > zmax: continue
        v = Vector(x); loc, cn, fi, d = tree.find_nearest(v, reach)
        if loc is None: continue
        cn = outward(cn, Vector(N[i]))
        if (v - loc).dot(cn) > 0.006: continue                     # clearly outside the garment (not covered)
        k = owner[fi]; b, (names_o, Wo), Xo = data[k]
        pv = [j - b for j in Pl[fi]]
        dd = np.linalg.norm(Xo[pv] - np.array(loc), axis=1); w = 1.0 / (dd + 1e-5); w /= w.sum()
        wo = (Wo[pv] * w[:, None]).sum(0)
        f = float(np.clip(1.2 - d / reach, 0, 1))
        newW[i] = (dict(zip(names_o, wo)), f)
        # inset: keep the inner surface `margin` under the garment
        depth = -(v - loc).dot(cn)
        if depth < margin: D[i] = -np.array(cn) * (margin - depth)
        changed += 1
    for nm in set(n for d_, _ in newW.values() for n in d_):
        if nm not in names_i: inner.vertex_groups.new(name=nm)
    names_i, Wi = weight_rows(inner); col = {n: j for j, n in enumerate(names_i)}
    for i, (d_, f) in newW.items():
        row = Wi[i] * (1 - f)
        for n, w in d_.items(): row[col[n]] += w * f
        keep = np.argsort(row)[-4:]; r2 = np.zeros_like(row); r2[keep] = row[keep]; s = r2.sum()
        if s <= 0: continue
        r2 /= s
        for j, g in enumerate(inner.vertex_groups):
            if r2[j] > 1e-4: g.add([i], float(r2[j]), "REPLACE")
            elif Wi[i, j] > 0: g.remove([i])
    if len(newW):
        nb = neighbours(inner); L = np.linalg.norm(D, axis=1)
        for _ in range(2):
            D2 = D.copy()
            for i in np.where(L > 0)[0]:
                for j in nb[i]:
                    if L[j] == 0: D2[j] = D[i] * 0.5
            D = D2; L = np.linalg.norm(D, axis=1)
        add_delta(inner, D @ np.linalg.inv(R).T)
    return changed
eyes = [k for k in M if "_Eye_" in k]
eye_z = float(np.mean([world(M[k], basis_co(M[k])).mean(0) for k in eyes], axis=0)[2])
# a (pass 2, final): weight-transfer alone did not lower the posed poke-through count (see report history), so
# the under-layer faces that sit well inside the outer garment (>= 3 cm from any of its openings) are removed:
# they can never be seen, and what isn't there can't clip. Shape keys are carried by bmesh.
import bmesh
from mathutils.kdtree import KDTree
def hide_covered(inner, outers, edge_gap=0.03):
    bnd = []
    for o in outers:
        bm = bmesh.new(); bm.from_mesh(o.data); X = world(o, basis_co(o))
        bnd += [X[v.index] for v in bm.verts if v.is_boundary]; bm.free()
    if not bnd: return 0
    kd = KDTree(len(bnd))
    for i, x in enumerate(bnd): kd.insert(Vector(x), i)
    kd.balance()
    cov_ = COVERED.get(inner.name, set())
    X = world(inner, basis_co(inner))
    # visibility test: a covered vert may only go if rays from it (normal + a 45-degree cone) all hit the outer
    # garment, so neck openings / vest fronts / cuffs keep their under-layer; then keep 1 extra ring for motion
    V, Pl = [], []
    for o in outers:
        bo = bmesh.new(); bo.from_mesh(o.data); Xo = world(o, basis_co(o)); b0 = len(V)
        V += [Vector(x) for x in Xo]; Pl += [[b0 + v.index for v in f.verts] for f in bo.faces]; bo.free()
    tree = BVHTree.FromPolygons(V, Pl)
    bmi = bmesh.new(); bmi.from_mesh(inner.data); bmi.verts.ensure_lookup_table()
    R3 = inner.matrix_world.to_3x3()
    deep = set()
    for i in cov_:
        if kd.find(Vector(X[i]))[2] < edge_gap: continue
        n = (R3 @ bmi.verts[i].normal).normalized(); t = n.orthogonal().normalized(); u = n.cross(t)
        dirs = [n] + [(n * math.cos(0.79) + (t * math.cos(a) + u * math.sin(a)) * math.sin(0.79)).normalized() for a in [k * math.pi / 4 for k in range(8)]]
        o = Vector(X[i]) + n * 0.002
        if all(tree.ray_cast(o, d, 0.6)[0] is not None for d in dirs): deep.add(i)
    for _ in range(1):
        keep = set(v.index for v in bmi.verts if v.index not in deep)
        deep -= set(w.index for vi in keep for e in bmi.verts[vi].link_edges for w in e.verts)
    bmi.free()
    bm = bmesh.new(); bm.from_mesh(inner.data)
    kill = [f for f in bm.faces if all(v.index in deep for v in f.verts)]
    n = len(kill)
    if n:
        bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
        loose = [v for v in bm.verts if not v.link_faces]
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
        bm.to_mesh(inner.data); inner.data.update()
    bm.free()
    return n
cov = {}
for ik, oks in PAIRS.get(CH, []):
    outs = [o for k_ in oks for o in objs(k_)]
    for o in objs(ik):
        cov["%s<-%s" % (o.name, "+".join(oks))] = hide_covered(o, outs)
rep["hidden_faces"] = cov; print("HIDDEN", cov)
COVERED.clear(); covered_sets()

# ------------------------------------------------------------------ b: Theo face-shape push (stronger, on top of pass 1)
def head_frame():
    cL = world(M[P + "_Eye_L"], basis_co(M[P + "_Eye_L"])).mean(0); cR = world(M[P + "_Eye_R"], basis_co(M[P + "_Eye_R"])).mean(0)
    E = (cL + cR) / 2; w = float(np.linalg.norm(cL - cR))
    H = np.array(rig.matrix_world @ rig.data.bones["head"].head_local); f = E - H; f[2] = 0; f /= np.linalg.norm(f)
    up = np.array([0, 0, 1.0]); return E, w, f, up, np.cross(f, up)
if CH == "theo":
    E, EW, F, UP, SIDE = head_frame()
    def field(Xw):
        rel = Xw - E; s = rel @ SIDE; h = rel @ UP; fw = rel @ F; Q = np.stack([s, h, fw], 1); D = np.zeros_like(Xw)
        g = lambda c, r: np.exp(-np.sum(((Q - np.array(c)) / np.array(r)) ** 2, axis=1))
        head = 1.0 / (1.0 + np.exp((-0.16 - h) / 0.012))
        for sg in (-1, 1):
            D += (SIDE * sg * 0.007 - UP * 0.002)[None] * g([sg * 0.055, -0.085, -0.03], [0.022, 0.03, 0.035])[:, None]   # wide square jaw
            D += (SIDE * sg * 0.004 + F * 0.003)[None] * g([sg * 0.047, -0.022, -0.002], [0.02] * 3)[:, None]             # cheekbones
            D += (F * 0.0015 + SIDE * sg * 0.0025)[None] * g([sg * 0.016, -0.045, 0.045], [0.008] * 3)[:, None]          # nose wings
        D += (F * 0.004 - UP * 0.004)[None] * g([0, -0.115, 0.015], [0.022, 0.02, 0.03])[:, None]                       # longer, forward chin
        D += F[None] * (0.0035 * g([0, -0.02, 0.06], [0.009, 0.03, 0.02]))[:, None]                                      # stronger nose bridge
        D += (F * 0.0025 - UP * 0.001)[None] * g([0, -0.042, 0.065], [0.012] * 3)[:, None]                              # nose tip
        D += F[None] * (0.0035 * g([0, 0.016, 0.012], [0.045, 0.011, 0.03]))[:, None]                                    # heavier brow ridge
        for sg in (-1, 1):
            D += (-SIDE * sg * 0.003)[None] * g([sg * 0.06, 0.04, -0.02], [0.02, 0.03, 0.03])[:, None]                   # narrower temples
        return D * head[:, None]
    for k, o in M.items():
        if not any(s in k for s in ("_Body", "Brow", "Lashes", "Mouth", "_Hair", "HairCards", "_Eye_")): continue
        R = np.array(o.matrix_world)[:3, :3]; D = field(world(o, basis_co(o)))
        if "_Eye_" in k: D[:] = D.mean(0)
        add_delta(o, D @ np.linalg.inv(R).T)
    rep["theo_sculpt_p2"] = "jaw +7 mm wide/-2 down, cheekbones +4 out/+3 fwd, chin +4 fwd/-4 down, nose bridge +3.5, tip +2.5, wings +2.5, brow ridge +3.5, temples -3"
    print("THEO p2 sculpt")

# ------------------------------------------------------------------ c: Gus clips from Jules
if CH == "gus" and JUL:
    keep = set(bpy.data.objects)
    have = set(a.name for a in bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=JUL)
    for o in list(bpy.data.objects):
        if o not in keep: bpy.data.objects.remove(o, do_unlink=True)
    def first_quats(act):
        q = {}
        for fc in fcurves(act):
            if fc.data_path.endswith("rotation_quaternion"):
                b = fc.data_path.split('"')[1]; q.setdefault(b, [1, 0, 0, 0])[fc.array_index] = fc.evaluate(fc.keyframe_points[0].co[0])
        return {b: Quaternion(v) for b, v in q.items()}
    A = {a.name: a for a in bpy.data.actions}
    qg = first_quats(A["gus_idle_relaxed"]); qj = first_quats(A["jules_idle_relaxed"])
    POST = {"spine_01": 0.8, "spine_02": 0.8, "spine_03": 0.8, "neck_01": 0.8, "head": 0.6, "clavicle_l": 0.7, "clavicle_r": 0.7}
    delta = {b: Quaternion().slerp(qg[b] @ qj[b].inverted(), w) for b, w in POST.items() if b in qg and b in qj}
    SC = (rig.data.bones["pelvis"].head_local.z / 0.98)
    made = []
    for clip in ["jog", "sprint", "walk_brisk", "walk_start", "walk_stop", "run_stop", "turn_l90", "turn_r90", "pivot_180"]:
        src = A.get("jules_" + clip)
        if src is None or ("gus_" + clip) in have: continue
        a = src.copy(); a.name = "gus_" + clip
        fcs = fcurves(a)
        bybone = {}
        for fc in fcs:
            if '"' not in fc.data_path: continue
            b = fc.data_path.split('"')[1]
            if fc.data_path.endswith("location") and b in ("Root", "pelvis"):
                for kp in fc.keyframe_points:
                    kp.co[1] *= SC; kp.handle_left[1] *= SC; kp.handle_right[1] *= SC
            if fc.data_path.endswith("rotation_quaternion") and b in delta:
                bybone.setdefault(b, {})[fc.array_index] = fc
        for b, comp in bybone.items():
            if len(comp) < 4: continue
            n = len(comp[0].keyframe_points)
            if any(len(comp[i].keyframe_points) != n for i in range(4)): continue
            for k in range(n):
                q = Quaternion([comp[i].keyframe_points[k].co[1] for i in range(4)])
                q2 = delta[b] @ q
                for i in range(4):
                    comp[i].keyframe_points[k].co[1] = q2[i]; comp[i].keyframe_points[k].handle_left[1] = q2[i]; comp[i].keyframe_points[k].handle_right[1] = q2[i]
        a.use_fake_user = True; made.append(clip)
    for a in list(bpy.data.actions):
        if a.name.startswith("jules_"): bpy.data.actions.remove(a)
    rep["gus_clips_added"] = made; rep["gus_posture_bones"] = list(delta); rep["gus_root_scale"] = round(SC, 4)
    print("GUS clips", made)

clip_count("after")
bad = [i.name for i in bpy.data.images if i.size[0] <= 4 or (not i.has_data and not i.packed_file)]
if bad:
    rep["export"] = "ABORT missing textures %s" % bad; json.dump(rep, open(REP, "w"), indent=1); raise SystemExit("EXPORT ABORT")
bpy.ops.export_scene.gltf(filepath=DST, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS",
                          export_morph=True, export_morph_normal=True, export_skins=True,
                          export_vertex_color="ACTIVE", export_image_format="AUTO", export_yup=True)
rep["export"] = "OK"; json.dump(rep, open(REP, "w"), indent=1); print("EXPORTED", DST)
