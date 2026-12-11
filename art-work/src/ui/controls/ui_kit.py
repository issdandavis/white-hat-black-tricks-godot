"""PIL toolkit for the 1920x1080 mockups. Draw in logical px; everything is rendered at S x and downsampled for clean edges."""
import io, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import cairosvg
from tokens import C, FONTS, OUT
from icons import icon_img
S = 2
def hx(h, a=255):
    if isinstance(h, tuple):
        return hx(h[0], h[1]) if isinstance(h[0], str) else h
    h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)
_fc = {}
def F(name, size, wght=None):
    k = (name, size, wght)
    if k not in _fc:
        f = ImageFont.truetype(FONTS[name], int(round(size * S)))
        if wght is not None:
            try:
                axes = f.get_variation_axes(); vals = []
                for a in axes:
                    nm = a["name"].decode() if isinstance(a["name"], bytes) else a["name"]
                    if "eight" in nm: vals.append(wght)
                    elif "idth" in nm: vals.append(100)
                    elif "ptical" in nm: vals.append(max(a["minimum"], min(a["maximum"], size)))
                    else: vals.append(a["default"])
                f.set_variation_by_axes(vals)
            except Exception: pass
        _fc[k] = f
    return _fc[k]
class Canvas:
    def __init__(self, w, h, bg="#1A1916"):
        self.w, self.h = w, h; self.im = Image.new("RGBA", (w * S, h * S), hx(bg))
    def _reg(self, x0, y0, x1, y1, pad=4):
        x0 = max(0, int(x0) - pad); y0 = max(0, int(y0) - pad); x1 = min(self.im.width, int(x1) + pad + 1); y1 = min(self.im.height, int(y1) + pad + 1)
        return x0, y0, max(x1, x0 + 1), max(y1, y0 + 1)
    def _go(self, bbox, draw, blur=0, pad=4):
        """bbox in S px. draw(ImageDraw, ox, oy) paints on a transparent layer of just that region; optional blur; then composited."""
        x0, y0, x1, y1 = self._reg(*bbox, pad=pad + int(blur * 3))
        if x1 <= x0 or y1 <= y0: return
        l = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0)); draw(ImageDraw.Draw(l), x0, y0)
        if blur: l = l.filter(ImageFilter.GaussianBlur(blur))
        self.im.alpha_composite(l, (x0, y0))
    def backdrop(self, path, dim=0.0, blur=0.0, tint=None, crop=None):
        b = Image.open(path).convert("RGB")
        if crop: b = b.crop(crop)
        r = max(self.w * S / b.width, self.h * S / b.height); b = b.resize((int(b.width * r + 0.5), int(b.height * r + 0.5)), Image.LANCZOS)
        x, y = (b.width - self.w * S) // 2, (b.height - self.h * S) // 2; b = b.crop((x, y, x + self.w * S, y + self.h * S))
        if blur: b = b.filter(ImageFilter.GaussianBlur(blur * S))
        if dim: b = Image.blend(b, Image.new("RGB", b.size, hx(tint or "#1A1916")[:3]), dim)
        self.im = b.convert("RGBA")
    def rect(self, box, r=0, fill=None, outline=None, width=1, shadow=None):
        x0, y0, x1, y1 = [v * S for v in box]
        if shadow:
            dx, dy, blur, col = shadow
            self._go((x0 + dx * S, y0 + dy * S, x1 + dx * S, y1 + dy * S), lambda d, ox, oy: d.rounded_rectangle((x0 + dx * S - ox, y0 + dy * S - oy, x1 + dx * S - ox, y1 + dy * S - oy), r * S, fill=hx(col)), blur=blur * S)
        self._go((x0, y0, x1, y1), lambda d, ox, oy: d.rounded_rectangle((x0 - ox, y0 - oy, x1 - ox, y1 - oy), r * S, fill=hx(fill) if fill else None, outline=hx(outline) if outline else None, width=int(width * S)))
    def circle(self, c, r, fill=None, outline=None, width=1):
        x, y = c[0] * S, c[1] * S; R = r * S
        self._go((x - R, y - R, x + R, y + R), lambda d, ox, oy: d.ellipse((x - R - ox, y - R - oy, x + R - ox, y + R - oy), fill=hx(fill) if fill else None, outline=hx(outline) if outline else None, width=int(width * S)))
    def line(self, p0, p1, fill, width=1):
        a = (p0[0] * S, p0[1] * S); b = (p1[0] * S, p1[1] * S)
        self._go((min(a[0], b[0]) - width * S, min(a[1], b[1]) - width * S, max(a[0], b[0]) + width * S, max(a[1], b[1]) + width * S), lambda d, ox, oy: d.line([(a[0] - ox, a[1] - oy), (b[0] - ox, b[1] - oy)], fill=hx(fill), width=int(width * S)))
    def poly(self, pts, fill):
        P = [(x * S, y * S) for x, y in pts]; xs = [p[0] for p in P]; ys = [p[1] for p in P]
        self._go((min(xs), min(ys), max(xs), max(ys)), lambda d, ox, oy: d.polygon([(x - ox, y - oy) for x, y in P], fill=hx(fill)))
    def arc(self, c, r, a0, a1, fill, width):
        x, y = c[0] * S, c[1] * S; R = r * S
        self._go((x - R, y - R, x + R, y + R), lambda d, ox, oy: d.arc((x - R - ox, y - R - oy, x + R - ox, y + R - oy), a0, a1, fill=hx(fill), width=int(width * S)), pad=int(width * S))
    def scrim(self, box, a0, a1, color="#000000", vertical=True):
        x0, y0, x1, y1 = [int(v * S) for v in box]; w, h = x1 - x0, y1 - y0
        g = Image.linear_gradient("L"); g = g.resize((w, h)) if vertical else g.rotate(90).resize((w, h))
        al = g.point(lambda v: int(a0 * 255 + (a1 - a0) * 255 * v / 255)); solid = Image.new("RGBA", (w, h), hx(color)); solid.putalpha(al); self.im.alpha_composite(solid, (x0, y0))
    def text(self, xy, s, font, fill="#F4EFE6", anchor="la", shadow=None, outline=None, tracking=0):
        x, y = xy[0] * S, xy[1] * S; col = hx(fill); fs = font.size
        tw = font.getlength(s) + (len(s) - 1) * tracking * S
        bx0 = x - (tw / 2 if anchor[0] == "m" else (tw if anchor[0] == "r" else 0)); bb = (bx0 - 8, y - fs * 1.4, bx0 + tw + 8, y + fs * 1.6)
        if shadow:
            dx, dy, blur, sc = shadow
            self._go((bb[0] + dx * S, bb[1] + dy * S, bb[2] + dx * S, bb[3] + dy * S), lambda d, ox, oy: d.text((x + dx * S - ox, y + dy * S - oy), s, font=font, fill=hx(sc), anchor=anchor), blur=blur * S)
        def dr(d, ox, oy):
            if tracking:
                cx = bx0
                for ch in s: d.text((cx - ox, y - oy), ch, font=font, fill=col, anchor="l" + anchor[1]); cx += font.getlength(ch) + tracking * S
            else: d.text((x - ox, y - oy), s, font=font, fill=col, anchor=anchor, stroke_width=int(outline[0] * S) if outline else 0, stroke_fill=hx(outline[1]) if outline else None)
        self._go(bb, dr, pad=8)
    def tw(self, s, font): return font.getlength(s) / S
    def paste(self, img, xy, size=None, opacity=1.0):
        if size: img = img.resize((max(1, int(size[0] * S)), max(1, int(size[1] * S))), Image.LANCZOS)
        if opacity < 1: a = img.getchannel("A").point(lambda v: int(v * opacity)); img = img.copy(); img.putalpha(a)
        x, y = int(xy[0] * S), int(xy[1] * S)
        if x < 0 or y < 0:
            img = img.crop((max(0, -x), max(0, -y), img.width, img.height)); x, y = max(0, x), max(0, y)
        self.im.alpha_composite(img, (x, y))
    def glyph(self, name, xy, h=40, opacity=1.0, down=False):
        p = f"{OUT}/glyphs/png/2x/{name}.png"; g = Image.open(p).convert("RGBA"); w = g.width * h / g.height
        if down: xy = (xy[0], xy[1] + h * 0.05)
        self.paste(g, xy, (w, h), opacity); return w
    def gw(self, name, h): g = Image.open(f"{OUT}/glyphs/png/2x/{name}.png"); return g.width * h / g.height
    def icon(self, name, xy, px, color, opacity=1.0): self.paste(icon_img(name, color, int(px * S)), xy, (px, px), opacity)
    def soft_ellipse(self, box, color, a, blur):
        x0, y0, x1, y1 = [v * S for v in box]
        self._go((x0, y0, x1, y1), lambda d, ox, oy: d.ellipse((x0 - ox, y0 - oy, x1 - ox, y1 - oy), fill=hx(color, int(255 * a))), blur=blur * S)
    def glow(self, c, r, color, a=0.5):
        self.soft_ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), color, a, r * 0.5)
    def save(self, path):
        im = self.im.resize((self.w, self.h), Image.LANCZOS).convert("RGB"); im.save(path, optimize=True); print("SAVED", path, im.size); return im
