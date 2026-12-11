"""Painted mountain backdrop (punch list #16): 3 seamless layers 4096x512 RGBA + 3 golden-hour rim masks. Our own procedural art (numpy + Pillow).
A neutral 'Olympic-range-style' ridgeline, not a copy of any real photo. Layers wrap left-to-right, so they work on a billboard ring.
Colours are tuned for noon; Gamer Grok can tint with `modulate` for dawn / golden / blue hour. Rim masks are white-on-alpha: add them with a warm tint at golden hour."""
import numpy as np, os
from PIL import Image, ImageFilter
OUT = "/workspace/college-hacker-game/art-work/backdrops"; os.makedirs(OUT, exist_ok=True)
W, H = 4096, 512
def ridge(seed, base, amp, harmonics, sharp):
    rng = np.random.default_rng(seed); x = np.arange(W) / W; h = np.zeros(W)
    for k in range(1, harmonics + 1):
        f = int(round(2 ** (k * 0.62))) + (k % 3); a = 1 / k ** 1.15
        h += a * np.sin(2 * np.pi * (f * x) + rng.uniform(0, 6.28)) * (1 if k < 3 else 1)
        h += 0.55 * a * np.abs(np.sin(2 * np.pi * (int(round(f * 1.37)) * x) + rng.uniform(0, 6.28)))   # ridged part makes peaks
    h = (h - h.min()) / np.ptp(h); h = h ** sharp
    return base + amp * h        # pixel height above the bottom of the layer
def wrap_blur(a, sigma):
    """gaussian blur along the ridge that wraps left-to-right (keeps the layer seamless)"""
    r = int(sigma * 4); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    ext = np.concatenate([a[-r:], a, a[:r]]); return np.convolve(ext, k, mode="valid")
def tile_noise(seed, scale):
    """value noise that wraps left-to-right: the grid is extended by its first columns before resizing, then cropped"""
    rng = np.random.default_rng(seed); gw = W // scale; g = rng.normal(size=(H // scale + 1, gw)); ge = np.concatenate([g, g[:, :3]], axis=1)
    im = Image.fromarray(((ge - ge.min()) / np.ptp(ge) * 255).astype(np.uint8)).resize(((gw + 3) * scale, H), Image.BICUBIC)
    return np.asarray(im)[:, :W].astype(float) / 255

def layer(name, seed, base, amp, harm, sharp, top_rgb, bottom_rgb, haze_rgb, snow=0.0, tree=0.0):
    hh = wrap_blur(ridge(seed, base, amp, harm, sharp), 1.6)   # the abs(sin) ridges have cusps: round them a little
    y = (H - 1 - np.arange(H))[:, None]            # height above bottom for each row
    rowh = hh[None, :]
    inside = y <= rowh                              # below the ridge
    depth = np.clip((rowh - y) / np.maximum(rowh, 1), 0, 1)   # 0 at ridge top -> 1 at bottom
    n1 = tile_noise(seed + 1, 6); n2 = tile_noise(seed + 2, 24)
    # shear the noise diagonally (rows shifted) so shading reads as slanted facets, not vertical streaks
    n1 = np.stack([np.roll(n1[r], int(r * 1.3)) for r in range(H)]); n2 = np.stack([np.roll(n2[r], int(-r * 0.9)) for r in range(H)])
    # slope shading from the left: ridges that rise to the right are lit
    # slope shading from a SMOOTHED slope: the raw slope jumps at every cusp of the ridge and printed vertical bands down the layer (fixed Dec 4, evening)
    sl = np.clip(wrap_blur(np.gradient(hh), 14.0) * 7, -1, 1)[None, :]
    col = np.zeros((H, W, 3))
    top = np.array(top_rgb) / 255; bot = np.array(bottom_rgb) / 255; haze = np.array(haze_rgb) / 255
    t = np.clip(depth * 1.2, 0, 1)[..., None]
    col = top * (1 - t) + bot * t
    shade = 1 + 0.07 * sl[..., None] * (1 - depth[..., None]) ** 4 + 0.22 * (n1[..., None] - 0.5) + 0.20 * (n2[..., None] - 0.5)
    col = col * shade
    if snow > 0:      # snow caps on the high peaks: bright where the ridge is far above its mean and near the top
        hi = np.clip((rowh - (base + amp * 0.45)) / (amp * 0.55), 0, 1)
        sn = np.clip(1 - depth * 5.0, 0, 1) * hi * np.clip(0.75 + 0.5 * (n1 - 0.5), 0, 1)
        col = col * (1 - sn[..., None] * snow) + np.array([0.95, 0.96, 0.98]) * sn[..., None] * snow
    if tree > 0:      # little fir-tree edge texture at the ridge: dark jagged fringe
        fr = np.clip(1 - depth * 18, 0, 1) * (n1 > 0.5) * tree
        col = col * (1 - 0.35 * fr[..., None])
    # atmospheric haze: stronger toward the bottom (valley mist) so layers melt into the sky colour
    hz = np.clip(depth ** 1.6 * 0.85, 0, 0.85)[..., None]
    col = col * (1 - hz) + haze * hz
    alpha = inside.astype(float)
    # soft ridge edge and a bottom fade so stacked layers blend
    edge = np.clip((rowh - y) / 1.8, 0, 1); alpha = np.minimum(alpha, edge) * np.clip((H - 1 - (H - 1 - y)) / 1.0, 0, 1)
    alpha *= np.clip((y - 0) / 70.0, 0, 1)         # fade the last ~70 px (base) to nothing
    out = np.dstack([np.clip(col, 0, 1), alpha])
    Image.fromarray((out * 255).astype(np.uint8), "RGBA").save(f"{OUT}/mountains_{name}_4096x512.png")
    # rim mask: white-on-alpha, a 5 px soft band under the ridge line (lit edge at golden hour)
    rim = np.clip(1 - (rowh - y) / 6.0, 0, 1) * inside * np.clip(0.55 + 0.9 * sl, 0, 1)
    Image.fromarray(np.dstack([np.full((H, W, 3), 255, np.uint8), (rim * 255).astype(np.uint8)]), "RGBA").filter(ImageFilter.GaussianBlur(0.8)).save(f"{OUT}/mountains_{name}_rim_4096x512.png")
layer("far", 11, 230, 150, 7, 1.15, (170, 186, 206), (190, 205, 222), (214, 224, 236), snow=0.85)
layer("mid", 23, 150, 150, 8, 1.0, (92, 120, 146), (128, 156, 178), (190, 206, 220), snow=0.35)
layer("near", 37, 60, 130, 9, 1.0, (44, 74, 80), (70, 104, 104), (150, 172, 176), tree=0.9)
# preview strip composited over a sky gradient (for the README picture only)
sky = np.zeros((H, W, 3)); g = np.linspace(0, 1, H)[:, None, None]; sky[:] = np.array([0.52, 0.70, 0.90]) * (1 - g) + np.array([0.98, 0.90, 0.78]) * g
im = Image.fromarray((sky * 255).astype(np.uint8)).convert("RGBA")
for n in ("far", "mid", "near"): im.alpha_composite(Image.open(f"{OUT}/mountains_{n}_4096x512.png"))
rim = Image.open(f"{OUT}/mountains_far_rim_4096x512.png")
im.convert("RGB").save(f"{OUT}/MOUNTAINS_PREVIEW.png"); print("mountains ok")
