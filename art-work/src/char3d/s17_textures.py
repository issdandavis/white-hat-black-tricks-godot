"""Tileable/painted textures for Jules's event outfits (all our own, CC0). python3 s17_textures.py (run from art-work/)."""
import numpy as np, math, os
from PIL import Image, ImageDraw, ImageFilter
O = "characters/3d/textures/outfits"; os.makedirs(O, exist_ok=True); rng = np.random.default_rng(5)
def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
def noise(sz, k, amp):
    a = rng.normal(0, 1, (sz, sz)); im = Image.fromarray(((a * 40 + 128).clip(0, 255)).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k)); b = np.array(im, float) - 128
    return b / (b.std() + 1e-6) * amp
def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f"{O}/{n}.png")
# bedsheet: cream cotton, one pale-blue stripe per tile (tile is 8 cm tall), fine weave noise
S = 512; a = np.zeros((S, S, 3), float); a[:] = hexc("#F3EFE6")
yy = np.arange(S)[:, None] / S; stripe = np.exp(-((yy - 0.5) / 0.09) ** 6)   # flat-top band
a = a * (1 - 0.85 * stripe[..., None]) + np.array(hexc("#BFD3EA")) * 0.85 * stripe[..., None]
weave = (np.sin(np.arange(S)[None, :] * 2 * math.pi * 64 / S) + np.sin(np.arange(S)[:, None] * 2 * math.pi * 64 / S)) * 1.6
a += weave[..., None] + noise(S, 1.2, 2.2)[..., None] + noise(S, 14, 3.0)[..., None]; save(a, "bedsheet")
# tee knit
a = np.zeros((256, 256, 3), float); a[:] = hexc("#7F8AA0"); a += (np.sin(np.arange(256)[None, :] * 2 * math.pi * 32 / 256) * 2.2)[..., None] + noise(256, 1, 2.0)[..., None]; save(a, "tee_slate")
# foam: grey, fine closed-cell speckle
a = np.zeros((256, 256, 3), float); a[:] = hexc("#B9BEC6"); a += noise(256, 0.8, 5)[..., None] + noise(256, 6, 3)[..., None]; save(a, "foam")
# cuirass (cylindrical UV: u=angle, front at u=0.5, v = z metres): grey foam, 3 duct-tape bands, coral tabard stripe, gold chevron
W, H = 1024, 1024; a = np.zeros((H, W, 3), float); a[:] = hexc("#B9BEC6"); a += noise(1024, 0.9, 4.5)[..., None]; im = Image.fromarray(a.clip(0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
# V is z in metres ~ [1.10..1.45] -> we use v=(z-1.0)*1.0 so texture rows map 0..1 m; draw bands at z=1.20,1.29,1.38
for z in (1.20, 1.29, 1.38):
    y = int((1 - (z - 1.0)) * H); d.rectangle((0, y - 22, W, y + 22), fill=hexc("#6D737C")); d.line((0, y - 22, W, y - 22), fill=hexc("#555B63"), width=3)
d.rectangle((int(W * 0.5 - 38), 0, int(W * 0.5 + 38), H), fill=hexc("#D8456A"))
cy = int((1 - (1.34 - 1.0)) * H); d.polygon([(W // 2 - 40, cy - 16), (W // 2, cy + 8), (W // 2 + 40, cy - 16), (W // 2 + 22, cy - 22), (W // 2, cy - 6), (W // 2 - 22, cy - 22)], fill=hexc("#FFC933"))
a = np.array(im, float); a += noise(1024, 0.8, 2.5)[..., None]; save(a, "cuirass")
# shield face (planar UV 0..1): cardboard, rings, coral emblem
S = 512; im = Image.new("RGB", (S, S), hexc("#B98A55")); d = ImageDraw.Draw(im)
for r, c in ((250, "#9A6E3E"), (232, "#B98A55"), (170, "#A67A48"), (160, "#B98A55")): d.ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), fill=hexc(c))
d.polygon([(S / 2 - 70, S / 2 - 70), (S / 2, S / 2 + 6), (S / 2 + 70, S / 2 - 70), (S / 2 + 40, S / 2 - 80), (S / 2, S / 2 - 36), (S / 2 - 40, S / 2 - 80)], fill=hexc("#D8456A"))
d.polygon([(S / 2 - 22, S / 2 - 14), (S / 2, S / 2 + 56), (S / 2 + 22, S / 2 - 14)], fill=hexc("#D8456A"))
a = np.array(im, float); yy = np.arange(S)[:, None]; a += (np.sin(yy * 2 * math.pi * 40 / S) * 4)[..., None] + noise(S, 1.0, 4)[..., None]; save(a, "shield_face")
# sci-fi suit: navy, faint micro-weave
a = np.zeros((256, 256, 3), float); a[:] = hexc("#1F2A44"); a += ((np.sin(np.arange(256)[None, :] * 2 * math.pi * 48 / 256) + np.sin(np.arange(256)[:, None] * 2 * math.pi * 48 / 256)) * 2.0)[..., None] + noise(256, 1, 1.6)[..., None]; save(a, "suit_navy")
print("textures ok")
