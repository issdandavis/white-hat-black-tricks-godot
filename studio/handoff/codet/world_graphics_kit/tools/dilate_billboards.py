"""Edge-dilate billboard colour into transparent pixels (no mip halos). Run after bake_billboards.py. Ours."""
import numpy as np, os
from PIL import Image
from scipy import ndimage as ndi
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "props", "textures")
for p in ["fir_a", "fir_b", "alder"]:
    f = os.path.join(D, p + "_billboard.png"); a = np.asarray(Image.open(f)).astype(np.float32) / 255
    m = a[..., 3] > 0.5; idx = ndi.distance_transform_edt(~m, return_distances=False, return_indices=True)
    Image.fromarray((np.dstack([a[..., :3][idx[0], idx[1]], a[..., 3]]) * 255).astype(np.uint8), "RGBA").save(f)
