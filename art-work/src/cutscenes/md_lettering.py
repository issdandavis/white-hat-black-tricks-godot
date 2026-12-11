"""Moving-day test: plain lettering helpers (speech bubbles, caption boxes, SFX) + the two comedy inserts (chibi Jules burst, couch-toad).
Fonts are SIL OFL (Bangers, Patrick Hand, Sen, Special Elite), already logged in LICENSES.md. Final lettering can wait; this is the rhythm test."""
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
import artlib
from artlib import font

INK = (43, 31, 58); CREAM = (255, 246, 224); GOLD = (255, 204, 64); CORAL = (255, 61, 107); NAVY = (36, 30, 58)

def wrap(d, text, f, maxw):
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def bubble(im, text, center, tail_to=None, maxw=300, fontname="patrick", size=30, shape="round", fill=CREAM, border=INK, bw=4, tail_w=22, ink=INK, shout=False):
    """draw a speech bubble centred at `center` with a tail pointing at `tail_to`. Returns the bbox."""
    d = ImageDraw.Draw(im, "RGBA")
    f = font("bangers" if shout else fontname, size)
    lines = wrap(d, text, f, maxw)
    lh = size * 1.12; tw = max(d.textlength(l, font=f) for l in lines); th = lh * len(lines)
    pad = size * 0.62
    x0, y0 = center[0] - tw / 2 - pad, center[1] - th / 2 - pad * 0.75; x1, y1 = center[0] + tw / 2 + pad, center[1] + th / 2 + pad * 0.75
    cx, cy = center
    # tail first (so the body covers its base)
    if tail_to is not None:
        tx, ty = tail_to
        ang = math.atan2(ty - cy, tx - cx); px, py = -math.sin(ang), math.cos(ang)
        bx = cx + math.cos(ang) * min((x1 - x0) / 2 * 0.7, 120) * 0.9; by = cy + math.sin(ang) * min((y1 - y0) / 2 * 0.9, 80)
        poly = [(bx + px * tail_w, by + py * tail_w), (bx - px * tail_w, by - py * tail_w), (tx, ty)]
        d.polygon(poly, fill=fill); d.line([poly[0], poly[2], poly[1]], fill=border, width=bw, joint="curve")
    if shape == "round":
        d.rounded_rectangle([x0, y0, x1, y1], radius=size * 0.9, fill=fill, outline=border, width=bw)
    elif shape == "jag":
        pts = []; n = 26
        for i in range(n):
            a = i / n * 2 * math.pi; r = 1.0 if i % 2 == 0 else 0.84
            pts.append((cx + math.cos(a) * (x1 - x0) / 2 * 1.08 * r, cy + math.sin(a) * (y1 - y0) / 2 * 1.2 * r))
        d.polygon(pts, fill=fill, outline=border)
        d.line(pts + [pts[0]], fill=border, width=bw, joint="curve")
    else:
        d.ellipse([x0 - pad * 0.4, y0 - pad * 0.4, x1 + pad * 0.4, y1 + pad * 0.4], fill=fill, outline=border, width=bw)
    # tail seam: repaint the fill over the tail root inside the body
    d2 = ImageDraw.Draw(im, "RGBA")
    if shape == "round": d2.rounded_rectangle([x0 + bw, y0 + bw, x1 - bw, y1 - bw], radius=size * 0.9 - bw, fill=fill)
    for i, l in enumerate(lines):
        d2.text((cx - d.textlength(l, font=f) / 2, y0 + pad * 0.75 + i * lh - size * 0.08), l, font=f, fill=ink)
    return (x0, y0, x1, y1)

def caption(im, text, xy, maxw=420, size=24, fontname="ui", fill=CREAM, border=INK, bw=3, anchor="lt", ink=INK):
    d = ImageDraw.Draw(im, "RGBA"); f = font(fontname, size)
    lines = wrap(d, text, f, maxw); lh = size * 1.25; tw = max(d.textlength(l, font=f) for l in lines); th = lh * len(lines)
    x, y = xy
    if "r" in anchor: x -= tw + 28
    if "b" in anchor: y -= th + 20
    d.rectangle([x, y, x + tw + 28, y + th + 20], fill=fill, outline=border, width=bw)
    for i, l in enumerate(lines): d.text((x + 14, y + 10 + i * lh), l, font=f, fill=ink)
    return (x, y, x + tw + 28, y + th + 20)

def sfx(im, text, xy, size=84, rot=-8, fill=GOLD, outline=INK, stroke=7):
    f = font("bangers", size); tmp = Image.new("RGBA", (int(size * len(text) * 0.75) + 40, int(size * 1.5)), (0, 0, 0, 0)); d = ImageDraw.Draw(tmp)
    d.text((20, 10), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=outline)
    tmp = tmp.rotate(rot, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(tmp, (int(xy[0] - tmp.width / 2), int(xy[1] - tmp.height / 2)))

def drop_shadow(im, box, radius=10, off=(6, 8), alpha=90):
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    d.rectangle([box[0] + off[0], box[1] + off[1], box[2] + off[0], box[3] + off[1]], fill=(20, 12, 30, alpha))
    sh = sh.filter(ImageFilter.GaussianBlur(radius)); im.alpha_composite(sh)

# ----------------------------------------------------------------------------- comedy inserts
def burst_bg(w, h, c1=(255, 226, 120), c2=(255, 247, 214), c3=CORAL, n=26, seed=1, center=None):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cx, cy = center or (w / 2, h / 2)
    a = np.arctan2(yy - cy, xx - cx); wedge = (np.floor((a + math.pi) / (2 * math.pi) * n) % 2).astype(bool)
    img = np.where(wedge[..., None], np.array(c1, np.float32), np.array(c2, np.float32))
    r = np.hypot(xx - cx, yy - cy) / (0.5 * math.hypot(w, h))
    # halftone dots toward the corners (comic sunburst)
    gx = (xx % 22) - 11; gy = (yy % 22) - 11; dots = (np.hypot(gx, gy) < (np.clip(r - 0.35, 0, 1) * 9))
    img[dots] = np.array(c3, np.float32) * 0.95 + img[dots] * 0.05
    return Image.fromarray(img.astype(np.uint8)).convert("RGBA")

def chibi_insert(painted_png, mask_npy, size=(520, 520), crop=(0.18, 0.0, 0.84, 1.0)):
    """big-head Jules (the real 3D model: head bone scaled 1.6, exp_shock + wide eyes + jaw open) on a comic burst, die-cut outline, sweat drops"""
    p = Image.open(painted_png).convert("RGB"); al = np.load(mask_npy)
    W, H = p.size
    box = (int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H))
    p = p.crop(box); al = al[box[1]:box[3], box[0]:box[2]]
    S = 2; tw, th = size[0] * S, size[1] * S
    sc = max(tw / p.width, th / p.height)
    p = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS); al_img = Image.fromarray((np.clip(al, 0, 1) * 255).astype(np.uint8)).resize(p.size, Image.LANCZOS)
    ox, oy = (p.width - tw) // 2, int((p.height - th) * 0.55)
    p = p.crop((ox, oy, ox + tw, oy + th)); al_img = al_img.crop((ox, oy, ox + tw, oy + th))
    bg = burst_bg(tw, th, n=30, center=(tw * 0.5, th * 0.45))
    # die-cut outline
    a = np.asarray(al_img).astype(np.float32) / 255
    out = ndi.binary_dilation(a > 0.3, iterations=7 * S // 2)
    outline = Image.fromarray((out * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
    ink = Image.new("RGBA", (tw, th), CREAM + (255,)); bg.paste(ink, (0, 0), outline)     # cream die-cut border
    out2 = ndi.binary_dilation(out, iterations=3 * S // 2) & ~out
    bg.paste(Image.new("RGBA", (tw, th), INK + (255,)), (0, 0), Image.fromarray((out2 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
    rgba = p.convert("RGBA"); rgba.putalpha(al_img); bg.alpha_composite(rgba)
    d = ImageDraw.Draw(bg)
    # sweat drops + shock marks
    def drop(x, y, s):
        pts = [(x, y - s * 1.3), (x - s * 0.7, y + s * 0.2), (x - s * 0.45, y + s * 0.85), (x, y + s), (x + s * 0.45, y + s * 0.85), (x + s * 0.7, y + s * 0.2)]
        d.polygon(pts, fill=(140, 210, 255), outline=INK); d.line(pts + [pts[0]], fill=INK, width=int(S * 3))
        d.ellipse([x - s * 0.25, y - s * 0.05, x - s * 0.05, y + s * 0.3], fill=(235, 250, 255))
    drop(tw * 0.17, th * 0.30, 30 * S / 2); drop(tw * 0.10, th * 0.46, 22 * S / 2); drop(tw * 0.88, th * 0.28, 26 * S / 2)
    f = font("bangers", 120 * S // 2)
    d.text((tw * 0.80, th * 0.02), "!!", font=f, fill=CORAL, stroke_width=6 * S // 2, stroke_fill=INK)
    bg = bg.resize(size, Image.LANCZOS)
    return bg

def toad_couch(size=(560, 400)):
    """the ugly green couch as a smug toad (storyboard panel 6 gag). Own vector drawing, supersampled."""
    S = 3; w, h = size[0] * S, size[1] * S
    im = burst_bg(w, h, c1=(255, 238, 170), c2=(255, 250, 226), c3=(255, 200, 120), n=22, center=(w * 0.5, h * 0.55)); d = ImageDraw.Draw(im)
    G, GD, GL, MU = (92, 158, 56), (66, 118, 40), (138, 196, 78), (214, 170, 52)
    lw = 7 * S
    def rr(box, r, fill, o=INK): d.rounded_rectangle(box, radius=r, fill=fill, outline=o, width=lw)
    cx = w * 0.5
    # legs (toad feet) + couch feet
    for dx in (-0.30, 0.30):
        d.ellipse([cx + dx * w - 70 * S, h * 0.80 - 30 * S, cx + dx * w + 70 * S, h * 0.80 + 40 * S], fill=GD, outline=INK, width=lw)
        for k in (-40, 0, 40): d.ellipse([cx + dx * w + k * S - 18 * S, h * 0.80 + 18 * S, cx + dx * w + k * S + 18 * S, h * 0.80 + 52 * S], fill=GL, outline=INK, width=lw)
    # body: base + arms + back
    rr([cx - 0.40 * w, h * 0.34, cx + 0.40 * w, h * 0.78], 60 * S, G)                    # back rest + body
    rr([cx - 0.46 * w, h * 0.46, cx - 0.30 * w, h * 0.80], 40 * S, GD)                  # left arm
    rr([cx + 0.30 * w, h * 0.46, cx + 0.46 * w, h * 0.80], 40 * S, GD)                  # right arm
    for i, dx in enumerate((-0.2, 0.0, 0.2)):                                           # cushions = belly bumps
        rr([cx + dx * w - 0.095 * w, h * 0.58, cx + dx * w + 0.095 * w, h * 0.76], 30 * S, GL)
    # paisley blobs
    for (x, y, r) in ((0.30, 0.45, 18), (0.64, 0.41, 14), (0.45, 0.66, 14), (0.70, 0.70, 18), (0.22, 0.70, 12)):
        d.ellipse([x * w - r * S, y * h - r * S * 0.6, x * w + r * S, y * h + r * S * 0.6], outline=MU, width=4 * S)
    # eyes on top of the back (toad bulbs), half-lidded and smug
    for dx in (-0.17, 0.17):
        ex, ey = cx + dx * w, h * 0.30
        d.ellipse([ex - 64 * S, ey - 62 * S, ex + 64 * S, ey + 62 * S], fill=G, outline=INK, width=lw)
        d.ellipse([ex - 48 * S, ey - 44 * S, ex + 48 * S, ey + 44 * S], fill=(255, 252, 235), outline=INK, width=4 * S)
        d.ellipse([ex + 4 * S, ey - 4 * S, ex + 34 * S, ey + 28 * S], fill=INK)               # pupil, looking sideways at you
        d.ellipse([ex + 12 * S, ey + 2 * S, ex + 22 * S, ey + 12 * S], fill=(255, 255, 255))
        d.pieslice([ex - 48 * S, ey - 46 * S, ex + 48 * S, ey + 44 * S], 180, 360, fill=G)    # heavy lid
        d.line([ex - 48 * S, ey - 1 * S, ex + 48 * S, ey - 1 * S], fill=INK, width=lw)
    # the smirk: wide toad mouth across the lower back
    d.arc([cx - 0.30 * w, h * 0.40, cx + 0.30 * w, h * 0.62], 18, 162, fill=INK, width=lw + 2 * S)
    d.line([cx + 0.28 * w, h * 0.545, cx + 0.31 * w, h * 0.50], fill=INK, width=lw)         # smirk corner
    # stamp on the belly
    f = font("typewriter", 15 * S)
    d.text((cx - d.textlength("PROPERTY OF", font=f) / 2, h * 0.655), "PROPERTY OF", font=f, fill=(255, 250, 215))
    f2 = font("typewriter", 11 * S); t2 = "HARBOR COMMUNITY COLLEGE"
    d.text((cx - d.textlength(t2, font=f2) / 2, h * 0.705), t2, font=f2, fill=(255, 250, 215))
    # sparkle
    for (x, y, s) in ((0.12, 0.2, 26), (0.90, 0.18, 20)):
        d.polygon([(x * w, y * h - s * S), (x * w + s * S * 0.3, y * h - s * S * 0.3), (x * w + s * S, y * h), (x * w + s * S * 0.3, y * h + s * S * 0.3), (x * w, y * h + s * S), (x * w - s * S * 0.3, y * h + s * S * 0.3), (x * w - s * S, y * h), (x * w - s * S * 0.3, y * h - s * S * 0.3)], fill=(255, 255, 255), outline=INK)
    return im.resize(size, Image.LANCZOS)

def frame(im, border=INK, bw=6, cream=10, shadow=True, rot=0, jag=False):
    """put a comic frame round an insert (returns RGBA with margin for the shadow)"""
    w, h = im.size; pad = 24
    out = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", out.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([pad + 8, pad + 10, pad + w + 8, pad + h + 10], fill=(20, 12, 30, 110))
        out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(out); d.rectangle([pad - cream, pad - cream, pad + w + cream, pad + h + cream], fill=CREAM + (255,), outline=border, width=bw)
    out.alpha_composite(im, (pad, pad)); d.rectangle([pad, pad, pad + w, pad + h], outline=border, width=bw)
    if rot: out = out.rotate(rot, expand=True, resample=Image.BICUBIC)
    return out
