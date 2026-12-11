"""terrain/water.glb: creek ribbons (following the carved bed, monotonic downhill) + the wetland pond disc.
Reads data/features.json + terrain/valley_heightmap.r16. Ours (project)."""
import json, os, math, numpy as np
from scipy import ndimage as ndi
from gltf_min import GLB
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
M = json.load(open(os.path.join(KIT, "terrain", "heightmap_meta.json"))); FE = json.load(open(os.path.join(KIT, "data", "features.json")))
W, H, SP = M["width"], M["height"], M["spacing_m"]
Y = M["min_elevation_m"] + np.fromfile(os.path.join(KIT, "terrain", "valley_heightmap.r16"), "<u2").reshape(H, W) / 65535.0 * (M["max_elevation_m"] - M["min_elevation_m"])
from PIL import Image
MK = np.asarray(Image.open(os.path.join(KIT, "terrain", "terrain_masks.png"))).astype(np.float32) / 255
bed = ndi.minimum_filter(Y, size=3)
def samp(A, x, z):
    c = (np.asarray(x) - M["min_x"]) / SP; r = (np.asarray(z) - M["min_z"]) / SP
    return ndi.map_coordinates(A, [np.atleast_1d(r), np.atleast_1d(c)], order=1, mode="nearest")
g = GLB(); mat = g.material("water", (0.08, 0.1, 0.08, 0.7), 0.05, blend=True)
amax = math.log(FE["creek_acc_max"]); amin = math.log(FE["creek_acc_threshold"])
P, Nn, UV, T = [], [], [], []; nv = 0
wet = FE["wetland"]
SEA = FE.get("sea", {}).get("y") if isinstance(FE.get("sea"), dict) else FE.get("sea")
for cr in FE["creeks"]:
    xz = np.array(cr["xz"]); aa = np.array(cr["acc"])
    if len(xz) < 4: continue
    la = np.clip((np.log(aa) - amin) / (amax - amin), 0, 1)
    yb = samp(bed, xz[:, 0], xz[:, 1])
    depth = 1.2 + 3.2 * la
    yw = yb + 0.12 + 0.18 * depth
    yw = np.minimum.accumulate(yw)                         # never flows uphill
    half = 1.1 + 2.6 * la
    skip = (samp(MK[..., 1], xz[:, 0], xz[:, 1]) > 0.25) | (samp(MK[..., 0], xz[:, 0], xz[:, 1]) > 0.3)
    skip |= np.hypot(xz[:, 0] - wet["x"], xz[:, 1] - wet["z"]) < wet["radius_m"] * 0.8   # pond covers it
    if SEA is not None: skip |= (yw < SEA + 0.25) | (samp(Y, xz[:, 0], xz[:, 1]) < SEA + 0.1)   # the harbor water plane takes over at the sea
    d = np.gradient(xz, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    side = np.c_[-d[:, 1], d[:, 0]]
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xz, axis=0), axis=1))]
    run = []
    for i in range(len(xz) + 1):
        if i < len(xz) and not skip[i]: run.append(i); continue
        if len(run) >= 3:
            L = xz[run] + side[run] * half[run, None]; R = xz[run] - side[run] * half[run, None]
            k = len(run)
            for j in range(k):
                P += [[L[j, 0], yw[run[j]], L[j, 1]], [R[j, 0], yw[run[j]], R[j, 1]]]; Nn += [[0, 1, 0]] * 2
                UV += [[0, s[run[j]] / 4], [1, s[run[j]] / 4]]
            for j in range(k - 1):
                a, b, c, e = nv + 2 * j, nv + 2 * j + 1, nv + 2 * j + 2, nv + 2 * j + 3
                T += [[a, c, b], [b, c, e]]
            nv += 2 * k
        run = []
P = np.array(P); T = np.array(T)
# fix winding so faces point up
v0, v1, v2 = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]
flip = np.cross(v1 - v0, v2 - v0)[:, 1] < 0; T[flip] = T[flip][:, [0, 2, 1]]
g.mesh("creek_water", P, Nn, UV, T, mat)
POND = SEA is None or wet["water_y"] > SEA + 0.5   # the old marsh pond is under the bay now
# wetland pond: flat disc (terrain above the water line hides the edge; shader fades the shore)
n = 96; R = wet["radius_m"] * 1.15
ang = np.linspace(0, 2 * math.pi, n, endpoint=False)
pos = np.vstack([[0, 0, 0], np.c_[np.cos(ang) * R, np.zeros(n), np.sin(ang) * R]])
tri = np.array([[0, 1 + (i + 1) % n, 1 + i] for i in range(n)])
v0, v1, v2 = pos[tri[:, 0]], pos[tri[:, 1]], pos[tri[:, 2]]
if np.cross(v1 - v0, v2 - v0)[0, 1] < 0: tri = tri[:, [0, 2, 1]]
if POND: g.mesh("wetland_water", pos, np.tile([0, 1, 0], (n + 1, 1)), pos[:, [0, 2]] / 8, tri, mat, (wet["x"], wet["water_y"], wet["z"]))
out = os.path.join(KIT, "terrain", "water.glb"); g.save(out, "water")
print("water.glb creek tris", len(T), "pond tris", len(tri))
