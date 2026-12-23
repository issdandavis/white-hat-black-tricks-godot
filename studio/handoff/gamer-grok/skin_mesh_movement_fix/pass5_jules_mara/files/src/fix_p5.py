"""Pass 5 (Graphy 2, Dec 16 2026): new CC0 MakeHuman/MPFB anatomical heads for Jules and Mara, starting from Pass 3.
usage: blender -b --python fix_p5.py -- <pass3.glb> <dst.glb> <char> <report.json> <hair_paint.npz|-> 
 a head : the head of the Pass 3 body is REPLACED by a freshly generated MakeHuman hm08 head (CC0 base mesh + CC0
          anatomical modelling targets, MPFB2 data), same topology, so the 55-bone skin weights and the 38 face
          shape keys carry over 1:1 (every key = new head + that key's original expression delta). A smooth neck
          fade (zero change at the collar) blends it into the existing body: no seam, no holes.
          Eyes + eye bones follow a least-squares fit of their sockets; lids/lashes/brows/mouth/hair/cap follow.
 b collar: Jules's hoodie neckline gets Pass 4's clean rolled rib band (code reused from fix_p4.py).
 c hair : jagged cards removed. New scalp-hugging hair shell (offset of the scalp, tapering to zero at a feathered
          hairline) with per-vertex flow tangents in vertex colour for the Kajiya highlight, plus wisps (Mara)."""
import bpy, sys, json, math, bmesh, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
argv = sys.argv[sys.argv.index("--") + 1:]
SRC, DST, CH, REP = argv[:4]
P = CH.capitalize(); rep = {"char": CH}
HEADS = "/tmp/p5/heads"
VNEW = {"jules": "jules_v3", "mara": "mara_v3"}[CH]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = [o for o in bpy.data.objects if o.type == "ARMATURE"][0]
M = {o.name: o for o in bpy.data.objects if o.type == "MESH" and o.parent == rig}
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0); return t * t * (3 - 2 * t)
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
def wco(o): return world(o, keys_of(o)[0])
def kd_of(X):
    kd = KDTree(len(X))
    for i, p in enumerate(X): kd.insert(Vector(p), i)
    kd.balance(); return kd
def procrustes(X, Y, w=None):
    """similarity transform (s, R, t) with Y ~ s R X + t"""
    w = np.ones(len(X)) if w is None else w; w = w / w.sum()
    mx = (X * w[:, None]).sum(0); my = (Y * w[:, None]).sum(0); Xc = X - mx; Yc = Y - my
    U, S, Vt = np.linalg.svd((Xc * w[:, None]).T @ Yc); D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(Vt.T @ U.T))
    R = Vt.T @ D @ U.T; s = (S * np.diag(D)).sum() / (w * (Xc ** 2).sum(1)).sum(); t = my - s * R @ mx
    return s, R, t
body = M[P + "_Body"]
KB = keys_of(body); Bw0 = world(body, KB[0])
# ---------------------------------------------------------------- a: head replacement
A = np.load(os.path.join(HEADS, CH + "_v0.npy")).astype(np.float64)       # the Pass 3 recipe, rebuilt (hm08 order)
N = np.load(os.path.join(HEADS, VNEW + ".npy")).astype(np.float64)        # Pass 5 head recipe
top = Bw0[:, 2].max()
# head-region similarity alignment MPFB -> glb (ICP, robust)
At = A[:, 2].max(); sA = 1.0; RA = np.eye(3); tA = np.zeros(3)
hb = Bw0[Bw0[:, 2] > top - 0.25]; kdh = kd_of(hb)
for rnd in range(3):
    ha = A[A[:, 2] > At - 0.25 / sA]
    if rnd == 0: tA = np.array([hb[:, 0].mean() - ha[:, 0].mean(), hb[:, 1].mean() - ha[:, 1].mean(), top - At])
    for it in range(40):
        cur = sA * ha @ RA.T + tA
        tg = np.array([kdh.find(Vector(p))[0] for p in cur]); d = np.linalg.norm(tg - cur, axis=1)
        keep = d < np.percentile(d, 85); sA, RA, tA = procrustes(ha[keep], tg[keep])
Aw = sA * A @ RA.T + tA; Nw_ = N - A   # MPFB-space delta
kdA = kd_of(Aw)
idx = np.zeros(len(Bw0), int); res = np.zeros(len(Bw0))
for i, p in enumerate(Bw0):
    co, j, d = kdA.find(Vector(p)); idx[i] = j; res[i] = d
Aneck = A[:, 2]; neckband = (Aneck > At - 0.34) & (Aneck < At - 0.30) & (np.abs(A[:, 0]) < 0.10)
off = Nw_[neckband].mean(0); Dm = Nw_ - off                     # head moves relative to its own neck
Dw = sA * Dm @ RA.T                                              # into glb space
zA = A[idx, 2]; mask = ss(At - 0.335, At - 0.265, zA) * (res < 0.006)   # neck fade (0 at the collar), only true hm08 matches
dB = Dw[idx] * mask[:, None]
rep["head"] = {"mpfb_recipe": VNEW, "icp_scale": float(sA), "match_res_med_mm": float(np.median(res) * 1000),
               "match_res_p99_mm": float(np.percentile(res, 99) * 1000), "head_verts_changed": int((mask > 0).sum()),
               "max_move_mm": float(np.linalg.norm(dB, axis=1).max() * 1000), "mean_face_move_mm": float(np.linalg.norm(dB[mask > 0.99], axis=1).mean() * 1000),
               "neck_offset_mm": (off * 1000).tolist()}
mwB = np.array(body.matrix_world)[:3, :3]
dB_loc = dB @ np.linalg.inv(mwB).T
put_keys(body, [K + dB_loc for K in KB])
Bw1 = wco(body)
# ---------------------------------------------------------------- eyes + eye bones: socket fit
EC = {s: wco(M[P + "_Eye_" + s]).mean(0) for s in ("L", "R")}
ER = float(np.linalg.norm(wco(M[P + "_Eye_L"]) - EC["L"], axis=1).max())
eyefit = {}
for s in ("L", "R"):
    dd = np.linalg.norm(Bw0 - EC[s], axis=1); sel = dd < ER * 1.7
    w = np.exp(-(dd[sel] / (ER * 1.1)) ** 2)
    se, Re, te = procrustes(Bw0[sel], Bw1[sel], w)
    se = float(np.clip(se, 0.95, 1.12))
    c2 = se * Re @ EC[s] + te
    eyefit[s] = (se, Re, te)
    eo = M[P + "_Eye_" + s]; Xe = wco(eo)
    Xn = (Xe - EC[s]) * se + c2                                   # keep orientation (look direction), move + scale
    put_keys(eo, [local(eo, Xn)])
    rep.setdefault("eyes", {})[s] = {"scale": se, "move_mm": float(np.linalg.norm(c2 - EC[s]) * 1000)}
    eyefit[s] = (se, EC[s], c2)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
mw = np.array(rig.matrix_world); mi = np.linalg.inv(mw)
for s, bn in (("L", "eye.L"), ("R", "eye.R")):
    eb = rig.data.edit_bones.get(bn)
    if eb is None: continue
    se, c0, c2 = eyefit[s]
    for attr in ("head", "tail"):
        p = mw[:3, :3] @ np.array(getattr(eb, attr)) + mw[:3, 3]
        p2 = (p - c0) * se + c2
        setattr(eb, attr, Vector(mi[:3, :3] @ p2 + mi[:3, 3]))
bpy.ops.object.mode_set(mode="OBJECT")
# ---------------------------------------------------------------- satellites follow (IDW of nearby skin deltas)
kdB = kd_of(Bw0)
def follow(o, k=8, smooth=1.0):
    K = keys_of(o); X = world(o, K[0]); D = np.zeros_like(X)
    for i, p in enumerate(X):
        nb = kdB.find_n(Vector(p), k)
        ww = np.array([1.0 / (d + 0.002 * smooth) ** 2 for _, _, d in nb]); jj = [j for _, j, _ in nb]
        D[i] = (dB[jj] * ww[:, None]).sum(0) / ww.sum()
    mwo = np.array(o.matrix_world)[:3, :3]; Dl = D @ np.linalg.inv(mwo).T
    put_keys(o, [Kk + Dl for Kk in K]); return float(np.linalg.norm(D, axis=1).max() * 1000)
moved = {}
for nm in ("Brow_L", "Brow_R", "BrowStrands_L", "BrowStrands_R", "Lashes", "Mouth", "HairCards", "Hair", "HairBun", "HairTie"):
    o = M.get(P + "_" + nm)
    if o is not None: moved[nm] = follow(o, k=10 if "Hair" in nm else 8, smooth=4.0 if "Hair" in nm else 1.0)
# cap: rigid similarity of the cranium
if CH == "jules":
    cr = (Bw0[:, 2] > EC["L"][2] + 0.03)
    sc, Rc, tc = procrustes(Bw0[cr], Bw1[cr])
    for nm in ("Cap", "CapBrim", "CapButton"):
        o = M[P + "_" + nm]; X = wco(o); put_keys(o, [local(o, sc * X @ Rc.T + tc)])
    rep["cap_fit"] = {"scale": float(sc), "move_mm": float(np.linalg.norm(tc + (sc - 1) * Bw0[cr].mean(0)) * 1000)}
rep["satellites_max_move_mm"] = moved
np.savez("/tmp/p5/%s_headdelta.npz" % CH, Bw0=Bw0, Bw1=Bw1, mask=mask, idx=idx)
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fix_p5_part2.py")).read())
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.export_scene.gltf(filepath=DST, export_format="GLB", export_animations=True, export_animation_mode="ACTIONS",
                          export_morph=True, export_morph_normal=True, export_skins=True,
                          export_vertex_color="ACTIVE", export_image_format="AUTO", export_yup=True)
rep["export"] = "OK"; json.dump(rep, open(REP, "w"), indent=1, default=float); print("EXPORTED", DST)
