"""v3 hair card textures (numpy + PIL, ours). Per character an atlas of 4 card variants (each 512x1024, root at the bottom),
drawn strand by strand at 3x supersampling:
  <ch>_hair_cards_rgba.png    colour (root darker than the tip, per-strand variation) + alpha
  <ch>_hair_cards_normal.png  tangent-space normal from a strand height field (round strands, grooves between them)
  <ch>_hair_cards_flow.png    anisotropy flow map: RG = strand direction in UV space (0.5 = 0), B = strength; for Godot's
                              anisotropy_flowmap and the Cycles anisotropic rotation
usage: python3 gen_hair_textures_v3.py jules|mara|theo"""
import numpy as np, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../characters/3d/textures")
CH = sys.argv[1] if len(sys.argv) > 1 else "jules"
S = 3; CW, CHH = 512, 1024
STYLE = {
    # short coily hair: many short curled strands, near-black brown with a faint warm lift at the tips
    "jules": dict(n=2400, len=(0.16, 0.5), coil=(14, 26), freq=18.0, width=(0.9, 1.6), spread=0.35,
                  root=(14, 11, 9), tip=(46, 34, 26), vary=0.25),
    # long hair pulled back to a bun: dark brown for most of the length, muted cherry only at the tips (Peyton, Dec 4)
    "mara": dict(n=1400, len=(0.75, 1.0), coil=(1.5, 4), freq=4.0, width=(0.9, 1.6), spread=0.06,
                 root=(28, 18, 14), tip=(78, 28, 32), vary=0.16, tip_start=0.78),
    # Theo: long loose hair, near-black, gentle wave, a faint warm lift at the ends (no dye, no accent colour)
    "theo": dict(n=2300, len=(0.80, 1.0), coil=(2.5, 7), freq=6.0, width=(0.9, 1.6), spread=0.07,
                 root=(17, 14, 12), tip=(62, 47, 38), vary=0.34, tip_start=0.45),
}[CH]
def strands(seed):
    r = random.Random(seed)
    W, H = CW * S, CHH * S
    col = Image.new("RGB", (W, H), (0, 0, 0)); a = Image.new("L", (W, H), 0); hgt = Image.new("L", (W, H), 0)
    flow = Image.new("RGB", (W, H), (128, 255, 0)); cov = Image.new("L", (W, H), 0); dv = ImageDraw.Draw(cov)
    dc, da, dh, df = ImageDraw.Draw(col), ImageDraw.Draw(a), ImageDraw.Draw(hgt), ImageDraw.Draw(flow)
    st = STYLE
    for _ in range(st["n"]):
        x = r.uniform(0.06, 0.94) * W; y = H * r.uniform(0.86, 1.0)
        edge = abs(x / W - 0.5) * 2
        L = H * r.uniform(*st["len"]) * (1 - 0.5 * edge ** 2)
        ang = -math.pi / 2 + r.uniform(-st["spread"], st["spread"]) + (x / W - 0.5) * st["spread"]
        rad = r.uniform(*st["coil"]) * S; ph = r.uniform(0, 6.28); w0 = r.uniform(*st["width"]) * S
        g = 1 + r.uniform(-st["vary"], st["vary"])
        steps = 60; pts = []
        for i in range(steps + 1):
            t = i / steps
            cx = x + math.cos(ang) * L * t + math.cos(ph + t * st["freq"]) * rad * (0.4 + t)
            cy = y + math.sin(ang) * L * t + math.sin(ph + t * st["freq"]) * rad * 0.6 * (0.4 + t)
            pts.append((cx, cy))
        for i in range(steps):
            t = i / steps
            ts = st.get("tip_start", 0.0)
            u = 0.0 if t <= ts else (t - ts) / max(1e-6, 1.0 - ts)
            c = tuple(int(min(255, (st["root"][k] + (st["tip"][k] - st["root"][k]) * (u ** 1.15)) * g)) for k in range(3))
            wd = max(1, int(w0 * (1 - 0.6 * t)))
            dx, dy = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]; ln = math.hypot(dx, dy) + 1e-9
            # UV space: u right, v up (image y down) -> flip y
            fx, fy = dx / ln, -dy / ln
            if fy < 0: fx, fy = -fx, -fy      # direction, not sign: keep it pointing root -> tip-ish (up)
            dc.line([pts[i], pts[i + 1]], fill=c, width=wd); dv.line([pts[i], pts[i + 1]], fill=255, width=wd)
            da.line([pts[i], pts[i + 1]], fill=int(255 * (1 - 0.7 * t ** 1.5)), width=wd)
            dh.line([pts[i], pts[i + 1]], fill=int(150 + 100 * r.random()), width=max(1, wd // 2 + 1))
            df.line([pts[i], pts[i + 1]], fill=(int(128 + 127 * fx), int(128 + 127 * fy), 255), width=wd + S)
    hgt = hgt.filter(ImageFilter.GaussianBlur(S * 0.9))
    out = [im.resize((CW, CHH), Image.LANCZOS) for im in (col, a, hgt, cov)]
    out.append(flow.resize((CW, CHH), Image.NEAREST))
    return out
atl = {k: Image.new(m, (CW * 4, CHH), c) for k, m, c in (("col", "RGB", (0, 0, 0)), ("a", "L", 0), ("h", "L", 0), ("cov", "L", 0), ("f", "RGB", (128, 255, 0)))}
for i in range(4):
    c, a, h, cv, f = strands(101 + i + (0 if CH == "jules" else 50))
    for k, im in zip(("col", "a", "h", "cov", "f"), (c, a, h, cv, f)): atl[k].paste(im, (i * CW, 0))
COV = np.asarray(atl["cov"]).astype(np.float32) / 255.0
A = np.asarray(atl["a"]).astype(np.float32) / 255.0
C = np.asarray(atl["col"]).astype(np.float32)
# un-premultiply the anti-aliased colour, then bleed strand colour into the empty area (no light fringe at the alpha edge)
base = np.array(STYLE["root"], np.float32) * 0.5 + np.array(STYLE["tip"], np.float32) * 0.5
Cu = np.where(COV[..., None] > 0.05, C / np.maximum(COV[..., None], 0.05), base)   # colour was drawn opaque: divide by its own coverage
Cu = np.clip(Cu, 0, 255)
rgba = np.dstack([Cu, A * 255]).astype(np.uint8)
Image.fromarray(rgba, "RGBA").save(os.path.join(D, f"{CH}_hair_cards_rgba.png"))
Hh = np.asarray(atl["h"]).astype(np.float32) / 255.0
gy, gx = np.gradient(Hh)
k = 3.0; nx, ny, nz = -gx * k, gy * k, np.ones_like(Hh)
n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2); nrm = np.dstack([nx / n, ny / n, nz / n]) * 0.5 + 0.5
Image.fromarray((nrm * 255).astype(np.uint8), "RGB").save(os.path.join(D, f"{CH}_hair_cards_normal.png"))
F = np.asarray(atl["f"]).copy(); F[..., 2] = (A * 255).astype(np.uint8)   # strength = coverage
Image.fromarray(F, "RGB").save(os.path.join(D, f"{CH}_hair_cards_flow.png"))
print("WROTE", CH, "hair cards rgba/normal/flow", atl["col"].size, "coverage", round(float(A.mean()), 3))
