"""Small drawing helpers (Pillow only). Everything drawn is original, made by code."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FONTDIR = "/usr/share/fonts/truetype/sand-box/google/"
FONTS = {
    "title": FONTDIR + "Fraunces/Fraunces-VariableFont_SOFT,WONK,opsz,wght.ttf",
    "ui": FONTDIR + "Sen/Sen-VariableFont_wght.ttf",
    "cinzel": FONTDIR + "Cinzel/Cinzel-VariableFont_wght.ttf",
    "bangers": FONTDIR + "Bangers/Bangers-Regular.ttf",
    "hand": FONTDIR + "Caveat/Caveat-VariableFont_wght.ttf",
    "marker": FONTDIR + "Permanent Marker/PermanentMarker-Regular.ttf",
    "typewriter": FONTDIR + "Special Elite/SpecialElite-Regular.ttf",
    "mono": FONTDIR + "Courier Prime/CourierPrime-Bold.ttf",
    "patrick": FONTDIR + "Patrick Hand/PatrickHand-Regular.ttf",
    "bebas": FONTDIR + "Bebas Neue/BebasNeue-Regular.ttf",
    "fredoka": FONTDIR + "Fredoka/Fredoka-VariableFont_wdth,wght.ttf",
}
_fc = {}
def font(name, size, weight=None):
    key = (name, int(size), weight)
    if key in _fc:
        return _fc[key]
    f = ImageFont.truetype(FONTS[name], int(size))
    if weight is not None:
        try:
            axes = f.get_variation_axes()
            vals = []
            for a in axes:
                nm = a.get("name", b"")
                nm = nm.decode() if isinstance(nm, bytes) else str(nm)
                vals.append(weight if "eight" in nm else a["default"])
            f.set_variation_by_axes(vals)
        except Exception:
            pass
    _fc[key] = f
    return f

def hexc(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def shade(c, k):
    """k<0 darker, k>0 lighter."""
    r, g, b = c[:3]
    if k < 0:
        return (int(r * (1 + k)), int(g * (1 + k)), int(b * (1 + k)), c[3] if len(c) > 3 else 255)
    return (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k), c[3] if len(c) > 3 else 255)

class Canvas:
    """Supersampled canvas. All coordinates are given in final pixels; s is the supersample."""
    def __init__(self, w, h, bg=(0, 0, 0, 0), s=2):
        self.w, self.h, self.s = w, h, s
        self.ox, self.oy = 0, 0          # drawing origin offset (pixels)
        self.img = Image.new("RGBA", (w * s, h * s), bg)
        self.d = ImageDraw.Draw(self.img)
    def _b(self, box):
        x0, x1 = sorted((box[0], box[2])); y0, y1 = sorted((box[1], box[3]))
        return [(x0 + self.ox) * self.s, (y0 + self.oy) * self.s, (x1 + self.ox) * self.s, (y1 + self.oy) * self.s]
    def P(self, pts):
        return [((x + self.ox) * self.s, (y + self.oy) * self.s) for x, y in pts]
    def poly(self, pts, fill, outline=None, ow=3):
        self.d.polygon(self.P(pts), fill=fill)
        if outline:
            p = self.P(pts) + [self.P(pts)[0]]
            self.d.line(p, fill=outline, width=int(ow * self.s), joint="curve")
            for q in p[:-1]:
                r = ow * self.s / 2
                self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=outline)
    def ell(self, box, fill, outline=None, ow=3):
        b = self._b(box)
        self.d.ellipse(b, fill=fill, outline=outline, width=int(ow * self.s) if outline else 0)
    def rrect(self, box, r, fill, outline=None, ow=3):
        b = self._b(box)
        self.d.rounded_rectangle(b, radius=r * self.s, fill=fill, outline=outline, width=int(ow * self.s) if outline else 0)
    def line(self, pts, fill, w=3, round_caps=True):
        p = self.P(pts)
        self.d.line(p, fill=fill, width=int(w * self.s), joint="curve")
        if round_caps:
            r = w * self.s / 2
            for q in (p[0], p[-1]):
                self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill)
    def limb(self, pts, w, fill, outline=None, ow=3):
        """A thick rounded stroke through pts, with outline."""
        if outline:
            self.line(pts, outline, w + 2 * ow)
        self.line(pts, fill, w)
    def arc(self, box, a0, a1, fill, w=3):
        b = self._b(box)
        self.d.arc(b, a0, a1, fill=fill, width=int(w * self.s))
    def text(self, xy, s, fnt, fill, anchor="la"):
        self.d.text(((xy[0] + self.ox) * self.s, (xy[1] + self.oy) * self.s), s, font=fnt, fill=fill, anchor=anchor)
    def done(self):
        return self.img.resize((self.w, self.h), Image.LANCZOS)

def ell_pts(cx, cy, rx, ry, a0=0, a1=360, n=60):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]

def glow(img, color_layer_fn, radius=8, strength=1.0):
    """Return img with a blurred additive glow of what color_layer_fn(draw) drew."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    color_layer_fn(ImageDraw.Draw(layer))
    blur = layer.filter(ImageFilter.GaussianBlur(radius))
    out = Image.alpha_composite(img, blur)
    if strength > 1:
        out = Image.alpha_composite(out, blur)
    return Image.alpha_composite(out, layer)

def wrap(text, fnt, maxw, draw):
    out = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for w in words:
            t = (cur + " " + w).strip()
            if draw.textlength(t, font=fnt) <= maxw:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out

def paper_noise(w, h, base, amp=10, seed=1):
    import random
    rnd = random.Random(seed)
    img = Image.new("RGBA", (w, h), base)
    n = Image.effect_noise((w, h), 24).convert("L")
    n = n.point(lambda v: int((v - 128) * amp / 128 + 128))
    tint = Image.merge("RGBA", (n, n, n, Image.new("L", (w, h), 255)))
    return ImageChops.blend(img, ImageChops.multiply(img, tint) if False else img, 0).copy() if False else Image.blend(img, ImageChops.overlay(img.convert("RGB"), n.convert("RGB")).convert("RGBA"), 0.25)
