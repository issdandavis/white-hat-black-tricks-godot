"""offline point-splat preview (front + side) of baby skull/pose, no Blender needed"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
from np_stage import *
_src = open('baby_growth.py').read()
exec(_src.split("BONE_PLACEHOLDER")[0] if "BONE_PLACEHOLDER" in _src else _src)

def splat(stage, view, size=(360, 520), frame=None):
    W, Hh = size
    im = Image.new('RGB', size, (60, 64, 72)); px = im.load()
    allp = np.vstack(list(stage.values()))
    if view == 'front':
        u, v, d = allp[:, 0], allp[:, 2], allp[:, 1]
    else:
        u, v, d = -allp[:, 1], allp[:, 2], allp[:, 0]
    if frame is None:
        cu = 0.5 * (u.min() + u.max()); span = max(v.max() - v.min(), (u.max() - u.min()) * Hh / W) * 1.12
        frame = (cu, v.min() - 0.04 * span, span)
    cu, v0, span = frame
    sc = Hh / span
    x = (W / 2 + (u - cu) * sc).astype(int); y = (Hh - (v - v0) * sc).astype(int)
    dn = (d - d.min()) / (np.ptp(d) + 1e-9)
    zb = np.full((Hh, W), -1e9)
    for dx in (0, 1):
        for dy in (0, 1):
            xx = x + dx; yy = y + dy
            ok = (xx >= 0) & (xx < W) & (yy >= 0) & (yy < Hh)
            np.maximum.at(zb, (yy[ok], xx[ok]), dn[ok])
    m = zb > -1e8
    sh = (200 + 40 * zb[m]).astype(np.uint8)
    A = np.asarray(im).copy()
    A[m] = np.stack([sh, (sh * 0.95).astype(np.uint8), (sh * 0.82).astype(np.uint8)], 1)
    im = Image.fromarray(A)
    return im

ages = [float(a) for a in os.environ.get('AGES','-0.5,0,0.75,1.5').split(',')]
views = os.environ.get('VIEW','both')
tiles = []
for a in ages:
    st, s_, H = stage_np(N, a)
    before = {k: v.copy() for k, v in st.items()}
    inf = morph_skull(st, a); pi = pose_baby(st, a)
    m = measure(st)
    print(a, {k: round(float(v), 3) for k, v in inf.items()}, pi, {k: round(v, 3) for k, v in m.items()})
    if views == 'both': tiles += [splat(before, 'front'), splat(st, 'front'), splat(st, 'side')]
    else: tiles += [splat(st, views)]
W = sum(t.width for t in tiles)
S = Image.new('RGB', (W, tiles[0].height), (0, 0, 0)); x = 0
for t in tiles: S.paste(t, (x, 0)); x += t.width
S.save(os.environ.get('OUTP', 'preview_%s.png' % '_'.join(str(a) for a in ages)))
