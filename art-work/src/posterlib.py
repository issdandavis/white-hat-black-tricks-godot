import math, random
from artlib import *

OUTP = "/workspace/college-hacker-game/art-work/posters/"
INKC = hexc("#23262d")

def fit(d, text, name, maxw, size, weight=None, minsize=14):
    while size > minsize:
        f = font(name, size, weight)
        if max(d.textlength(t, font=f) for t in text.split("\n")) <= maxw:
            return f
        size -= 2
    return font(name, minsize, weight)

def ctext(img, cx, y, text, name, maxw, size, fill, weight=None, stroke=0, stroke_fill=None, line_gap=1.12, anchor_top=True):
    """Centered, shrink-to-fit text. Returns bottom y."""
    d = ImageDraw.Draw(img)
    f = fit(d, text, name, maxw, size, weight)
    for i, ln in enumerate(text.split("\n")):
        d.text((cx, y + i * f.size * line_gap), ln, font=f, fill=fill, anchor="ma", stroke_width=stroke, stroke_fill=stroke_fill)
    return y + len(text.split("\n")) * f.size * line_gap

def ltext(img, x, y, text, name, size, fill, weight=None, gap=1.15, maxw=None):
    d = ImageDraw.Draw(img)
    f = font(name, size, weight)
    lines = wrap(text, f, maxw, d) if maxw else text.split("\n")
    for i, ln in enumerate(lines):
        d.text((x, y + i * size * gap), ln, font=f, fill=fill)
    return y + len(lines) * size * gap

def rotated(img, layer, cx, cy, angle, shadow=True):
    r = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    if shadow:
        sh = Image.new("RGBA", r.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 90), mask=r.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(6))
        img.alpha_composite(sh, (int(cx - r.width / 2 + 6), int(cy - r.height / 2 + 8)))
    img.alpha_composite(r, (int(cx - r.width / 2), int(cy - r.height / 2)))

def grain(img, amt=14, seed=3):
    """Soft paper/wall grain over an RGBA image."""
    w, h = img.size
    n = Image.effect_noise((w, h), 40).convert("L")
    n = n.point(lambda v: 128 + int((v - 128) * amt / 128))
    n3 = Image.merge("RGB", (n, n, n))
    base = img.convert("RGB")
    out = ImageChops.overlay(base, n3)
    return Image.blend(base, out, 0.55).convert("RGBA")

def vignette(img, strength=70):
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).ellipse([-w * 0.25, -h * 0.25, w * 1.25, h * 1.25], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(min(w, h) // 5))
    dark = Image.new("RGBA", (w, h), (30, 20, 10, strength))
    dark.putalpha(ImageChops.invert(m).point(lambda v: v * strength // 255))
    return Image.alpha_composite(img, dark)

def vgrad(w, h, top, bot):
    img = Image.new("RGBA", (w, h))
    px = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        px.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)) + (255,))
    return img

def cloud(c, x, y, s, col=(255, 255, 255, 255), ol=None):
    for dx, dy, r in ((0, 0, 60), (60, -26, 76), (130, 0, 64), (60, 20, 70), (-30, 22, 44), (170, 24, 44)):
        c.ell((x + dx * s - r * s, y + dy * s - r * s, x + dx * s + r * s, y + dy * s + r * s), col)

def bolt(c, x, y, s, col=None, ol=None, ow=4):
    col = col or hexc("#FFCC40"); ol = ol or INKC
    pts = [(0, 0), (60, 0), (36, 60), (80, 60), (-10, 170), (14, 84), (-30, 84)]
    c.poly([(x + px * s, y + py * s) for px, py in pts], col, ol, ow)

def star(c, x, y, r, col):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    c.poly(pts, col)

def tape(img, x, y, w=150, h=44, angle=-6, col=(240, 225, 170, 190)):
    layer = Image.new("RGBA", (w, h), col)
    rotated(img, layer, x, y, angle, shadow=False)

def pin(img, x, y, col=hexc("#E0314F")):
    d = ImageDraw.Draw(img)
    d.ellipse([x - 12, y - 12 + 6, x + 12, y + 12 + 6], fill=(0, 0, 0, 60))
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=col, outline=hexc("#7a1226"), width=2)
    d.ellipse([x - 5, y - 7, x + 1, y - 1], fill=(255, 255, 255, 170))

def save(img, name):
    img.convert("RGBA").save(OUTP + name)
    print(name, img.size)
