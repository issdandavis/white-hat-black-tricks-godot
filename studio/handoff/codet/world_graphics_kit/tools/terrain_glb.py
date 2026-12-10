"""Write terrain/terrain_valley.glb from terrain/valley_heightmap.r16 + heightmap_meta.json.
8x8 chunks (256 m, 129x129 verts at 2 m = 32,768 tris each) with a 2 m skirt so Godot's auto-LODs never show cracks.
UV0 = world-normalised (pixel-centre) coords that line up with terrain_masks.png / terrain_moisture.png.
Ours (project). Usage: python3 terrain_glb.py"""
import json, os, struct, numpy as np
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
M = json.load(open(os.path.join(KIT, "terrain", "heightmap_meta.json")))
W, H = M["width"], M["height"]; SP = M["spacing_m"]
v = np.fromfile(os.path.join(KIT, "terrain", "valley_heightmap.r16"), dtype="<u2").reshape(H, W).astype(np.float64)
Y = M["min_elevation_m"] + v / 65535.0 * (M["max_elevation_m"] - M["min_elevation_m"])
# normals from the full field (seamless across chunks)
gz, gx = np.gradient(Y, SP)
Nn = np.dstack([-gx, np.ones_like(Y), -gz]); Nn /= np.linalg.norm(Nn, axis=2, keepdims=True)
CH = 8; Q = (W - 1) // CH  # 128 quads per chunk
SKIRT = 2.0
bufs = []; meshes = []; nodes = []; accessors = []; views = []; off = 0
def add_view(data, target=None):
    global off
    b = data.tobytes(); pad = (-len(b)) % 4
    bufs.append(b + b"\0" * pad)
    vw = {"buffer": 0, "byteOffset": off, "byteLength": len(b)}
    if target: vw["target"] = target
    views.append(vw); off += len(b) + pad; return len(views) - 1
def add_acc(arr, ctype, typ, target, minmax=False):
    vi = add_view(arr, target)
    a = {"bufferView": vi, "componentType": ctype, "count": int(arr.shape[0]), "type": typ}
    if minmax: a["min"] = arr.min(0).tolist(); a["max"] = arr.max(0).tolist()
    accessors.append(a); return len(accessors) - 1
tot_tris = 0
for cr in range(CH):
    for cc in range(CH):
        r0, c0 = cr * Q, cc * Q
        rr, cc_ = np.mgrid[r0:r0 + Q + 1, c0:c0 + Q + 1]
        x = M["min_x"] + cc_ * SP; z = M["min_z"] + rr * SP; y = Y[rr, cc_]
        pos = np.dstack([x, y, z]).reshape(-1, 3); nor = Nn[rr, cc_].reshape(-1, 3)
        uv = np.dstack([(cc_ + 0.5) / W, (rr + 0.5) / H]).reshape(-1, 2)
        n = Q + 1; idx = np.arange(n * n).reshape(n, n)
        a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, :-1].ravel(); d = idx[1:, 1:].ravel()
        # CCW seen from +y: (a, c, b), (b, c, d)
        tri = np.c_[a, c, b, b, c, d].reshape(-1, 3)
        # skirt: duplicate border ring 2 m down, facing outward
        ring = np.r_[idx[0, :], idx[1:, -1], idx[-1, -2::-1], idx[-2:0:-1, 0]]
        ring = np.r_[ring, ring[0]]
        base = pos.shape[0]; sp = pos[ring[:-1]].copy(); sp[:, 1] -= SKIRT
        pos = np.vstack([pos, sp]); nor = np.vstack([nor, nor[ring[:-1]]]); uv = np.vstack([uv, uv[ring[:-1]]])
        k = len(ring) - 1; top0 = ring[:-1]; top1 = ring[1:]; bot0 = base + np.arange(k); bot1 = base + (np.arange(k) + 1) % k
        sk = np.r_[np.c_[top0, top1, bot0], np.c_[top1, bot1, bot0]].reshape(-1, 3)
        # ring walks clockwise seen from above (N edge west->east, E edge north->south...) so this winding faces outward
        tri = np.vstack([tri, sk]); tot_tris += tri.shape[0]
        # recentre vertices on the chunk so the node carries the translation (better culling/LOD + float precision)
        ctr = np.array([x.mean(), 0.0, z.mean()])
        pos = (pos - ctr).astype(np.float32)
        ia = add_acc(tri.astype(np.uint16).ravel(), 5123, "SCALAR", 34963)
        pa = add_acc(pos, 5126, "VEC3", 34962, True); na = add_acc(nor.astype(np.float32), 5126, "VEC3", 34962)
        ua = add_acc(uv.astype(np.float32), 5126, "VEC2", 34962)
        meshes.append({"name": f"terrain_r{cr}_c{cc}", "primitives": [{"attributes": {"POSITION": pa, "NORMAL": na, "TEXCOORD_0": ua}, "indices": ia, "material": 0}]})
        nodes.append({"name": f"terrain_r{cr}_c{cc}", "mesh": len(meshes) - 1, "translation": ctr.tolist()})
nodes.append({"name": "terrain_valley", "children": list(range(len(nodes)))})
gl = {"asset": {"version": "2.0", "generator": "Graphy 2 terrain_glb.py (ours)"}, "scene": 0,
      "scenes": [{"nodes": [len(nodes) - 1]}], "nodes": nodes, "meshes": meshes,
      "materials": [{"name": "terrain_splat", "pbrMetallicRoughness": {"baseColorFactor": [0.32, 0.36, 0.24, 1], "metallicFactor": 0, "roughnessFactor": 0.95}}],
      "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": off}]}
js = json.dumps(gl, separators=(",", ":")).encode(); js += b" " * ((-len(js)) % 4)
binb = b"".join(bufs)
out = os.path.join(KIT, "terrain", "terrain_valley.glb")
with open(out, "wb") as f:
    f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binb)))
    f.write(struct.pack("<II", len(js), 0x4E4F534A)); f.write(js)
    f.write(struct.pack("<II", len(binb), 0x004E4942)); f.write(binb)
print("wrote", out, os.path.getsize(out) // 1024, "KB; chunks", CH * CH, "tris", tot_tris)
