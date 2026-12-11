#!/usr/bin/env python3
"""Render the Day Summary phone mockup (1080x1920) for Gamer Grok.

Output: art-work/proposed_for_gamer_grok/core_loop_visuals/DAY_SUMMARY_MOCKUP.png
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path("/workspace/college-hacker-game/art-work")
OUT = ROOT / "proposed_for_gamer_grok/core_loop_visuals/DAY_SUMMARY_MOCKUP.png"
FONTDIR = Path("/usr/share/fonts/truetype/sand-box/google")
INTER = FONTDIR / "Inter/Inter-VariableFont_opsz,wght.ttf"
PLEX = FONTDIR / "IBM Plex Serif"
MONO = FONTDIR / "IBM Plex Mono"

# 1080x1920 reference (CORE_LOOP_VISUAL_NOTES.md §4)
W, H = 1080, 1920
PAD = 64

NIGHT = (26, 25, 22, 255)
PAPER = (244, 239, 230, 255)
INK = (28, 27, 26, 255)
MUTE = (106, 101, 96, 255)
RULE = (74, 107, 98, 255)
REBEL = (196, 132, 74, 255)
KIND = (201, 162, 39, 255)
COLD = (90, 110, 128, 255)
GOLD = (255, 204, 64, 255)
BUTTON = (43, 42, 51, 255)
HAIR = (224, 216, 204, 255)
PAPER_SHADOW = (12, 11, 10, 70)

SHOTS = ROOT / "proposed_for_gamer_grok/characters_3d/ingame_check/shots"


def inter(size: int, weight: int = 400, opsz: float = 18) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(INTER), size)
    font.set_variation_by_axes([opsz, weight])
    return font


def plex(size: int, name: str = "Medium") -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(PLEX / f"IBMPlexSerif-{name}.ttf"), size)


def plex_italic(size: int, name: str = "Regular") -> ImageFont.FreeTypeFont:
    # Regular italic is IBMPlexSerif-Italic.ttf; others are e.g. MediumItalic.
    fname = "IBMPlexSerif-Italic.ttf" if name == "Regular" else f"IBMPlexSerif-{name}Italic.ttf"
    return ImageFont.truetype(str(PLEX / fname), size)


def mono(size: int, name: str = "Medium") -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(MONO / f"IBMPlexMono-{name}.ttf"), size)


def _text_w(draw: ImageDraw.ImageDraw, text: str, font) -> float:
    return draw.textlength(text, font=font)


def rounded_rect(draw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def card_with_shadow(base: Image.Image, box, radius=28, fill=PAPER):
    x0, y0, x1, y1 = box
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((x0, y0 + 8, x1, y1 + 12), radius=radius, fill=PAPER_SHADOW)
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    base.alpha_composite(shadow)
    d = ImageDraw.Draw(base)
    rounded_rect(d, box, radius, fill)


def paper_grain(card: Image.Image, box, amount=7):
    x0, y0, x1, y1 = [int(v) for v in box]
    w, h = x1 - x0, y1 - y0
    noise = np.random.default_rng(7).integers(-amount, amount + 1, (h, w, 1), dtype=np.int16)
    crop = np.array(card.crop((x0, y0, x1, y1))).astype(np.int16)
    crop[:, :, :3] = np.clip(crop[:, :, :3] + noise, 0, 255)
    card.paste(Image.fromarray(crop.astype(np.uint8)), (x0, y0))


def circular_portrait(path: Path, size: int) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    lum = arr[:, :, :3].astype(np.float32).mean(axis=2)
    # ignore near-black studio backdrops
    ys, xs = np.where(lum > 28)
    if len(xs) < 50:
        cx, cy = im.width / 2, im.height * 0.42
        side = min(im.width, im.height) * 0.7
    else:
        x0, x1 = int(xs.min()), int(xs.max())
        y0, y1 = int(ys.min()), int(ys.max())
        cx = (x0 + x1) / 2
        # Head-biased square: do not use full shoulder width.
        side = min(im.width, im.height, (y1 - y0) * 0.92, (x1 - x0) * 0.62)
        cy = y0 + side * 0.46
    half = side / 2
    box = [cx - half, cy - half, cx + half, cy + half]
    # Clamp and shrink so the box stays inside the image.
    if box[0] < 0:
        box[2] -= box[0]
        box[0] = 0
    if box[1] < 0:
        box[3] -= box[1]
        box[1] = 0
    if box[2] > im.width:
        box[0] -= box[2] - im.width
        box[2] = im.width
    if box[3] > im.height:
        box[1] -= box[3] - im.height
        box[3] = im.height
    box[0] = max(0, box[0])
    box[1] = max(0, box[1])
    # Force a square after clamping.
    bw, bh = box[2] - box[0], box[3] - box[1]
    side = min(bw, bh)
    box = (box[0] + (bw - side) / 2, box[1], box[0] + (bw - side) / 2 + side, box[1] + side)
    face = im.resize((size, size), Image.Resampling.LANCZOS, box=box)
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).ellipse((1, 1, size - 2, size - 2), fill=255)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(face, (0, 0))
    out.putalpha(mask)
    return out


def night_backdrop() -> Image.Image:
    img = Image.new("RGBA", (W, H), NIGHT)
    arr = np.array(img).astype(np.float32)
    yy = np.linspace(0, 1, H)[:, None]
    xx = np.linspace(0, 1, W)[None, :]
    # faint warm window glow, upper-right, like a Harbor End night
    glow = np.exp(-((xx - 0.78) ** 2) / 0.18 - ((yy - 0.12) ** 2) / 0.10)
    arr[:, :, 0] += glow * 28
    arr[:, :, 1] += glow * 16
    arr[:, :, 2] += glow * 6
    # soft vignette
    vig = 1 - 0.18 * ((xx - 0.5) ** 2 + (yy - 0.5) ** 2) * 2
    arr[:, :, :3] *= vig[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    grain = np.random.default_rng(3).integers(-4, 5, (H, W, 1), dtype=np.int16)
    a = np.array(img).astype(np.int16)
    a[:, :, :3] = np.clip(a[:, :, :3] + grain, 0, 255)
    return Image.fromarray(a.astype(np.uint8), "RGBA")


def draw_status_bar(d: ImageDraw.ImageDraw):
    d.text((PAD, 28), "11:52", font=inter(28, 500, 20), fill=(236, 230, 220, 230))
    # simple signal / battery, no brand
    x = W - PAD
    # battery
    d.rounded_rectangle((x - 52, 34, x, 56), 3, outline=(236, 230, 220, 200), width=2)
    d.rectangle((x, 40, x + 4, 50), fill=(236, 230, 220, 200))
    d.rounded_rectangle((x - 48, 38, x - 10, 52), 1, fill=GOLD)
    # dots for signal
    for i, r in enumerate((3, 5, 7, 9)):
        cx = x - 78 + i * 14
        d.rectangle((cx, 56 - r * 2, cx + 8, 56), fill=(236, 230, 220, 200))


def draw_diamond(base: Image.Image, cx: int, cy: int, arm: int, morning, evening):
    """morning/evening are (rule_rebel, kind_cold) in -3..+3; +kind is up, +rebel is right."""
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)

    def pt(rx, ky):
        return (cx + (rx / 3.0) * arm, cy - (ky / 3.0) * arm)

    # diamond
    diamond = [pt(-3, 0), pt(0, 3), pt(3, 0), pt(0, -3)]
    d.polygon(diamond, fill=(255, 255, 255, 40), outline=None)
    d.line(diamond + [diamond[0]], fill=HAIR, width=3, joint="curve")
    # axes
    d.line([pt(-3, 0), pt(3, 0)], fill=(*HAIR[:3], 255), width=2)
    d.line([pt(0, -3), pt(0, 3)], fill=(*HAIR[:3], 255), width=2)
    # tick marks at ±1, ±2
    for i in (1, 2, 3):
        t = 8 if i < 3 else 0
        for sx, sy in ((i, 0), (-i, 0), (0, i), (0, -i)):
            if t:
                if sy == 0:
                    d.line([(pt(sx, sy)[0], pt(sx, sy)[1] - t), (pt(sx, sy)[0], pt(sx, sy)[1] + t)], fill=MUTE, width=2)
                else:
                    d.line([(pt(sx, sy)[0] - t, pt(sx, sy)[1]), (pt(sx, sy)[0] + t, pt(sx, sy)[1])], fill=MUTE, width=2)

    # morning ghost
    mx, my = pt(*morning)
    r = 11
    d.ellipse((mx - r, my - r, mx + r, my + r), outline=MUTE, width=3)
    d.ellipse((mx - 4, my - 4, mx + 4, my + 4), fill=MUTE)

    # evening point + arrow
    ex, ey = pt(*evening)
    d.line([(mx, my), (ex, ey)], fill=GOLD, width=5)
    # arrow head
    ang = math.atan2(ey - my, ex - mx)
    ah = 16
    p1 = (ex - ah * math.cos(ang - 0.4), ey - ah * math.sin(ang - 0.4))
    p2 = (ex - ah * math.cos(ang + 0.4), ey - ah * math.sin(ang + 0.4))
    d.polygon([(ex, ey), p1, p2], fill=GOLD)
    d.ellipse((ex - 13, ey - 13, ex + 13, ey + 13), fill=GOLD, outline=INK, width=2)

    base.alpha_composite(overlay)

    d2 = ImageDraw.Draw(base)
    lab = inter(22, 500, 16)
    # pole labels
    def center_label(text, x, y, fill):
        w = d2.textlength(text, font=lab)
        d2.text((x - w / 2, y), text, font=lab, fill=fill)

    center_label("KIND", cx, cy - arm - 44, KIND)
    center_label("COLD", cx, cy + arm + 12, COLD)
    # side labels, vertically centered on the axis tips
    rw = d2.textlength("RULE-KEEPER", font=lab)
    d2.text((cx - arm - rw - 16, cy - 14), "RULE-KEEPER", font=lab, fill=RULE)
    d2.text((cx + arm + 16, cy - 14), "REBEL", font=lab, fill=REBEL)



def time_bar(base: Image.Image, box, slices):
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    w, h = x1 - x0, y1 - y0
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    total = sum(v for _, v, _ in slices)
    x = 0.0
    for i, (name, val, color) in enumerate(slices):
        sw = w * (val / total)
        right = w if i == len(slices) - 1 else int(round(x + sw))
        ld.rectangle((int(round(x)), 0, right, h), fill=color)
        x += sw
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), h / 2, fill=255)
    alpha = layer.split()[3]
    from PIL import ImageChops
    layer.putalpha(ImageChops.multiply(alpha, mask))
    base.alpha_composite(layer, (x0, y0))
    ImageDraw.Draw(base).rounded_rectangle(box, radius=h / 2, outline=HAIR, width=2)


def main():
    img = night_backdrop()
    d = ImageDraw.Draw(img)
    draw_status_bar(d)

    # Header
    d.text((PAD, 100), "TUESDAY", font=inter(24, 500, 16), fill=(236, 230, 220, 200))
    d.text((PAD, 132), "Day 2", font=plex(88, "Medium"), fill=(248, 243, 234, 255))
    d.text((PAD, 232), "You turned in at 11:52 PM", font=inter(32, 400, 18), fill=(220, 214, 204, 230))

    jules = circular_portrait(SHOTS / "v3_jules_face.png", 160)
    # gold ring
    ring = Image.new("RGBA", (168, 168), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((0, 0, 167, 167), outline=GOLD, width=5)
    img.alpha_composite(jules, (W - PAD - 160, 112))
    img.alpha_composite(ring, (W - PAD - 164, 108))

    # Meter card
    meter_box = (PAD, 300, W - PAD, 760)
    card_with_shadow(img, meter_box)
    paper_grain(img, meter_box)
    d = ImageDraw.Draw(img)
    d.text((PAD + 36, 324), "TODAY'S SHIFT", font=inter(24, 500, 16), fill=MUTE)
    # diamond
    draw_diamond(img, cx=W // 2 - 10, cy=500, arm=128, morning=(0, 0), evening=(-1, 1))
    d = ImageDraw.Draw(img)
    quiet = "Mara noticed you waited."
    qf = plex_italic(34, "Regular")
    qw = _text_w(d, quiet, qf)
    d.text(((W - qw) / 2, 676), quiet, font=qf, fill=INK)
    # deltas under the line, not in the KIND header
    dh = inter(24, 500, 16)
    mid = "Kind  +1     Rule-keeper  +1"
    # draw as two coloured runs, centered
    gap = 40
    t1, t2 = "Kind  +1", "Rule-keeper  +1"
    w1, w2 = _text_w(d, t1, dh), _text_w(d, t2, dh)
    x = (W - (w1 + gap + w2)) / 2
    d.text((x, 722), t1, font=dh, fill=KIND)
    d.text((x + w1 + gap, 722), t2, font=dh, fill=RULE)

    # People card
    people_box = (PAD, 784, W - PAD, 1140)
    card_with_shadow(img, people_box)
    paper_grain(img, people_box)
    d = ImageDraw.Draw(img)
    d.text((PAD + 36, 808), "PEOPLE YOU SAW", font=inter(24, 500, 16), fill=MUTE)

    people = [
        (SHOTS / "v3_mara_face.png", "Mara", "Cafe counter, then the last bus."),
        (SHOTS / "v3_theo_face.png", "Theo", "The landing. He brought a soda."),
    ]
    y = 860
    for path, name, beat in people:
        port = circular_portrait(path, 120)
        img.alpha_composite(port, (PAD + 36, y))
        # hairline ring
        rr = Image.new("RGBA", (128, 128), (0, 0, 0, 0))
        ImageDraw.Draw(rr).ellipse((0, 0, 127, 127), outline=HAIR, width=3)
        img.alpha_composite(rr, (PAD + 32, y - 4))
        d = ImageDraw.Draw(img)
        d.text((PAD + 180, y + 18), name, font=inter(36, 600, 20), fill=INK)
        d.text((PAD + 180, y + 68), beat, font=inter(28, 400, 18), fill=MUTE)
        y += 140

    # Ledger card
    ledger_box = (PAD, 1164, W - PAD, 1560)
    card_with_shadow(img, ledger_box)
    paper_grain(img, ledger_box)
    d = ImageDraw.Draw(img)
    d.text((PAD + 36, 1188), "MONEY", font=inter(24, 500, 16), fill=MUTE)
    d.text((PAD + 36, 1232), "$16", font=mono(56, "Medium"), fill=INK)
    d.text((PAD + 200, 1258), "from  $20", font=mono(28, "Regular"), fill=MUTE)

    lines = [("Latte debt, paid", "−$4"), ("Bus fare", "$0")]
    ly = 1324
    for label, amt in lines:
        d.text((PAD + 36, ly), label, font=inter(28, 400, 16), fill=INK)
        aw = _text_w(d, amt, mono(28, "Medium"))
        # money column ends before the time column (card mid + a bit)
        d.text((PAD + 500 - aw, ly), amt, font=mono(28, "Medium"), fill=INK)
        ly += 44
    d.line((PAD + 36, 1410, PAD + 500, 1410), fill=HAIR, width=2)

    # Time column on the right of the same card
    tx = PAD + 540
    d.text((tx, 1188), "TIME", font=inter(24, 500, 16), fill=MUTE)
    d.text((tx, 1232), "9:10 AM – 11:52 PM", font=mono(26, "Medium"), fill=INK)

    # 9:10 AM–11:52 PM = 14 h 42 m. Slices sum to that.
    slices = [
        ("Class", 2.00, (74, 107, 98, 255)),
        ("Town", 7.50, (201, 162, 39, 255)),
        ("Dive", 0.20, (62, 122, 118, 255)),
        ("Travel", 0.42, (196, 132, 74, 255)),
        ("Open", 4.58, (168, 161, 152, 255)),
    ]
    bar_box = (tx, 1290, W - PAD - 36, 1322)
    time_bar(img, bar_box, slices)
    d = ImageDraw.Draw(img)

    # legend, two columns so five slices fit
    lf = inter(22, 400, 14)

    def stamp_of(val, name):
        mins = int(round((val - int(val)) * 60))
        if val >= 1:
            return f"{name}  {int(val)}h {mins:02d}m" if mins else f"{name}  {int(val)}h"
        return f"{name}  {mins}m"

    for i, (name, val, color) in enumerate(slices):
        col = i // 3
        row = i % 3
        lx = tx + col * 200
        ly = 1350 + row * 34
        d.rounded_rectangle((lx, ly + 6, lx + 16, ly + 22), 3, fill=color)
        d.text((lx + 24, ly), stamp_of(val, name), font=lf, fill=INK)
    d.text((tx, 1464), "Dive was the Training Room, 12 min.", font=inter(22, 400, 14), fill=MUTE)

    # Wake up button
    btn = (PAD, 1620, W - PAD, 1788)
    # soft shadow
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((btn[0], btn[1] + 8, btn[2], btn[3] + 10), 28, fill=(0, 0, 0, 80))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    rounded_rect(d, btn, 28, BUTTON)
    label = "Wake up"
    bf = inter(40, 600, 20)
    bw = _text_w(d, label, bf)
    d.text(((W - bw) / 2, 1674), label, font=bf, fill=GOLD)

    # home indicator
    hx0, hx1 = W // 2 - 90, W // 2 + 90
    d.rounded_rectangle((hx0, 1860, hx1, 1876), 8, fill=(236, 230, 220, 160))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(OUT, "PNG", optimize=True)
    print(f"wrote {OUT} {img.size} {OUT.stat().st_size}")


if __name__ == "__main__":
    main()
