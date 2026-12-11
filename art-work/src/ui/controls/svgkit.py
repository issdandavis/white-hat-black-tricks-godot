"""Tiny SVG helpers + text-to-outline (fontTools) so glyph SVGs need no fonts at runtime."""
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from tokens import FONTS, C
_cache = {}
def font(name="inter", wght=700, opsz=18):
    k = (name, wght, opsz)
    if k not in _cache:
        f = TTFont(FONTS[name]); axes = {a.axisTag: a for a in f["fvar"].axes}
        loc = {}
        if "wght" in axes: loc["wght"] = wght
        if "opsz" in axes: loc["opsz"] = opsz
        if "wdth" in axes: loc["wdth"] = 100
        _cache[k] = instancer.instantiateVariableFont(f, loc)
    return _cache[k]
def text_d(text, size, cx, cy, name="inter", wght=700, anchor="middle"):
    """Return (svg path d, width px). Text is centred on cx horizontally and on cap-height around cy vertically."""
    f = font(name, wght); gs = f.getGlyphSet(); cm = f.getBestCmap(); upem = f["head"].unitsPerEm; s = size / upem
    cap = f["OS/2"].sCapHeight * s
    names = [cm[ord(ch)] for ch in text]; adv = [gs[n].width * s for n in names]; total = sum(adv)
    x = cx - total / 2 if anchor == "middle" else cx
    y = cy + cap / 2; ds = []
    for n, a in zip(names, adv):
        pen = SVGPathPen(gs, ntos=lambda v: "%.2f" % v); gs[n].draw(TransformPen(pen, (s, 0, 0, -s, x, y))); ds.append(pen.getCommands()); x += a
    return " ".join(ds), total
def text(text, size, cx, cy, fill, name="inter", wght=700, anchor="middle"):
    d, w = text_d(text, size, cx, cy, name, wght, anchor); return f'<path d="{d}" fill="{fill}"/>'
def svg(w, h, body, title=""):
    t = f"<title>{title}</title>" if title else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{t}{body}</svg>'
def rr(x, y, w, h, r, fill="none", stroke=None, sw=3, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{s} {extra}/>'
def circ(cx, cy, r, fill="none", stroke=None, sw=3, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{s} {extra}/>'
def path(d, fill="none", stroke=None, sw=3, extra=""):
    s = f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' if stroke else ""
    return f'<path d="{d}" fill="{fill}"{s} {extra}/>'
def line(x1, y1, x2, y2, stroke, sw=3, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" {extra}/>'
