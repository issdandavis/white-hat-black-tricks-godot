"""Original procedural tiling cloth detail normals (Graphy 2, Dec 11 2026; no outside images).
256x256 tileable, OpenGL (+Y) tangent-space normals:
  cloth_knit_n.png   rib knit (sweaters, hoodies' cuffs, beanies)
  cloth_denim_n.png  2/1 twill diagonal (jeans)
  cloth_jersey_n.png fine cotton jersey (tees, tops)
  cloth_canvas_n.png plain weave (backpack, apron, work pants, caps)
  cloth_leather_n.png pebbled grain + soft creases (leather / vinyl)"""
import numpy as np, os, sys
from PIL import Image
N = 256; out = sys.argv[1] if len(sys.argv) > 1 else "."
y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N
rng = np.random.default_rng(7)
def save(name, h, s):
    h = h - h.mean()
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * s; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * s
    n = np.dstack([-dx, dy, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)).save(os.path.join(out, name))
TAU = 2 * np.pi
# knit: 16 vertical ribs, each rib a column of V-shaped loops
cols = 16; rows = 24
u = (x * cols) % 1.0; v = (y * rows) % 1.0
rib = np.sin(u * np.pi) ** 0.6
loop = 1.0 - np.abs(((v + np.abs(u - 0.5) * 0.9) % 1.0) - 0.5) * 2.0
save("cloth_knit_n.png", rib * 0.7 + loop * rib * 0.5, 6.0)
# denim twill: diagonal ridges (3 over 1), 48 threads
t = (x * 48 + y * 48 / 3.0 * 1.0) % 1.0
tw = np.sin(t * TAU) * 0.5 + 0.5
warp = np.sin(y * 48 * TAU) * 0.15
save("cloth_denim_n.png", tw + warp, 3.0)
# jersey: tiny interlocking v-stitches, 64 x 96
u = (x * 64) % 1.0; v = (y * 96) % 1.0
save("cloth_jersey_n.png", np.sin(u * np.pi) * (1.0 - np.abs(((v + np.abs(u - 0.5)) % 1.0) - 0.5)), 2.0)
# canvas: plain over-under weave, 40 threads
a = np.sin(x * 40 * TAU); b = np.sin(y * 40 * TAU)
cell = np.sign(np.sin(x * 20 * TAU) * np.sin(y * 20 * TAU))
save("cloth_canvas_n.png", np.where(cell > 0, np.abs(np.sin(y * 40 * np.pi)), np.abs(np.sin(x * 40 * np.pi))), 2.5)
# leather: cellular pebble grain + a few long soft creases (all wrap-around)
pts = rng.random((180, 2))
d = np.full((N, N), 9.0, np.float32)
for px, py in pts:
    dx = np.abs(x - px); dx = np.minimum(dx, 1 - dx); dy = np.abs(y - py); dy = np.minimum(dy, 1 - dy)
    d = np.minimum(d, np.sqrt(dx * dx + dy * dy))
grain = -np.sqrt(d) * 3.0
crease = sum(np.exp(-((np.sin((x * k1 + y * k2) * TAU + ph + 0.6 * np.sin(y * TAU * 2 + ph))) ** 2) * 60) * 0.18 for k1, k2, ph in [(1, 2, 0.3), (2, -1, 1.1)])
save("cloth_leather_n.png", grain - crease, 3.0)
print("CLOTH_OK")
