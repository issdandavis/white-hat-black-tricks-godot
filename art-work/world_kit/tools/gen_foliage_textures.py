"""Procedural (ours) foliage card textures, RGBA with alpha-cut silhouettes and edge-dilated colour (no halos).
fir_spray.png (Douglas fir branch spray), alder_leaves.png (leaf cluster), fern_frond.png (sword fern frond),
plus *_nrm.png soft normal maps. Ours (project), no external sources."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures", "foliage"); os.makedirs(OUT, exist_ok=True)
SS = 2048; FIN = 512
def col(c, j=0.0):
    return tuple(int(max(0, min(255, (v + random.uniform(-j, j)) * 255))) for v in c) + (255,)
def finish(img, name, height=None):
    img = img.resize((FIN, FIN), Image.LANCZOS)
    a = np.asarray(img).astype(np.float32) / 255
    rgb = a[..., :3]; al = a[..., 3]
    # dilate colour into transparent area
    m = al > 0.3; rr = rgb.copy(); filled = m.copy()
    for _ in range(24):
        acc = np.zeros_like(rr); cnt = np.zeros(al.shape)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            sh = np.roll(np.roll(rr * filled[..., None], dy, 0), dx, 1); sc = np.roll(np.roll(filled, dy, 0), dx, 1)
            acc += sh; cnt += sc
        new = (~filled) & (cnt > 0); rr[new] = acc[new] / cnt[new, None]; filled |= new
    rr[~filled] = rgb[m].mean(0) if m.any() else 0.2
    out = np.dstack([rr, al]); Image.fromarray((out * 255).astype(np.uint8), "RGBA").save(os.path.join(OUT, name + ".png"))
    # normal map from a blurred alpha "height" (cards read rounded instead of flat)
    hgt = np.asarray(Image.fromarray((al * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
    gy, gx = np.gradient(hgt); s = 2.5
    n = np.dstack([-gx * s, gy * s, np.ones_like(hgt)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8), "RGB").save(os.path.join(OUT, name + "_nrm.png"))
    print("wrote", name)

# ---------- Douglas fir spray: main twig bottom->top, alternate side twigs, short flat needles ----------
random.seed(11); img = Image.new("RGBA", (SS, SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
def twig(x0, y0, ang, length, width, depth):
    pts = []; x, y = x0, y0
    for i in range(24):
        ang += random.uniform(-0.03, 0.03); x += math.cos(ang) * length / 24; y -= math.sin(ang) * length / 24; pts.append((x, y))
    d.line([(x0, y0)] + pts, fill=col((0.24, 0.17, 0.1), 0.03), width=int(width))
    for i, (px, py) in enumerate(pts):
        t = i / len(pts); nl = (40 if depth < 2 else 52) * (1 - 0.5 * t) + 10
        for s in (-1, 1):
            for k in range(2):
                a2 = ang + s * (1.05 + random.uniform(-0.25, 0.25)) + k * s * 0.15
                tip = (0.30, 0.44, 0.13) if t > 0.72 else (0.13, 0.22, 0.075)
                c = col(tip, 0.035)
                d.line([(px, py), (px + math.cos(a2) * nl, py - math.sin(a2) * nl)], fill=c, width=7)
        if depth > 0 and i % 3 == 1 and t < 0.85:
            for s in (-1, 1):
                if random.random() < 0.9: twig(px, py, ang + s * random.uniform(0.75, 1.05), length * (0.5 - 0.34 * t), width * 0.6, depth - 1)
twig(SS / 2, SS - 40, math.pi / 2, SS * 0.86, 14, 2)
finish(img, "fir_spray")

# ---------- red alder leaves: ovate, doubly serrate, on a few twigs ----------
random.seed(5); img = Image.new("RGBA", (SS, SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
def leaf(cx, cy, ang, L):
    W = L * 0.62; pts = []
    for i in range(41):
        t = i / 40; th = t * math.pi
        r = math.sin(th) ** 0.9 * (1 + 0.05 * math.sin(t * 60))     # serration
        x = (t - 0.5) * L; y = r * W / 2 * (1.08 - 0.3 * t)
        pts.append((x, y))
    poly = pts + [(x, -y) for x, y in reversed(pts)]
    ca, sa = math.cos(ang), math.sin(ang)
    P = [(cx + x * ca - y * sa, cy - (x * sa + y * ca)) for x, y in poly]
    base = random.choice([(0.18, 0.32, 0.09), (0.22, 0.36, 0.1), (0.15, 0.27, 0.08), (0.26, 0.38, 0.12)])
    d.polygon(P, fill=col(base, 0.025))
    tip = (cx + L / 2 * ca, cy - L / 2 * sa); bse = (cx - L / 2 * ca, cy + L / 2 * sa)
    d.line([bse, tip], fill=col((base[0] + 0.1, base[1] + 0.1, base[2] + 0.05)), width=5)
    for k in range(1, 9):
        t = k / 9 - 0.5
        mx, my = cx + t * L * ca, cy - t * L * sa
        for s in (-1, 1):
            a2 = ang + s * 0.85; ln = W * 0.42 * math.sin((t + 0.5) * math.pi)
            d.line([(mx, my), (mx + math.cos(a2) * ln, my - math.sin(a2) * ln)], fill=col((base[0] + 0.06, base[1] + 0.07, base[2] + 0.03)), width=3)
for tw in range(4):
    x0, y0 = SS * (0.3 + 0.13 * tw), SS - 30; a = math.pi / 2 + random.uniform(-0.5, 0.5); x, y = x0, y0
    for i in range(9):
        nx_, ny_ = x + math.cos(a) * 190, y - math.sin(a) * 190
        d.line([(x, y), (nx_, ny_)], fill=col((0.32, 0.26, 0.2)), width=10)
        for s in (-1, 1):
            la = a + s * random.uniform(0.6, 1.2); L = random.uniform(300, 420)
            leaf(nx_ + math.cos(la) * L * 0.55, ny_ - math.sin(la) * L * 0.55, la, L)
        x, y = nx_, ny_; a += random.uniform(-0.25, 0.25)
finish(img, "alder_leaves")

# ---------- western sword fern frond: rachis bottom->top, alternate lanceolate pinnae ----------
random.seed(3); img = Image.new("RGBA", (SS, SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
x0, y0 = SS / 2, SS - 20; top = 40
d.line([(x0, y0), (x0, top)], fill=col((0.2, 0.28, 0.1)), width=16)
n = 26
for i in range(n):
    t = i / n; y = y0 - 140 - t * (y0 - 140 - top)
    L = (SS * 0.40) * (math.sin(min(1, (t + 0.12)) * math.pi) ** 0.5) * (1 - 0.55 * t)
    for s in (-1, 1):
        ys = y + s * 12
        W = L * 0.085; ang = 0.32
        pts = []
        for k in range(21):
            u = k / 20; ww = W * math.sin(u * math.pi) ** 0.7 * (1 - 0.3 * u) + (6 * (k % 2) if u > 0.1 else 0)
            pts.append((u * L, ww))
        poly = pts + [(x, -w * 0.8) for x, w in reversed(pts)]
        ca, sa = math.cos(ang), math.sin(ang)
        base = (0.13 + 0.05 * t, 0.26 + 0.07 * t, 0.07 + 0.02 * t)
        P = [(x0 + s * (px * ca - py * sa), ys - (px * sa + py * ca)) for px, py in poly]
        d.polygon(P, fill=col(base, 0.02))
        d.line([(x0, ys), (x0 + s * L * ca, ys - L * sa)], fill=col((base[0] + 0.08, base[1] + 0.08, base[2] + 0.03)), width=4)
finish(img, "fern_frond")
