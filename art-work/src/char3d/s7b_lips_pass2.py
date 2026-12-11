"""v2 step 1b: second, lighter lip pass (lower lip mostly) and less plastic skin roughness."""
import bpy, numpy as np, math
from mathutils import Vector
b = bpy.data.objects["Jules_Body"]; me = b.data; kb = me.shape_keys.key_blocks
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
head = (W[:, 2] > 1.50)
D = np.zeros_like(W)
def surf(x, z, r=0.012):
    """front-most surface point near (x, z)"""
    m = head & (np.abs(W[:, 0] - x) < r) & (np.abs(W[:, 2] - z) < r)
    i = np.where(m)[0]; return W[i[np.argmin(W[i, 1])]]
def blob(center, radius, amount, direction=None):
    d2 = np.sum((W - center) ** 2, axis=1); f = np.exp(-d2 / (2 * radius ** 2)) * head
    dirv = nrm if direction is None else np.broadcast_to(np.array(direction, np.float32), W.shape)
    D[:] += dirv * (f * amount)[:, None]
# ---- lips: thinner (less height, less pout), slightly narrower ----
li = np.where(lips > 0.05)[0]
mc = (W[li] * lips[li, None]).sum(0) / lips[li].sum()          # mouth centre
wl = np.zeros(n, np.float32)
# soft lip weight: lips group spread a little so the edge doesn't crease
for _ in range(1):
    d2 = np.sum((W - mc) ** 2, axis=1)
wl = np.clip(lips * 1.0, 0, 1)
wl_soft = np.maximum(wl, np.exp(-np.sum(((W - mc) * [1.0, 1.4, 1.6]) ** 2, axis=1) / (2 * 0.011 ** 2)) * 0.6) * head
dz = W[:, 2] - mc[2]
D[:, 2] += -dz * 0.16 * wl_soft * (1.0 + 0.6 * (dz < 0))   # lower lip more                                  # squash lip height ~24 %
D[:, 1] += 0.0008 * wl_soft * np.clip((mc[1] + 0.004 - W[:, 1]) / 0.008, 0, 1)   # pull the pout back up to 1.6 mm
pass                   # 5 % narrower
mag = np.linalg.norm(D, axis=1); print("SCULPT max mm", round(float(mag.max()) * 1000, 2), "verts moved", int((mag > 1e-5).sum()))
Dl = (D @ Rinv.T).astype(np.float32)
for k in kb:
    co = np.empty(n * 3, np.float32); k.data.foreach_get("co", co)
    k.data.foreach_set("co", (co.reshape(n, 3) + Dl).ravel())
me.update()
# brows + lashes follow the nearest body vertex
from mathutils.kdtree import KDTree
kd = KDTree(n)
for i in range(n): kd.insert(Vector(W[i]), i)
kd.balance()
for nm in ("Jules_Brow_L", "Jules_Brow_R", "Jules_Lashes"):
    o = bpy.data.objects[nm]; m2 = o.data; ow = np.array(o.matrix_world); oR = ow[:3, :3]; oRi = np.linalg.inv(oR)
    m = len(m2.vertices); c0 = np.empty(m * 3, np.float32); m2.shape_keys.key_blocks[0].data.foreach_get("co", c0)
    cw = c0.reshape(m, 3) @ oR.T + ow[:3, 3]
    dd = np.array([D[kd.find(Vector(p))[1]] for p in cw]) @ oRi.T
    for k in m2.shape_keys.key_blocks:
        co = np.empty(m * 3, np.float32); k.data.foreach_get("co", co); k.data.foreach_set("co", (co.reshape(m, 3) + dd).ravel())
    m2.update(); print("FOLLOW", nm, round(float(np.abs(dd).max()) * 1000, 2), "mm")
mat = bpy.data.materials["Jules_Skin"]
for x in mat.node_tree.nodes:
    if x.type == "MAP_RANGE" and abs(x.inputs["To Min"].default_value - 0.36) < 1e-3:
        x.inputs["To Min"].default_value = 0.44; x.inputs["To Max"].default_value = 0.60; print("SKIN roughness 0.44-0.60")
bpy.ops.wm.save_mainfile()
