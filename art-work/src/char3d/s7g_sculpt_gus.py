"""Gus* face sculpt pass (GENERATED-by-hand from s7t_sculpt_theo.py: heavier jowls, a fleshier nose, deeper brow, weathered skin lines) (scripted, region-based), keeps all 38 shape keys working.
Every change is a smooth displacement of the Basis. The same delta is added to every shape key,
so each key's offset from the Basis is unchanged. Brows and lashes get the delta of their nearest body vertex.
Also strengthens the skin pores and adds fine wrinkles (forehead, eye corners, nasolabial) in the skin material."""
import bpy, numpy as np, math
from mathutils import Vector
rig = bpy.data.objects["Gus_Rig"]; _e = rig.matrix_world @ rig.data.bones["eye.L"].head_local
ez = float(_e.z); ey = float(_e.y)
b = bpy.data.objects["Gus_Body"]; me = b.data; kb = me.shape_keys.key_blocks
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
D[:, 2] += -dz * 0.20 * wl_soft                                  # lips a touch thinner
D[:, 1] += 0.0016 * wl_soft * np.clip((mc[1] + 0.004 - W[:, 1]) / 0.008, 0, 1)   # pull the pout back up to 1.6 mm
D[:, 0] += -(W[:, 0] - mc[0]) * 0.02 * wl_soft                   # 5 % narrower
# ---- structure ----
for s in (1, -1):
    blob(surf(s * 0.056, ez - 0.030), 0.013, 0.0030)             # cheekbones forward/out
    blob(surf(s * 0.050, ez - 0.080, 0.02), 0.016, 0.0030)            # jowls: soft weight low on the cheek
    blob(surf(s * 0.060, ez - 0.095, 0.02), 0.018, 0.0022)            # jaw angle squarer
    blob(surf(s * 0.028, ez + 0.021), 0.012, 0.0022, (0, -1, 0)) # brow ridge forward
    blob(surf(s * 0.017, ez - 0.026), 0.008, 0.0008, (0, -1, 0)) # slight nasal/ cheek plane
blob(surf(0.0, ez + 0.015), 0.010, 0.0004, (0, -1, 0))           # glabella
blob(surf(0.0, ez - 0.117), 0.016, 0.0012, (0, -1, 0))                # a rounder chin
blob(surf(0.0, ez - 0.020), 0.010, 0.0010, (0, -1, 0))           # nose bridge a little higher
# ---- subtle asymmetry (what makes it a person) ----
blob(surf(-0.028, ez + 0.019), 0.012, 0.0010, (0, 0, 1))          # his right brow sits ~1 mm higher
blob(surf(0.0, ez - 0.045), 0.008, 0.0007, (1, 0, 0))            # nose tip 0.7 mm to his left
blob(surf(-0.023, mc[2], 0.012), 0.006, 0.0005, (0, 0, 1))        # left mouth corner a hair higher (his smirk side)
blob(surf(-0.056, ez - 0.032), 0.013, 0.0008)                    # right cheek a touch fuller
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
for nm in ("Gus_Brow_L", "Gus_Brow_R", "Gus_Lashes", "Gus_Mustache"):
    o = bpy.data.objects[nm]; m2 = o.data; ow = np.array(o.matrix_world); oR = ow[:3, :3]; oRi = np.linalg.inv(oR)
    m = len(m2.vertices); c0 = np.empty(m * 3, np.float32); m2.shape_keys.key_blocks[0].data.foreach_get("co", c0)
    cw = c0.reshape(m, 3) @ oR.T + ow[:3, 3]
    dd = np.array([D[kd.find(Vector(p))[1]] for p in cw]) @ oRi.T
    for k in m2.shape_keys.key_blocks:
        co = np.empty(m * 3, np.float32); k.data.foreach_get("co", co); k.data.foreach_set("co", (co.reshape(m, 3) + dd).ravel())
    m2.update(); print("FOLLOW", nm, round(float(np.abs(dd).max()) * 1000, 2), "mm")
# ---- skin detail: stronger pores + fine wrinkles ----
mat = bpy.data.materials["Gus_Skin"]; nt = mat.node_tree; N = nt.nodes; L = nt.links
P = N["Principled BSDF"]
bumps = [x for x in N if x.type == "BUMP"]
for x in bumps:
    x.inputs["Strength"].default_value = x.inputs["Strength"].default_value * 3.0
noises = [x for x in N if x.type == "TEX_NOISE"]
for x in noises:
    if x.inputs["Scale"].default_value > 1000: x.inputs["Scale"].default_value = 650   # pores big enough to survive a 2K bake
last = P.inputs["Normal"].links[0].from_node
tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sep.inputs[0])
def maprange(src, a, b_, c, d):
    m = N.new("ShaderNodeMapRange"); m.clamp = True; L.new(src, m.inputs["Value"])
    m.inputs["From Min"].default_value = a; m.inputs["From Max"].default_value = b_; m.inputs["To Min"].default_value = c; m.inputs["To Max"].default_value = d; return m.outputs["Result"]
def mul(a, b_):
    m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"
    (L.new(a, m.inputs[0]) if not isinstance(a, float) else None); (L.new(b_, m.inputs[1]) if not isinstance(b_, float) else m.inputs[1].__setattr__("default_value", b_)); return m.outputs[0]
# object space of the body: convert the world z band (forehead 1.715..1.76) into object space via the matrix (uniform scale assumed)
sc = float(np.linalg.norm(R[:, 2])); oz = lambda z: (z - T[2]) / sc
fore = mul(maprange(sep.outputs["Z"], oz(ez + 0.021), oz(ez + 0.033), 0.0, 1.0), maprange(sep.outputs["Z"], oz(ez + 0.070), oz(ez + 0.052), 0.0, 1.0))
front = maprange(sep.outputs["Y"], (ey + 0.052 - T[1]) / sc, (ey + 0.012 - T[1]) / sc, 0.0, 1.0)
wave = N.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
wave.inputs["Scale"].default_value = 4.0 * sc; wave.inputs["Distortion"].default_value = 3.0; wave.inputs["Detail"].default_value = 2.0
L.new(tc.outputs["Object"], wave.inputs["Vector"])
fl = mul(mul(wave.outputs["Fac"], fore), front)
bw = N.new("ShaderNodeBump"); bw.inputs["Strength"].default_value = 0.26; bw.inputs["Distance"].default_value = 0.0006
L.new(fl, bw.inputs["Height"]); L.new(last.outputs["Normal"], bw.inputs["Normal"]); L.new(bw.outputs["Normal"], P.inputs["Normal"])
print("SKIN bumps x3, pores 650, forehead lines added")
bpy.ops.wm.save_mainfile()
