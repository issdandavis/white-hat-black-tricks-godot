"""v3: give the face its own 2K texture set. The head faces of <Pre>_Body get their own material (<Pre>_Face, a copy of the
skin shader plus a redness/subsurface mask: nose, cheeks, ears, lips) and their own UV layout: the head's UV islands are
repacked to fill 0..1, so the face gets about 3-4x the texels it had on the shared body atlas.
The bake and export (s4c_export_v3.py) write <pre>_face_albedo/normal/rough/sss.png at 2048.
usage: blender -b <char>_build_v3.blend --python s15_face_texture.py   (saves the blend; run once)"""
import bpy, bmesh, numpy as np, math
from mathutils import Vector
rig = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.name.endswith("_Rig")][0]; PRE = rig.name[:-4]
b = bpy.data.objects[PRE + "_Body"]; me = b.data
assert not bpy.data.materials.get(PRE + "_Face"), "already done"
gi = b.vertex_groups["head"].index
hv = np.array([any(g.group == gi and g.weight > 0.5 for g in v.groups) for v in me.vertices])
CO = np.array([v.co for v in me.vertices])
head_faces = [p.index for p in me.polygons if all(hv[i] for i in p.vertices)]
# ---- 1. UV islands of the head faces (faces linked through shared UV coordinates) ----
uvl = me.uv_layers.active.data
parent = {f: f for f in head_faces}
def find(a):
    while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
    return a
owner = {}
for f in head_faces:
    for li in me.polygons[f].loop_indices:
        key = (me.loops[li].vertex_index, round(uvl[li].uv[0], 5), round(uvl[li].uv[1], 5))
        if key in owner: parent[find(f)] = find(owner[key])
        else: owner[key] = f
islands = {}
for f in head_faces: islands.setdefault(find(f), []).append(f)
isl = []
for fl in islands.values():
    lis = [li for f in fl for li in me.polygons[f].loop_indices]
    U = np.array([uvl[li].uv[:] for li in lis]); mn, mx = U.min(0), U.max(0)
    isl.append(dict(lis=lis, mn=mn, size=mx - mn))
# the main head island is about twice as tall as wide on the MakeHuman atlas: stretch every island in U so the main one is
# square (texels are then about 2:1 across the face, which the GPU filters fine) and pack them into one square
big = max(isl, key=lambda d: d["size"][0] * d["size"][1]); KX = float(min(2.2, max(1.0, big["size"][1] / big["size"][0])))
for d in isl: d["size"] = d["size"] * np.array([KX, 1.0])
# ---- 2. shelf packing (no rotation, the atlas texel density kept between islands), biggest scale that fits 0..1 ----
M = 0.006
def pack(s):
    order = sorted(range(len(isl)), key=lambda i: -isl[i]["size"][1]); x = y = M; shelf = 0; pos = {}
    for i in order:
        w, h = isl[i]["size"] * s
        if x + w + M > 1: x = M; y += shelf + M; shelf = 0
        if w + 2 * M > 1: return None
        pos[i] = (x, y); x += w + M; shelf = max(shelf, h)
    return pos if y + shelf + M <= 1 else None
lo, hi = 0.1, 20.0
for _ in range(40):
    mid = (lo + hi) / 2
    (lo, hi) = (mid, hi) if pack(mid) else (lo, mid)
s = lo; pos = pack(s)
for i, d in enumerate(isl):
    for li in d["lis"]:
        rel = Vector(uvl[li].uv) - Vector(d["mn"]); rel.x *= KX
        uvl[li].uv = (Vector(pos[i]) + rel * s)
print("FACE_UV islands", len(isl), "faces", len(head_faces), "scale", round(s, 2), "u stretch", round(KX, 2))
# ---- 3. the face material: skin copy + redness mask ----
skin = me.materials[0]
face = skin.copy(); face.name = PRE + "_Face"
me.materials.append(face); fi = len(me.materials) - 1
for f in head_faces: me.polygons[f].material_index = fi
def centroid(gname, side=None, thr=0.3):
    g = b.vertex_groups[gname].index
    pts = [v.co for v in me.vertices if any(x.group == g and x.weight > thr for x in v.groups) and (side is None or v.co.x * side > 0.01)]
    return sum(pts, Vector()) / len(pts)
eb = rig.data.bones["eye.L"]; ez = (rig.matrix_world @ eb.head_local).z
H = CO[hv]
def front_point(x, z, tol=0.006):
    while True:   # widen the search until a vertex is found (smaller heads, e.g. Mara)
        m = (np.abs(H[:, 0] - x) < tol) & (np.abs(H[:, 2] - z) < tol)
        if m.any(): c = H[m]; return Vector(c[np.argmin(c[:, 1])])
        tol *= 1.5
blobs = [(front_point(0.0, ez - 0.05, 0.004), 0.016, 0.85),          # nose tip
         (front_point(0.0, ez - 0.03, 0.004), 0.012, 0.35),          # nose bridge, lower
         (front_point(0.043, ez - 0.035), 0.026, 0.6), (front_point(-0.043, ez - 0.035), 0.026, 0.6),   # cheeks
         (centroid("ears", 1), 0.03, 0.95), (centroid("ears", -1), 0.03, 0.95),                        # ears
         (centroid("lips"), 0.02, 0.45),
         (front_point(0.0, ez - 0.125, 0.006), 0.016, 0.2)]          # chin
mw_i = b.matrix_world.inverted()
nt = face.node_tree; N = nt.nodes; L = nt.links; P = N["Principled BSDF"]
tc = N.new("ShaderNodeTexCoord"); acc = None
for c, r, w in blobs:
    c = mw_i @ c
    d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = c; L.new(tc.outputs["Object"], d.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.clamp = True; mr.interpolation_type = "SMOOTHSTEP"
    mr.inputs["From Min"].default_value = r; mr.inputs["From Max"].default_value = 0.0; mr.inputs["To Max"].default_value = w
    L.new(d.outputs["Value"], mr.inputs["Value"])
    if acc is None: acc = mr.outputs["Result"]
    else:
        mx = N.new("ShaderNodeMath"); mx.operation = "MAXIMUM"; L.new(acc, mx.inputs[0]); L.new(mr.outputs["Result"], mx.inputs[1]); acc = mx.outputs[0]
# a little blotchy variation inside the mask, like real skin
nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 90.0; L.new(tc.outputs["Object"], nz.inputs["Vector"])
mv = N.new("ShaderNodeMapRange"); L.new(nz.outputs["Fac"], mv.inputs["Value"]); mv.inputs["To Min"].default_value = 0.75; mv.inputs["To Max"].default_value = 1.15
red = N.new("ShaderNodeMath"); red.operation = "MULTIPLY"; red.use_clamp = True; L.new(acc, red.inputs[0]); L.new(mv.outputs["Result"], red.inputs[1])
red.label = "REDNESS_MASK"; red.name = "REDNESS_MASK"
src = P.inputs["Base Color"].links[0].from_socket
mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.55; L.new(red.outputs[0], k.inputs[0])
L.new(k.outputs[0], mix.inputs["Factor"]); L.new(src, mix.inputs["A"]); mix.inputs["B"].default_value = (1.0, 0.55, 0.50, 1.0)
L.new(mix.outputs["Result"], P.inputs["Base Color"])
# subsurface for the Cycles renders follows the same mask (thin, blood-rich areas scatter more)
try:
    sw = N.new("ShaderNodeMapRange"); L.new(red.outputs[0], sw.inputs["Value"]); sw.inputs["To Min"].default_value = 0.12; sw.inputs["To Max"].default_value = 0.35
    L.new(sw.outputs["Result"], P.inputs["Subsurface Weight"])
except Exception as e: print("no subsurface weight input", e)
print("FACE material", face.name, "blobs", len(blobs))
bpy.ops.wm.save_mainfile()
