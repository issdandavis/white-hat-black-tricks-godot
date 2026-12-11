"""terrain/scatter_fields.png (same grid as the heightmap): R = distance to trail centreline (m, 0-255),
G = distance to town (road or pad mask > 0.3) (m), B = distance to creek centreline (m). Ours (project)."""
import json, os, numpy as np
from PIL import Image
from scipy import ndimage as ndi
KIT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
M = json.load(open(os.path.join(KIT, "terrain", "heightmap_meta.json"))); FE = json.load(open(os.path.join(KIT, "data", "features.json")))
W, H, SP = M["width"], M["height"], M["spacing_m"]
MK = np.asarray(Image.open(os.path.join(KIT, "terrain", "terrain_masks.png"))).astype(np.float32) / 255
def raster(lines):
    g = np.ones((H, W), bool)
    for L in lines:
        P = np.asarray(L, float)
        for a, b in zip(P[:-1], P[1:]):
            n = int(np.ceil(np.linalg.norm(b - a) / (SP * 0.5))) + 1
            for t in np.linspace(0, 1, n):
                x, z = a + (b - a) * t; c = int(round((x - M["min_x"]) / SP)); r = int(round((z - M["min_z"]) / SP))
                if 0 <= r < H and 0 <= c < W: g[r, c] = False
    return ndi.distance_transform_edt(g) * SP
trail = raster([[[p[0], p[2]] for p in FE["trail"]["points_xyz"]]])
town = ndi.distance_transform_edt(~((MK[..., 0] > 0.3) | (MK[..., 1] > 0.3))) * SP
creek = raster([c["xz"] for c in FE["creeks"]])
img = np.dstack([np.clip(trail, 0, 255), np.clip(town, 0, 255), np.clip(creek, 0, 255)]).astype(np.uint8)
Image.fromarray(img, "RGB").save(os.path.join(KIT, "terrain", "scatter_fields.png"))
print("scatter_fields.png", img.shape, "trail<20m px", int((trail < 20).sum()))
