"""Theo face differentiation (punch list #24): second sculpt pass on top of s7t_sculpt_theo.py.
Budget (ART_DIRECTION 16.5, leads): head up to 5 %, eyes up to 6 %, one of jaw/nose up to 6 %, hands and feet untouched (real +-5 %).
Theo's one readable face feature = a longer, slightly aquiline nose. Everything is a smooth displacement of the Basis; the same delta goes into
every shape key (so all 38 expressions still work), and the brows/lashes follow their nearest face vertex. Run once on theo_build.blend (guarded).
Changes (mm): lower face longer (chin +7), cheeks/jaw narrower (up to -3 each side, 5 % of face width), nose bridge +2.2 forward,
nose tip +2.8 down and +1.4 forward, nostril wings -6 % wide, brow ridge +2 forward (deeper-set eyes), outer eye corners -0.8 (a soft droop)."""
import bpy, numpy as np, math
from mathutils import Vector
rig = bpy.data.objects["Theo_Rig"]; _e = rig.matrix_world @ rig.data.bones["eye.L"].head_local
ez = float(_e.z); ey = float(_e.y)
b = bpy.data.objects["Theo_Body"]; me = b.data; kb = me.shape_keys.key_blocks
mw = np.array(b.matrix_world); R = mw[:3, :3]; T = mw[:3, 3]; Rinv = np.linalg.inv(R)
n = len(me.vertices)
loc = np.empty(n * 3, np.float32); kb[0].data.foreach_get("co", loc); loc = loc.reshape(n, 3)
W = loc @ R.T + T                                   # world positions of the Basis
me.update(); nrm = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", nrm); nrm = nrm.reshape(n, 3) @ R.T
nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
def vg_weights(name):
    g = b.vertex_groups[name].index; w = np.zeros(n, np.float32)
    for v in me.vertices:
        for e in v.groups:
            if e.group == g: w[v.index] = e.weight
    return w
lips = vg_weights("lips")
head = (W[:, 2] > ez - 0.19)
D = np.zeros_like(W)
def surf(x, z, r=0.012):
    """front-most surface point near (x, z)"""
    m = head & (np.abs(W[:, 0] - x) < r) & (np.abs(W[:, 2] - z) < r)
    i = np.where(m)[0]; return W[i[np.argmin(W[i, 1])]]
def blob(center, radius, amount, direction=None):
    d2 = np.sum((W - center) ** 2, axis=1); f = np.exp(-d2 / (2 * radius ** 2)) * head
    dirv = nrm if direction is None else np.broadcast_to(np.array(direction, np.float32), W.shape)
    D[:] += dirv * (f * amount)[:, None]

if b.get("theo_diff_v1"): raise SystemExit("already applied")
chin_z = ez - 0.117
def sm(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
z = W[:, 2]; x = W[:, 0]; y = W[:, 1]
# 1. longer lower face: chin and jawline slide down, fading out into the neck
mcz = float(((W[li] * lips[li, None]).sum(0) / lips[li].sum())[2]) if False else None
li = np.where(lips > 0.05)[0]; mc = (W[li] * lips[li, None]).sum(0) / lips[li].sum()
wl_ = sm((mc[2] - 0.010 - z) / (mc[2] - 0.010 - chin_z)) * (1 - sm((chin_z - z) / (chin_z - (ez - 0.185)))) * head
wl_ = np.where(z < chin_z, np.maximum(wl_, 1 - sm((chin_z - z) / (chin_z - (ez - 0.185)))), wl_) * head
D[:, 2] += -0.007 * wl_
# 2. narrower cheeks and jaw (front half of the head only)
fz = sm((z - (ez - 0.17)) / 0.06) * (1 - sm((z - (ez - 0.01)) / 0.03))
fy = sm((ey + 0.05 - y) / 0.05)
D[:, 0] += -x * 0.05 * fz * fy * head
# 3. nose: bridge forward, tip down and forward, wings narrower
blob(surf(0.0, ez - 0.030), 0.009, 0.0022, (0, -1, 0))
tip = surf(0.0, ez - 0.050)
blob(tip, 0.011, 0.0028, (0, -0.45, -0.89))
nw = head & (np.abs(x) < 0.03) & (z > ez - 0.062) & (z < ez - 0.038) & (y < ey - 0.02)
D[:, 0] += np.where(nw, -x * 0.06 * sm((0.03 - np.abs(x)) / 0.01), 0)
# 4. eyes: brow ridge forward (deeper-set), outer corners a hair lower
for s_ in (1, -1):
    blob(surf(s_ * 0.030, ez + 0.020), 0.015, 0.002, (0, -1, 0))
    blob(surf(s_ * 0.036, ez + 0.001, 0.015), 0.007, 0.0008, (0, 0, -1))
mag = np.linalg.norm(D, axis=1); print("SCULPT2 max mm", round(float(mag.max()) * 1000, 2), "verts moved", int((mag > 1e-5).sum()))
Dl = (D @ Rinv.T).astype(np.float32)
for k in kb:
    co = np.empty(n * 3, np.float32); k.data.foreach_get("co", co)
    k.data.foreach_set("co", (co.reshape(n, 3) + Dl).ravel())
me.update()
from mathutils.kdtree import KDTree
kd = KDTree(n)
for i in range(n): kd.insert(Vector(W[i]), i)
kd.balance()
for nm in ("Theo_Brow_L", "Theo_Brow_R", "Theo_Lashes"):
    o = bpy.data.objects[nm]; m2 = o.data; ow = np.array(o.matrix_world); oR = ow[:3, :3]; oRi = np.linalg.inv(oR)
    m = len(m2.vertices); c0 = np.empty(m * 3, np.float32); m2.shape_keys.key_blocks[0].data.foreach_get("co", c0)
    cw = c0.reshape(m, 3) @ oR.T + ow[:3, 3]
    dd = np.array([D[kd.find(Vector(p))[1]] for p in cw]) @ oRi.T
    for k in m2.shape_keys.key_blocks:
        co = np.empty(m * 3, np.float32); k.data.foreach_get("co", co); k.data.foreach_set("co", (co.reshape(m, 3) + dd).ravel())
    m2.update(); print("FOLLOW2", nm, round(float(np.abs(dd).max()) * 1000, 2), "mm")
b["theo_diff_v1"] = True
bpy.ops.wm.save_mainfile()
print("SAVED differentiation")
