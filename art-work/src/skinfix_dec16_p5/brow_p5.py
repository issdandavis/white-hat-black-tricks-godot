"""Pass 5 brow card texture (Graphy 2). Original code. Soft, feathered natural brows drawn hair by hair:
u = along the brow (0 = medial head, 1 = tail), image top = up. Medial hairs stand up, body hairs lean toward the
tail, top-row hairs lie down into the body, the tail thins out. Mara: clean arch (peak ~65%); Jules: low, straighter.
usage: python3 brow_p5.py <char> <out.png>"""
import sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFilter
CH, OUT = sys.argv[1:3]
W, H = 1024, 256; S = 3
rng = np.random.default_rng(31 if CH == "mara" else 37)
cfg = {"mara": dict(col=(38, 25, 19), col2=(66, 46, 34), arch=0.11, peak=0.66, h0=0.21, hmid=0.18, htail=0.055, n=2300, tilt=18),
       "jules": dict(col=(48, 33, 23), col2=(84, 60, 42), arch=0.04, peak=0.60, h0=0.24, hmid=0.20, htail=0.075, n=2600, tilt=12)}[CH]
def centre(u):  # v (0 = top of image) of the brow centre line
    a = cfg["arch"] * math.exp(-((u - cfg["peak"]) / 0.32) ** 2) - (cfg["arch"] * 0.6 if u > cfg["peak"] else 0) * (max(0.0, u - cfg["peak"]) / (1 - cfg["peak"])) ** 1.5
    return 0.52 - a
def half(u):
    if u < 0.5: return cfg["h0"] + (cfg["hmid"] - cfg["h0"]) * (u / 0.5)
    return cfg["hmid"] + (cfg["htail"] - cfg["hmid"]) * ((u - 0.5) / 0.5) ** 1.2
col_img = Image.new("RGB", (W * S, H * S), cfg["col"])
al = Image.new("L", (W * S, H * S), 0)
d = ImageDraw.Draw(al); dc = ImageDraw.Draw(col_img)
for i in range(cfg["n"]):
    u = rng.beta(1.25, 1.35) * 0.98 + 0.01
    c = centre(u); h = half(u)
    t = rng.normal(0, 0.45); t = max(-1.0, min(1.0, t))     # -1 top .. 1 bottom of the band
    v = c + t * h
    # density falls off softly at the band edges and at the very ends
    keep = math.exp(-(t / 0.85) ** 4) * (0.35 + 0.65 * min(1.0, u / 0.10)) * (0.4 + 0.6 * min(1.0, (1 - u) / 0.12))
    if rng.uniform() > keep: continue
    if u < 0.20 and rng.uniform() < 1.0 - max(0.0, (u - 0.06) / 0.14):      # medial head: upright, easing into the body
        ang = math.radians(72 - u * 160 + rng.normal(0, 10))
    else:
        base = cfg["tilt"] - 10 * u
        ang = math.radians(base + (-22 if t < -0.2 else 6 if t > 0.25 else 0) * abs(t) + rng.normal(0, 7))
        # follow the arch slope
        du = 0.01; sl = (centre(min(1, u + du)) - centre(max(0, u - du))) / (2 * du) * (H / W)
        ang -= math.atan(sl * 1.0)
    L = (0.045 if u > 0.14 else 0.030) * W * (0.7 + 0.6 * rng.uniform()) * (1 - 0.45 * u)
    x0 = u * W; y0 = v * H
    x1 = x0 + math.cos(ang) * L; y1 = y0 - math.sin(ang) * L
    # slight curve: quadratic through a bent midpoint
    mx = (x0 + x1) / 2 + rng.normal(0, 1.0); my = (y0 + y1) / 2 + 1.2
    pts = [((1 - s) ** 2 * x0 + 2 * (1 - s) * s * mx + s * s * x1, (1 - s) ** 2 * y0 + 2 * (1 - s) * s * my + s * s * y1) for s in np.linspace(0, 1, 6)]
    a = int(255 * (0.40 + 0.45 * rng.uniform()) * (0.75 + 0.25 * (1 - abs(t))))
    wpx = S * (1.6 if rng.uniform() < 0.7 else 2.3)
    d.line([(p[0] * S, p[1] * S) for p in pts], fill=a, width=int(round(wpx)))
    shade = cfg["col"] if rng.uniform() < 0.75 else cfg["col2"]
    dc.line([(p[0] * S, p[1] * S) for p in pts], fill=shade, width=int(round(wpx)))
al = al.filter(ImageFilter.GaussianBlur(S * 0.5)).resize((W, H), Image.LANCZOS)
col_img = col_img.resize((W, H), Image.LANCZOS)
# soft underlay so the brow reads as one feathered shape at distance (low alpha, no hard border)
A = np.asarray(al, np.float64) / 255.0
U = np.linspace(0, 1, W)[None, :]; V = np.linspace(0, 1, H)[:, None]
cen = np.array([centre(u) for u in U[0]])[None, :]; hh = np.array([half(u) for u in U[0]])[None, :]
under = np.exp(-((V - cen) / (hh * 0.75)) ** 2) * np.clip(U / 0.08, 0, 1) * np.clip((1 - U) / 0.15, 0, 1) * 0.30
A = np.clip(A + under * (1 - A), 0, 1)
rgba = np.dstack([np.asarray(col_img), (A * 255).astype(np.uint8)])
Image.fromarray(rgba, "RGBA").save(OUT); print("BROW_OK", OUT, round(A.mean(), 3))
