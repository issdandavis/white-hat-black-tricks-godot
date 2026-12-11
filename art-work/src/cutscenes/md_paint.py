"""Moving-day test: the paint-over. 3D render passes (npy) -> painted storybook still.
usage: python3 md_paint.py <tag> <mood> [out_name]      mood: golden | late_golden | evening | night | face
Layers (all saved as PNG, plus a layered .ora for Krita): sky, color (painterly base), shade, lines, extras.
Recipe (see NOTES.md): sky+mountains painted behind -> aerial haze by depth -> Kuwahara brush smoothing -> tone bands + gradient ->
split-tone grade (violet shadows, gold lights) -> ink lines from object-id / depth / normal edges -> glow + light shafts + brush grain.
"""
import sys, os, json, math, zipfile, io
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi

A = "/workspace/college-hacker-game/art-work"; W_ = "/workspace/cs_moving_day_work"
rng = np.random.default_rng(12)

def srgb(x):
    x = np.clip(x, 0, None); return np.clip(np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - 0.055), 0, 1)
def hexf(h):
    h = h.lstrip("#"); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
def lum(c): return c[..., 0] * 0.2126 + c[..., 1] * 0.7152 + c[..., 2] * 0.0722
def blur(a, s):
    return ndi.gaussian_filter(a, sigma=(s, s, 0) if a.ndim == 3 else s)

MOODS = {
    # sky top, sky mid, horizon, haze, shadow tint, light tint, ink
    "golden":      dict(top="#6E8FD8", mid="#F4B0A0", hor="#FFDDA6", haze="#FFC890", shadow="#4B3F8C", light="#FFC568", ink="#2B1F3A", glow=1.0, cloud="#FFB79A", cloud_hi="#FFE4B0"),
    "late_golden": dict(top="#5C74C8", mid="#F08C84", hor="#FFC27A", haze="#FF9E6E", shadow="#483A88", light="#FFA850", ink="#2B1F3A", glow=1.1, cloud="#F58C84", cloud_hi="#FFD090"),
    "evening":     dict(top="#2E3A7A", mid="#7A5AA8", hor="#F0906E", haze="#B0709A", shadow="#2A2A66", light="#FFB060", ink="#241B38", glow=1.35, cloud="#9A6AA8", cloud_hi="#FFA078"),
    "night":       dict(top="#141A44", mid="#2C2A6A", hor="#7A4A8E", haze="#4A3C7E", shadow="#1C2058", light="#FFA45A", ink="#1A1430", glow=1.6, cloud="#3A3A80", cloud_hi="#8A64A8"),
    "face":        dict(top="#FFD87A", mid="#FFB36A", hor="#FF8F7A", haze="#FF9E6E", shadow="#483A88", light="#FFC568", ink="#2B1F3A", glow=1.0, cloud="#FFB79A", cloud_hi="#FFE4B0"),
}

def load(tag):
    P = lambda k: np.load(f"{W_}/passes/{tag}_{k}.npy")
    d = dict(img=P("image"), alpha=P("alpha")[..., 0], depth=P("depth")[..., 0], normal=P("normal")[..., :3], index=P("index")[..., 0].round().astype(int),
             albedo=P("albedo")[..., :3], ddir=P("ddir")[..., :3], dind=P("dind")[..., :3])
    mp = f"{W_}/passes/{tag}_meta.json"
    if os.path.exists(mp): d["meta"] = json.load(open(mp))
    else:
        h = d["alpha"].shape[0]; col = d["alpha"][:, d["alpha"].shape[1] // 2]; sky = np.where(col < 0.5)[0]
        d["meta"] = {"horizon_row": float(sky.max() if len(sky) else h * 0.45), "w": d["alpha"].shape[1], "h": h}
    return d

# ------------------------------------------------------------------ sky, mountains, clouds, gulls
def fbm(h, w, scales=(180, 90, 45, 22), weights=(1, .55, .3, .15), sy=0.38):
    out = np.zeros((h, w), np.float32)
    for s, wt in zip(scales, weights):
        n = rng.random((h, w)).astype(np.float32)
        out += wt * ndi.gaussian_filter(n, (s * sy, s)) * (s ** 0.6) * 0.5
    out -= out.min(); out /= out.max(); return out

def paint_sky(w, h, horizon, mood, sun_xy=None, sun_front=False, wide_mountains=True, show_mountains=True):
    M = MOODS[mood]
    top, mid, hor = hexf(M["top"]), hexf(M["mid"]), hexf(M["hor"])
    y = np.arange(h, dtype=np.float32)[:, None]; hz = float(np.clip(horizon, h * 0.12, h * 0.9))
    t = np.clip(1 - y / hz, 0, 1.2)[..., None]                    # 1 at the top, 0 at the horizon
    a = np.clip(t ** 0.8, 0, 1)
    col = np.where(a < 0.5, hor + (mid - hor) * (a / 0.5), mid + (top - mid) * ((a - 0.5) / 0.5))
    sky = np.broadcast_to(col, (h, w, 3)).copy()
    # horizontal warmth: brighter toward the sun side
    if sun_xy is not None:
        sx, sy = sun_xy; sx = float(np.clip(sx, -w * 0.6, w * 1.6)); sy = float(np.clip(sy, -h * 0.5, hz + h * 0.1))
        xx = np.arange(w, dtype=np.float32)[None, :]
        r = np.sqrt(((xx - sx) / (w * 0.9)) ** 2 + ((y - sy) / (h * 0.8)) ** 2)
        glow = np.exp(-(r ** 1.6) * 3.2)[..., None] * MOODS[mood]["glow"]
        sky = sky + glow * (hexf(M["light"]) * 0.55 + 0.15) * (0.55 if sun_front else 0.4)
    # clouds: long horizontal brush-shaped puffs, lit underneath, gold rim on the sun side
    cl = fbm(h, w, sy=0.30)
    cl = np.clip((cl - 0.50) * 3.4, 0, 1) * np.clip((hz - y) / (hz * 0.9), 0, 1) ** 0.5 * np.clip(y / (hz * 0.12), 0, 1)
    cl = ndi.gaussian_filter(cl, 2.0)
    # soft cloud shading: light from the sun side (here: upper-left), shadow side tinted
    gy, gx = np.gradient(ndi.gaussian_filter(cl, 6.0))
    lit = np.clip(0.5 + (-gx * 90 - gy * 60), 0, 1)[..., None]
    ccol = hexf(M["cloud"]) * (1 - lit) + hexf(M["cloud_hi"]) * lit
    sky = sky * (1 - cl[..., None] * 0.78) + ccol * cl[..., None] * 0.78
    img = Image.fromarray((np.clip(sky, 0, 1) * 255).astype(np.uint8))
    # mountains (our own procedural backdrops from art-work/backdrops), hanging on the horizon row
    if show_mountains:
        scale = 1.15
        x0 = int(rng.integers(300, 1500))
        for name, lift, tint in (("far", 0.10, 0.55), ("mid", 0.05, 0.35), ("near", 0.0, 0.18)):
            for suffix in ("", "_rim") if mood in ("golden", "late_golden", "face") else ("",):
                m = Image.open(f"{A}/backdrops/mountains_{name}{suffix}_4096x512.png").convert("RGBA")
                m = m.crop((x0, 0, x0 + int(w / scale), 512)).resize((w, int(512 * scale)), Image.LANCZOS)
                arr = np.asarray(m).astype(np.float32) / 255
                if suffix == "":
                    haze = hexf(M["haze"]); arr[..., :3] = arr[..., :3] * (1 - tint) + haze * tint
                    if mood in ("evening", "night"): arr[..., :3] *= (0.55 if mood == "evening" else 0.35)
                arr[..., :3] = np.clip(arr[..., :3], 0, 1)
                top_y = int(hz - m.size[1] * (0.86 - lift * 0.6))
                layer = Image.fromarray((arr * 255).astype(np.uint8), "RGBA")
                img.paste(layer, (0, top_y), layer)
        # ground haze band at the horizon so the mountains sit in the air
        band = np.exp(-(((np.arange(h) - hz) / (h * 0.045)) ** 2)).astype(np.float32)[:, None, None]
        a = np.asarray(img).astype(np.float32) / 255
        a = a * (1 - 0.5 * band) + hexf(M["hor"]) * 0.5 * band
        img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    return np.asarray(img).astype(np.float32) / 255

def gulls(img, w, h, hz, n=5, seed=3, size=1.0, mood="golden"):
    r = np.random.default_rng(seed); im = Image.fromarray((img * 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    ink = tuple(int(255 * c) for c in hexf(MOODS[mood]["ink"]))
    for i in range(n):
        x = r.uniform(0.15, 0.85) * w; y = r.uniform(0.08, 0.5) * hz; s = r.uniform(18, 34) * size * (w / 1920)
        pts = []
        for t in np.linspace(-1, 1, 25):                          # two soft arcs meeting at the body: a painted gull
            yy = y - s * 0.30 * (1 - abs(t)) ** 0.6 * math.sin(abs(t) * math.pi * 0.0 + 1.1) + s * 0.34 * abs(t) ** 2.2 * 0.5 - s * 0.05 * (1 - abs(t))
            pts.append((x + t * s, yy))
        d.line(pts, fill=ink, width=max(3, int(s * 0.12)), joint="curve")
    return np.asarray(im).astype(np.float32) / 255

# ------------------------------------------------------------------ brush filters
def kuwahara(img, r):
    """4-sector Kuwahara: keeps edges, flattens regions into painted patches"""
    L = lum(img)
    size = r + 1
    out = np.zeros_like(img); best = np.full(L.shape, 1e9, np.float32)
    for (oy, ox) in ((0, 0), (0, -r), (-r, 0), (-r, -r)):
        mean = ndi.uniform_filter(img, size=(size, size, 1), mode="nearest", origin=(oy // 2 if False else 0, 0, 0)) if False else None
        # shifted box filters: move the window by shifting the image
        sh = lambda a: np.roll(a, (-oy // 2 if False else (r // 2 if oy == 0 else -(r // 2)), (r // 2 if ox == 0 else -(r // 2))), axis=(0, 1))
        m_ = ndi.uniform_filter(img, size=(size, size, 1), mode="nearest")
        l_ = ndi.uniform_filter(L, size=size, mode="nearest"); l2 = ndi.uniform_filter(L * L, size=size, mode="nearest")
        v_ = l2 - l_ * l_
        m_s, v_s = sh(m_), sh(v_)
        sel = v_s < best
        out[sel] = m_s[sel]; best[sel] = v_s[sel]
    return out

def tone_bands(c, n=6, mix=0.5):
    L = lum(c); Lq = np.floor(L * n + 0.5) / n
    Ls = ndi.gaussian_filter(Lq, 1.6)                      # soften band edges: a flat-plus-gradient look
    k = (Ls / np.maximum(L, 1e-3))[..., None]
    k = np.clip(k, 0.6, 1.5)
    return c * (1 - mix) + np.clip(c * k, 0, 1) * mix

def split_tone(c, shadow, light, amt=0.42, sat=1.12, contrast=1.08):
    L = lum(c)[..., None]
    sh = np.clip(1 - L * 1.8, 0, 1) ** 1.4
    hi = np.clip((L - 0.45) * 2.0, 0, 1)
    c = c * (1 - sh * amt) + (c * shadow * 1.7) * sh * amt           # shadows go violet-blue (never black, art bible §0A)
    c = c * (1 - hi * amt * 0.5) + (c * (light * 0.6 + 0.5)) * hi * amt * 0.5
    g = lum(c)[..., None]; c = g + (c - g) * sat
    c = np.clip((c - 0.5) * contrast + 0.5, 0, 1)
    return c

# ------------------------------------------------------------------ line pass
def lines(d, scale, mood, char_ids=(10, 11, 12, 20), weight=1.0):
    h, w = d["alpha"].shape
    idx = d["index"].copy()
    idx[d["alpha"] < 0.5] = -1                                 # sky is id -1
    dep = np.where(d["alpha"] > 0.5, d["depth"], 1e3); dl = np.log(np.clip(dep, 0.1, 1e3))
    nrm = d["normal"]
    def edge(a, b, f): return f(a, b)
    E = np.zeros((h, w), np.float32); Ec = np.zeros((h, w), np.float32)
    for sy, sx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        i2 = np.roll(idx, (-sy, -sx), (0, 1)); d2 = np.roll(dl, (-sy, -sx), (0, 1)); n2 = np.roll(nrm, (-sy, -sx), (0, 1))
        e_id = (idx != i2).astype(np.float32)
        e_d = (np.abs(dl - d2) > 0.07).astype(np.float32)
        e_n = ((1 - np.sum(nrm * n2, -1)) > 0.22).astype(np.float32) * (d["alpha"] > 0.5)
        E = np.maximum(E, np.maximum(e_d * 0.9, np.maximum(e_n * 0.75, e_id)))
        chars = np.isin(idx, char_ids) | np.isin(i2, char_ids)
        Ec = np.maximum(Ec, e_id * chars + e_d * chars * 0.9)
    # texture / label edges from the albedo (windows, signs, face features): faint, only strong ones
    La = ndi.gaussian_filter(lum(d["albedo"]), 0.8)
    gy, gx = np.gradient(La); ge = np.hypot(gx, gy)
    Et = np.clip((ge - 0.07) * 6, 0, 1) * 0.5 * (d["alpha"] > 0.5)
    base = ndi.binary_dilation(E > 0.5, iterations=max(1, int(round(0.9 * scale * weight)))).astype(np.float32)
    ch = ndi.binary_dilation(Ec > 0.5, iterations=max(1, int(round(2.0 * scale * weight)))).astype(np.float32)
    ln = np.maximum(base, ch)
    ln = np.maximum(ln, Et)
    ln = ndi.gaussian_filter(ln, 0.65 * scale)
    # lines thin and fade with distance (Sable's lesson: outlines help depth when they fade)
    fade = np.clip(1.15 - dep / 160.0, 0.18, 1.0)
    fade = np.where(np.isin(idx, char_ids), 1.0, fade)
    ln = np.clip(ln * fade * 1.1, 0, 1)
    return ln

# ------------------------------------------------------------------ extras
def glow(c, thresh, radius, amount, tint=None):
    L = lum(c); m = np.clip((L - thresh) / (1 - thresh), 0, 1)[..., None] * c
    g = ndi.gaussian_filter(m, (radius, radius, 0)) + 0.6 * ndi.gaussian_filter(m, (radius * 3, radius * 3, 0))
    if tint is not None: g = g * 0.6 + g * tint * 0.4
    return np.clip(1 - (1 - c) * (1 - g * amount), 0, 1)

def light_shafts(c, w, h, sun_xy, mood, strength=0.10, n=5, seed=4):
    """a few soft diagonal bands of light, painted on top (screen blend)"""
    r = np.random.default_rng(seed); im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    sx, sy = sun_xy
    for i in range(n):
        x0 = r.uniform(0, w); wd = r.uniform(0.03, 0.09) * w
        ang = math.atan2(h * 0.5 - sy, w * 0.5 - sx)
        L_ = h * 1.6
        dx, dy = math.cos(ang) * L_, math.sin(ang) * L_
        d.polygon([(x0, -h * 0.2), (x0 + wd, -h * 0.2), (x0 + wd + dx, -h * 0.2 + dy), (x0 + dx, -h * 0.2 + dy)], fill=int(255 * r.uniform(0.4, 1)))
    s = ndi.gaussian_filter(np.asarray(im).astype(np.float32) / 255, w * 0.012)[..., None]
    col = hexf(MOODS[mood]["light"])
    return np.clip(1 - (1 - c) * (1 - s * col * strength * 2.0), 0, 1)

def grain(c, scale, amt=0.045):
    h, w = c.shape[:2]
    n = rng.standard_normal((h, w)).astype(np.float32)
    strokes = ndi.gaussian_filter(n, (0.6 * scale, 5.0 * scale)) * 3.2 + ndi.gaussian_filter(n, (4.0 * scale, 0.7 * scale)) * 3.2
    paper = ndi.gaussian_filter(rng.standard_normal((h, w)).astype(np.float32), 0.8 * scale) * 1.5
    t = (strokes + paper)[..., None] * amt
    return np.clip(c * (1 + t), 0, 1)

def vignette(c, amt=0.22):
    h, w = c.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((xx - w / 2) / (w * 0.72)) ** 2 + ((yy - h / 2) / (h * 0.8)) ** 2)
    return c * (1 - amt * np.clip(r - 0.45, 0, 1)[..., None] ** 1.3 * 1.6)

# ------------------------------------------------------------------ the paint pass
def paint(tag, mood, out_name=None, opts=None):
    opts = opts or {}
    d = load(tag); h, w = d["alpha"].shape; M = MOODS[mood]; scale = w / 1920.0
    meta = d["meta"]; hz = meta.get("horizon_row", h * 0.45)
    alpha = d["alpha"]
    rgb = srgb(d["img"][..., :3])
    # un-premultiply is not needed: film-transparent Cycles gives premultiplied colour, so add the sky under it
    sky = paint_sky(w, h, hz, mood, meta.get("sun_xy"), meta.get("sun_in_front", False), show_mountains=opts.get("mountains", mood != "face"))
    if mood == "face":
        sky = np.broadcast_to(hexf("#FFC86A") * 0.9, (h, w, 3)).copy()
    sky = gulls(sky, w, h, hz, n=opts.get("gulls", 0), mood=mood, size=opts.get("gull_size", 2.2)) if opts.get("gulls") else sky
    # exposure: the raw render is dim; lift so the 92nd-percentile light lands near 0.9, keeping hue (painters pick a key, not a meter)
    Lr = lum(rgb)[alpha > 0.5]
    p = np.percentile(Lr, 92) if Lr.size else 0.5
    key = opts.get("key", {"golden": 0.86, "late_golden": 0.82, "evening": 0.60, "night": 0.50, "face": 0.85}[mood])
    gain = float(np.clip(key / max(p, 1e-3), 0.7, 2.6))
    rgb = np.clip(rgb * gain, 0, 1) ** opts.get("gamma", 0.92)
    gs = lum(sky)[..., None]; sky = np.clip(gs + (sky - gs) * 1.3, 0, 1)
    base = rgb + (1 - alpha[..., None]) * sky
    # aerial haze by depth (warm, strongest on the far end of the street)
    dep = np.where(alpha > 0.5, d["depth"], 1e3)
    haze = (1 - np.exp(-np.clip(dep, 0, 600) / opts.get("haze_dist", 260.0)))[..., None] * opts.get("haze_amt", 0.55)
    base = base * (1 - haze) + hexf(M["haze"]) * haze * 1.0
    chars = np.isin(d["index"], (10, 11, 12)) & (alpha > 0.5)
    # painterly base: stronger brush on the set, a light touch on faces / characters
    k_set = kuwahara(base, int(max(3, round(4.0 * scale))))
    k_chr = kuwahara(base, 2)
    cm = ndi.gaussian_filter(chars.astype(np.float32), 1.5)[..., None]
    paint_ = k_set * (1 - cm) + (0.55 * k_chr + 0.45 * base) * cm
    paint_ = tone_bands(paint_, n=7, mix=opts.get('bands', 0.38))
    paint_ = split_tone(paint_, hexf(M["shadow"]), hexf(M["light"]), amt=opts.get("tone", 0.30), sat=opts.get("sat", 1.06), contrast=opts.get("contrast", 1.06))
    # shadows are warm violet-navy, never black (art bible): floor the set at a fraction of the mood's shadow colour
    fl = {"golden": 0.45, "late_golden": 0.5, "evening": 0.95, "night": 0.8, "face": 0.0}[mood]
    paint_ = np.where((alpha > 0.5)[..., None], np.maximum(paint_, hexf(M["shadow"]) * fl), paint_)
    shade_layer = paint_.copy()
    # route accents: coral #FF3D6B on climbable things, gold #FFCC40 on ledge ends / hero trim. Found through the albedo pass, then pushed a little.
    alb = srgb(d["albedo"])
    def near(col, tol): return np.clip(1 - np.linalg.norm(alb - hexf(col), axis=-1) / tol, 0, 1) * (alpha > 0.5)
    m_coral = ndi.gaussian_filter(near("#FF3D6B", 0.34), 0.8); m_gold = ndi.gaussian_filter(near("#FFCC40", 0.30), 0.8)
    pop = np.clip(m_coral + m_gold, 0, 1)[..., None]
    target = (hexf("#FF3D6B") * m_coral[..., None] + hexf("#FFCC40") * m_gold[..., None]) / np.maximum(m_coral + m_gold, 1e-3)[..., None]
    lit = np.clip(lum(paint_)[..., None] * 1.5 + 0.35, 0.45, 1.1)
    amt_ = opts.get('accent', 0.55)
    paint_ = paint_ * (1 - pop * amt_) + np.clip(target * lit, 0, 1) * pop * amt_
    accent_cover = float(((m_coral + m_gold) > 0.5).mean())
    print("route accent coverage %.2f%% of the frame" % (accent_cover * 100))
    # ink
    ln = lines(d, scale, mood, weight=opts.get("line_weight", 1.0))
    ink = hexf(M["ink"])
    ink_col = ink * 0.65 + paint_ * 0.18
    inked = paint_ * (1 - ln[..., None] * 0.9) + ink_col * ln[..., None] * 0.9
    # extras: bloom on lit windows / neon / sun, light shafts, grain, vignette
    ex = glow(inked, opts.get("glow_t", 0.82), 5 * scale, opts.get("glow_a", 0.38) * M["glow"], tint=hexf(M["light"]))
    if meta.get("sun_xy") and opts.get("shafts", True) and mood in ("golden", "late_golden"):
        ex = light_shafts(ex, w, h, meta["sun_xy"], mood, strength=opts.get("shaft", 0.09))
    tint = np.array([1.03, 1.0, 0.95 if mood in ('golden', 'late_golden', 'face') else 1.0])
    light_add = np.clip(ex - inked, 0, None)                      # glow + shafts, an additive layer
    C_ = np.clip((inked + light_add) * tint, 0, 1)
    gr = grain(np.ones_like(C_[..., :1]).repeat(3, -1) * 0.5, scale, 0.028) / 0.5 - 1.0      # the grain field t (c * (1 + t))
    vg = vignette(np.ones_like(C_), opts.get("vig", 0.2))
    ex = np.clip(C_ * (1 + gr), 0, 1) * vg
    # krita layer set (exact split of the same maths): paint, lines, light (add), finish (multiply), grain_lift (add)
    k_layers = dict(paint=np.clip(paint_ * tint, 0, 1), lines_rgb=np.clip(ink_col * tint, 0, 1), lines_a=ln * 0.9,
                    light=np.clip(light_add * tint, 0, 1), finish=np.clip(vg * np.minimum(1 + gr, 1), 0, 1), lift=np.clip(C_ * vg * np.maximum(gr, 0), 0, 1))
    outn = out_name or tag
    os.makedirs(f"{W_}/layers", exist_ok=True)
    def sv(a, name, mode="RGB"):
        Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), mode).save(f"{W_}/layers/{outn}_{name}.png")
    sv(sky, "sky"); sv(paint_, "color"); sv(np.clip(shade_layer, 0, 1), "shade")
    la = np.zeros((h, w, 4), np.float32); la[..., :3] = ink; la[..., 3] = ln * 0.92
    Image.fromarray((la * 255).astype(np.uint8), "RGBA").save(f"{W_}/layers/{outn}_lines.png")
    for kn in ("paint", "light", "finish", "lift"): sv(k_layers[kn], "k_" + kn)
    lk = np.zeros((h, w, 4), np.float32); lk[..., :3] = k_layers["lines_rgb"]; lk[..., 3] = k_layers["lines_a"]
    Image.fromarray((np.clip(lk, 0, 1) * 255).astype(np.uint8), "RGBA").save(f"{W_}/layers/{outn}_k_lines.png")
    ma = np.zeros((h, w, 4), np.uint8); ma[..., :3] = 255; ma[..., 3] = (chars * 255).astype(np.uint8)
    Image.fromarray(ma, "RGBA").save(f"{W_}/layers/{outn}_k_charmask.png")
    final = (np.clip(ex, 0, 1) * 255).astype(np.uint8)
    Image.fromarray(final).save(f"{W_}/renders/{outn}_painted.png")
    np.save(f"{W_}/passes/{outn}_chars_mask.npy", chars)
    print("PAINTED", outn, final.shape)
    return final

if __name__ == "__main__":
    tag, mood = sys.argv[1], sys.argv[2]
    paint(tag, mood, sys.argv[3] if len(sys.argv) > 3 else None)
