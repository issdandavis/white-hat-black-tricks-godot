"""Soften the side edges and the root end of each hair-card variant (kills the 'shingle' look on wide strips).
usage: python3 hair_edge_fade.py <rgba.png> [columns=4] [side_px=80] [root_px=48]"""
import sys
import numpy as np
from PIL import Image
p = sys.argv[1]; C = int(sys.argv[2]) if len(sys.argv) > 2 else 4
SP = int(sys.argv[3]) if len(sys.argv) > 3 else 80; RP = int(sys.argv[4]) if len(sys.argv) > 4 else 48
a = np.array(Image.open(p).convert("RGBA")).astype(np.float32)
H, W = a.shape[:2]; cw = W // C
x = np.arange(W) % cw; d = np.minimum(x, cw - 1 - x)
side = np.clip(d / SP, 0, 1) ** 0.8
y = np.arange(H); root = np.clip((H - 1 - y) / RP, 0, 1) ** 0.7     # root is at the bottom of the image
a[..., 3] *= side[None, :] * root[:, None]
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(p); print("EDGE FADE", p, a.shape, "side", SP, "root", RP)
