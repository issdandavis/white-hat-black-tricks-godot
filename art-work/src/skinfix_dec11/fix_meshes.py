"""Dec 11 skin/mesh pass (Graphy 2). glb -> fixed glb, rig/bones/face shapes/clip names unchanged.
usage: blender -b --python fix_meshes.py -- <src.glb> <dst.glb> <char> <report.json> [--measure-only]
Steps (all logged in the report):
 1 weld   : merge coincident split vertices (UV/material seam splits) so seams can't crack open under skinning
 2 normals: soft meshes (skin, cloth, scalp) get clean smooth normals rebuilt across the welded seams
 3 weights: joint-ring weight smoothing (shoulder, elbow, wrist, hip, knee, neck) -> less candy-wrapper / pinching
 4 clip   : skin (and under-layers) pushed just inside the layer above (hoodie/top/vest/apron/jeans/cap)
 5 masks  : skin region masks in COLOR_0 (R T-zone, G cheek+nose flush, B thin: ears/nose/fingers, A freckle zone)
 6 theo   : (theo only) head-shape sculpt so he no longer reads as the shared base head
 7 export : glb with the same nodes/bones/shapes/clips; aborts if any image is missing
Measured before/after on bend poses: p95 / p99 / max edge-length distortion near joints."""
import bpy, bmesh, sys, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, CH, REP = argv[0], argv[1], argv[2], argv[3]
MEASURE_ONLY = "--measure-only" in argv
P = CH.capitalize()
rep = {"char": CH, "src": SRC, "dst": DST}
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
M = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig}
body = M[P + "_Body"]

def basis_co(o):
    me = o.data; n = len(me.vertices); a = np.empty(n * 3, np.float32)
    if me.shape_keys: me.shape_keys.key_blocks[0].data.foreach_get("co", a)
    else: me.vertices.foreach_get("co", a)
    return a.reshape(n, 3)

def add_delta(o, D):
    """move the rest shape by D (object space) and carry the same delta into every shape key"""
    me = o.data; n = len(me.vertices); D = D.astype(np.float32)
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            a = np.empty(n * 3, np.float32); kb.data.foreach_get("co", a)
            kb.data.foreach_set("co", (a.reshape(n, 3) + D).ravel())
    a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a)
    me.vertices.foreach_set("co", (a.reshape(n, 3) + D).ravel()); me.update()

def weights(o):
    n = len(o.data.vertices); g = len(o.vertex_groups); W = np.zeros((n, g), np.float32)
    for v in o.data.vertices:
        for e in v.groups:
            if e.group < g: W[v.index, e.group] = e.weight
    return W

def set_weights(o, W, idx):
    for gi, vg in enumerate(o.vertex_groups):
        col = W[idx, gi]
        z = idx[col <= 1e-4]
        if len(z): vg.remove([int(i) for i in z])
        for i in idx[col > 1e-4]: vg.add([int(i)], float(W[i, gi]), "REPLACE")

def neighbours(o):
    nb = [[] for _ in o.data.vertices]
    for e in o.data.edges:
        a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    return nb

def world(o, X):
    mw = np.array(o.matrix_world); return X @ mw[:3, :3].T + mw[:3, 3]

JOINTS = {"upperarm_l": 0.08, "upperarm_r": 0.08, "lowerarm_l": 0.06, "lowerarm_r": 0.06, "hand_l": 0.045, "hand_r": 0.045,
          "thigh_l": 0.09, "thigh_r": 0.09, "calf_l": 0.07, "calf_r": 0.07, "neck_01": 0.06}
JH = {b: (np.array(rig.matrix_world @ rig.data.bones[b].head_local), r) for b, r in JOINTS.items() if b in rig.data.bones}
def joint_mask(o):
    Xw = world(o, basis_co(o)); m = np.zeros(len(Xw), bool)
    for b, (h, r) in JH.items(): m |= np.linalg.norm(Xw - h, axis=1) < r
    return m
POSES = [("run_stop", 30), ("sprint", 10), ("vault", 20), ("jump", 15), ("run", 8)]
def measure(tag):
    res = {}
    acts = {a.name: a for a in bpy.data.actions}
    rig.animation_data_create()
    for clip, frame in POSES:
        an = "%s_%s" % (CH, clip)
        if an not in acts: continue
        rig.animation_data.action = acts[an]
        try:
            if len(acts[an].slots): rig.animation_data.action_slot = acts[an].slots[0]
        except Exception: pass
        bpy.context.scene.frame_set(frame)
        dg = bpy.context.evaluated_depsgraph_get()
        for o in [body] + [M[k] for k in M if any(s in k for s in ("Hoodie", "Top", "Jeans", "Pants", "Vest"))]:
            me = o.data; mask = joint_mask(o)
            oe = o.evaluated_get(dg); ev = oe.to_mesh()
            A = basis_co(o); B = np.empty(len(ev.vertices) * 3, np.float32); ev.vertices.foreach_get("co", B); B = B.reshape(-1, 3)
            oe.to_mesh_clear()
            if len(B) != len(A): continue
            E = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", E); E = E.reshape(-1, 2)
            em = mask[E[:, 0]] & mask[E[:, 1]]
            if em.sum() == 0: continue
            l0 = np.linalg.norm(A[E[em, 0]] - A[E[em, 1]], axis=1); l1 = np.linalg.norm(B[E[em, 0]] - B[E[em, 1]], axis=1)
            res.setdefault(o.name.split("_", 1)[1], []).extend(np.abs(np.log((l1 + 1e-7) / (l0 + 1e-7))).tolist())
    rig.animation_data.action = None
    out = {k: {"p95": round(float(np.percentile(v, 95)), 4), "p99": round(float(np.percentile(v, 99)), 4), "max": round(float(np.max(v)), 3)} for k, v in res.items()}
    rep["distortion_" + tag] = out
    print("DISTORTION", tag, json.dumps(out))
measure("before")
if MEASURE_ONLY:
    json.dump(rep, open(REP, "w"), indent=1); raise SystemExit(0)

CARDS = ("HairCards", "BrowStrands", "Lashes", "Brow_", "Laces", "Eye_", "Sole_", "Mustache")
SOFT = ("_Body", "Hoodie", "HoodRoll", "Jeans", "Top", "Pants", "Vest", "Apron", "TeeCollar", "_Hair")

# ---------------------------------------------------------------- 1 weld + 2 normals
weld = {}
for name, o in M.items():
    if any(c in name for c in CARDS): continue
    bm = bmesh.new(); bm.from_mesh(o.data)
    n0 = len(bm.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00008 if name.endswith("_Body") else 0.0003)
    n1 = len(bm.verts)
    if n1 != n0:
        bm.to_mesh(o.data); o.data.update()
    bm.free()
    weld[name] = n0 - n1
    if any(s in name for s in SOFT):
        me = o.data
        try:
            with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o], selected_editable_objects=[o]):
                bpy.ops.mesh.customdata_custom_splitnormals_clear()
        except Exception as ex:
            print("normals clear failed", name, ex)
        for p_ in me.polygons: p_.use_smooth = True
        for e in me.edges: e.use_edge_sharp = False
        me.update()
rep["welded_vertices"] = {k: v for k, v in weld.items() if v}
print("WELD", rep["welded_vertices"])

# ---------------------------------------------------------------- 3 joint weight smoothing
def smooth_joint_weights(o, iters=4, alpha=0.5):
    W = weights(o)
    if W.shape[1] == 0: return 0
    idx = np.where(joint_mask(o))[0]
    if len(idx) == 0: return 0
    nb = neighbours(o); Xw = world(o, basis_co(o))
    fade = np.zeros(len(Xw), np.float32)
    for b, (h, r) in JH.items():
        fade = np.maximum(fade, np.clip(1.0 - np.linalg.norm(Xw - h, axis=1) / r, 0, 1) ** 0.7)
    W0 = W.copy()
    for _ in range(iters):
        Wn = W.copy()
        for i in idx:
            if nb[i]: Wn[i] = W[i] * (1 - alpha * fade[i]) + W[nb[i]].mean(0) * alpha * fade[i]
        W = Wn
    for i in idx:
        row = W[i]; keep = np.argsort(row)[-4:]; r2 = np.zeros_like(row); r2[keep] = row[keep]
        s = r2.sum(); W[i] = r2 / s if s > 0 else W0[i]
    set_weights(o, W, idx)
    return int(len(idx))
sm = {}
for name, o in M.items():
    if any(s in name for s in ("_Body", "Hoodie", "Top", "Jeans", "Pants", "Vest")):
        sm[name] = smooth_joint_weights(o)
rep["weight_smoothed_vertices"] = sm
print("WEIGHTS", sm)

# ---------------------------------------------------------------- 4 clipping: push the inner layer inside the outer one
def bvh_of(objs):
    verts, polys = [], []
    for o in objs:
        base = len(verts)
        verts += [Vector(c) for c in world(o, basis_co(o))]
        polys += [[base + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(verts, polys) if polys else None
def push_inside(inner, outers, margin=0.0025, reach=0.03, zmin=None, zmax=None, near=0.0, near_zmax=9.0):
    tree = bvh_of(outers)
    if tree is None: return 0
    me = inner.data; R = np.array(inner.matrix_world)[:3, :3]
    Xw = world(inner, basis_co(inner)); me.update()
    N = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", N); N = N.reshape(-1, 3) @ R.T
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    D = np.zeros_like(Xw); moved = 0
    for i in range(len(Xw)):
        if zmin is not None and Xw[i, 2] < zmin: continue
        if zmax is not None and Xw[i, 2] > zmax: continue
        v = Vector(Xw[i]); n = Vector(N[i])
        hin = tree.ray_cast(v + n * 0.0005, -n, reach)
        if hin[0] is not None and hin[1].dot(n) > 0.3:      # outer surface lies inside the skin -> skin pokes through
            D[i] = -N[i] * (hin[3] + margin); moved += 1; continue
        hout = tree.ray_cast(v, n, margin)
        if hout[0] is not None and hout[1].dot(n) > 0.3:     # outer layer closer than the margin
            D[i] = -N[i] * (margin - hout[3]); moved += 1; continue
        # nearest-surface test: catches skin crossing the layer at a slant (neckline / collar edges), where the
        # rays along the skin normal miss the cloth
        if near <= 0 or Xw[i, 2] > near_zmax: continue
        loc, cn, _, dist = tree.find_nearest(v, near)
        if loc is not None and cn.dot(n) > 0.6 and (v - loc).dot(cn) > -margin and dist < 0.02:
            D[i] = np.array(loc - cn * margin - v); moved += 1
    if moved:
        nb = neighbours(inner)
        for _ in range(2):
            D2 = D.copy(); L = np.linalg.norm(D, axis=1)
            for i in np.where(L > 0)[0]:
                for j in nb[i]:
                    if L[j] == 0: D2[j] = D[i] * 0.5
            D = D2
        add_delta(inner, D @ np.linalg.inv(R).T)
    return moved
eyes = [k for k in M if "_Eye_" in k]
eye_z = float(np.mean([world(M[k], basis_co(M[k])).mean(0) for k in eyes], axis=0)[2])
clip = {}
def outer(*keys): return [M[k] for k in M if any(s in k for s in keys) and not any(c in k for c in CARDS)]
clip["Body<-clothes"] = push_inside(body, outer("Hoodie", "HoodRoll", "TeeCollar", "Top", "Vest", "Apron", "Jeans", "Pants"), 0.003, 0.03, zmax=eye_z - 0.09, near=0.03, near_zmax=eye_z - 0.165)
caps = [M[k] for k in M if k.startswith(P + "_Cap") and "Button" not in k and "Pin" not in k and "Braid" not in k]
if caps:
    clip["Body<-cap"] = push_inside(body, caps, 0.002, 0.025, zmin=eye_z + 0.02)
    if P + "_Hair" in M: clip["Hair<-cap"] = push_inside(M[P + "_Hair"], caps, 0.0015, 0.02)
for inner_k, outer_k in (("Jeans", ("Hoodie",)), ("TeeCollar", ("Hoodie", "HoodRoll")), ("_Top", ("Vest", "Apron")), ("Pants", ("Vest", "Apron"))):
    out = outer(*outer_k)
    for k in [k for k in M if inner_k in k and not any(c in k for c in CARDS)]:
        if out: clip["%s<-%s" % (k, "+".join(outer_k))] = push_inside(M[k], out, 0.002, 0.025)
# body cut edges (neck, forearms, ankles were cut away under clothes as zig-zags): tuck the last rings inward so the
# jagged edge sits under the collar / cuff instead of poking out ("torn" neckline)
bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
Xb = world(body, basis_co(body))
ring = {v.index: 0 for v in bm.verts if v.is_boundary and Xb[v.index, 2] < eye_z - 0.13}
front_ = list(ring)
for r in (1, 2, 3):
    nxt = []
    for i in front_:
        for e in bm.verts[i].link_edges:
            j = e.other_vert(bm.verts[i]).index
            if j not in ring: ring[j] = r; nxt.append(j)
    front_ = nxt
bm.free()
body.data.update()
Nb = np.empty(len(body.data.vertices) * 3, np.float32); body.data.vertices.foreach_get("normal", Nb); Nb = Nb.reshape(-1, 3)
amt = {0: 0.009, 1: 0.006, 2: 0.003, 3: 0.001}
Dt = np.zeros((len(Nb), 3), np.float32)
for i, r in ring.items(): Dt[i] = -Nb[i] * amt[r]
add_delta(body, Dt)
clip["Body cut-edge rings tucked"] = len(ring)
rep["clipping_vertices_moved"] = clip
print("CLIP", clip)

# ---------------------------------------------------------------- 6 Theo head shape (before masks so the masks follow it)
def head_frame():
    cL = world(M[P + "_Eye_L"], basis_co(M[P + "_Eye_L"])).mean(0); cR = world(M[P + "_Eye_R"], basis_co(M[P + "_Eye_R"])).mean(0)
    E = (cL + cR) / 2; w = float(np.linalg.norm(cL - cR))
    H = np.array(rig.matrix_world @ rig.data.bones["head"].head_local)
    f = E - H; f[2] = 0; f /= np.linalg.norm(f)
    up = np.array([0, 0, 1.0]); side = np.cross(f, up)
    return E, w, f, up, side
E, EW, F, UP, SIDE = head_frame()
rep["head_frame"] = {"eye_mid": E.round(4).tolist(), "eye_spacing_m": round(EW, 4), "forward": F.round(3).tolist()}
if CH == "theo":
    headmeshes = [o for k, o in M.items() if any(s in k for s in ("_Body", "Brow", "Lashes", "Mouth", "_Hair", "HairCards", "_Eye_"))]
    def field(Xw):
        rel = Xw - E; s = rel @ SIDE; h = rel @ UP; fw = rel @ F
        Q = np.stack([s, h, fw], 1); D = np.zeros_like(Xw)
        g = lambda c, r: np.exp(-np.sum(((Q - np.array(c)) / np.array(r)) ** 2, axis=1))
        head = 1.0 / (1.0 + np.exp((-0.15 - h) / 0.012))        # fades out below the jaw into the neck
        for sg in (-1, 1):                                       # broad, high cheekbones
            D += (SIDE * sg * 0.0035 + F * 0.002)[None] * g([sg * 0.045, -0.025, 0.0], [0.022] * 3)[:, None]
        D += F[None] * (0.0028 * g([0, 0.018, 0.012], [0.05, 0.012, 0.03]))[:, None]      # heavier brow ridge
        for sg in (-1, 1):                                       # squarer jaw angle
            D += (SIDE * sg * 0.004)[None] * g([sg * 0.05, -0.085, -0.02], [0.025] * 3)[:, None]
        D += F[None] * (0.002 * g([0, -0.11, 0.02], [0.02] * 3))[:, None]                 # chin forward
        D += F[None] * (0.0016 * g([0, -0.062, 0.03], [0.022, 0.008, 0.02]))[:, None]     # fuller lips
        top = 1.0 / (1.0 + np.exp(-(h - 0.04) / 0.015))          # skull: wider, flatter crown
        D += SIDE[None] * (s * 0.035 * top)[:, None]
        D += UP[None] * (-0.003 * top * (1 - np.abs(s) / 0.1).clip(0, 1))[:, None]
        for sg in (-1, 1):                                       # ears a little lower and set out
            D += (SIDE * sg * 0.003 - UP * 0.003)[None] * g([sg * 0.075, -0.02, -0.07], [0.02] * 3)[:, None]
        return D * head[:, None]
    for o in headmeshes:
        R = np.array(o.matrix_world)[:3, :3]
        D = field(world(o, basis_co(o)))
        if "_Eye_" in o.name: D[:] = D.mean(0)                   # eyes move rigidly
        add_delta(o, D @ np.linalg.inv(R).T)
    rep["theo_sculpt"] = "cheekbones +3.5 mm out/+2 fwd, brow ridge +2.8, jaw angle +4 wide, chin +2 fwd, lips +1.6, crown 3.5% wider/-3 mm, ears -3 mm/+3 out"
    print("THEO sculpt applied")
    E, EW, F, UP, SIDE = head_frame()

# ---------------------------------------------------------------- 5 region masks -> COLOR_0 on the body
me = body.data
Xw = world(body, basis_co(body)); rel = Xw - E; s = rel @ SIDE; h = rel @ UP; fw = rel @ F; w = EW
Q = np.stack([s, h, fw], 1)
gs = lambda c, r: np.exp(-np.sum(((Q - np.array(c)) / np.array(r)) ** 2, axis=1))
front = np.clip((fw + 0.06) / 0.04, 0, 1)
R_ = np.clip(gs([0, 0.55 * w, 0.0], [0.75 * w, 0.75 * w, 0.08]) + gs([0, -0.9 * w, 0.02], [0.33 * w, 0.85 * w, 0.06]) + gs([0, -2.3 * w, 0.0], [0.45 * w, 0.35 * w, 0.06]), 0, 1) * front
G_ = np.clip(gs([0.85 * w, -0.8 * w, 0.0], [0.55 * w, 0.5 * w, 0.06]) + gs([-0.85 * w, -0.8 * w, 0.0], [0.55 * w, 0.5 * w, 0.06]) + gs([0, -1.05 * w, 0.03], [0.3 * w, 0.3 * w, 0.05]) * 0.8, 0, 1) * front
ears = (np.abs(s) > 1.05 * w) & (h > -1.4 * w) & (h < 0.7 * w) & (fw < -0.2 * w) & (fw > -1.9 * w)
B_ = np.clip(gs([0, -1.05 * w, 0.03], [0.28 * w, 0.3 * w, 0.04]) * front + ears * 1.0, 0, 1)
Wb = weights(body); names = [g.name for g in body.vertex_groups]
fi = [i for i, n in enumerate(names) if n.split("_")[0] in ("thumb", "index", "middle", "ring", "pinky")]
if fi: B_ = np.maximum(B_, np.clip(Wb[:, fi].sum(1) * 1.2 - 0.2, 0, 1))
A_ = np.clip(gs([0.8 * w, -0.6 * w, 0.0], [0.7 * w, 0.55 * w, 0.07]) + gs([-0.8 * w, -0.6 * w, 0.0], [0.7 * w, 0.55 * w, 0.07]) + gs([0, -0.45 * w, 0.03], [0.3 * w, 0.45 * w, 0.06]), 0, 1) * front
hm_ = (h > -3.2 * w); R_ *= hm_; G_ *= hm_; A_ *= hm_
attr = me.color_attributes.new("SkinRegions", "FLOAT_COLOR", "POINT")
attr.data.foreach_set("color", np.stack([R_, G_, B_, A_], 1).astype(np.float32).ravel())
me.color_attributes.active_color = attr
try: me.color_attributes.render_color_index = me.color_attributes.active_color_index
except Exception: pass
rep["mask_vertices"] = {"tzone": int((R_ > 0.3).sum()), "flush": int((G_ > 0.3).sum()), "thin": int((B_ > 0.3).sum()), "freckle": int((A_ > 0.3).sum())}
print("MASKS", rep["mask_vertices"])

measure("after")

# ---------------------------------------------------------------- 7 export with the missing-texture abort
bad = [i.name for i in bpy.data.images if i.size[0] <= 4 or (not i.has_data and not i.packed_file)]
if bad:
    rep["export"] = "ABORT missing textures %s" % bad; json.dump(rep, open(REP, "w"), indent=1)
    raise SystemExit("EXPORT ABORT: missing textures: %s" % bad)
bpy.ops.export_scene.gltf(filepath=DST, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS",
                          export_morph=True, export_morph_normal=True, export_skins=True,
                          export_vertex_color="ACTIVE", export_image_format="AUTO", export_yup=True)
rep["export"] = "OK"
json.dump(rep, open(REP, "w"), indent=1)
print("EXPORTED", DST)
