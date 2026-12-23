"""Jules brow card: speckled painted strands -> one clean, defined brow shape with a faint hair grain (pass 4)."""
import sys, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
src, dst = sys.argv[1:3]
im = np.asarray(Image.open(src).convert("RGBA")).astype(np.float64) / 255
a = im[..., 3]; ab = gaussian_filter(a, 6.0)
def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
shape = ss(0.16, 0.40, ab)
na = shape * (0.82 + 0.18 * gaussian_filter(a, 0.8))
out = np.zeros_like(im); out[..., 0] = 0.19; out[..., 1] = 0.125; out[..., 2] = 0.085; out[..., 3] = np.clip(na, 0, 1)
Image.fromarray((out * 255).round().astype(np.uint8), "RGBA").save(dst); print("BROW_OK", dst)
