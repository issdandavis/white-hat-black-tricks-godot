#!/usr/bin/env python3
"""Region map for White Hat, Black Tricks (design layout only).

Writes docs/region_map.png and docs/region_map.md from the data below.
Edit REGION below and re-run:  python3 tools/region_map.py

Everything here is fictional and a *layout idea*, not a build. Travel times are
rough design targets in game minutes. The big-city-plus-towns shape follows the
way Project Zomboid's Knox Country is organised (one large city, several towns
strung along roads and a river); no names, shapes, or content are copied from it.
"""
from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT_PNG = ROOT / "docs" / "region_map.png"
OUT_MD = ROOT / "docs" / "region_map.md"

W, H = 1600, 1000          # final size
S = 2                      # supersample factor

# ---------------------------------------------------------------- data ----
CITY = "Spirewater"
RIVER = "Alder River"

PLACES = {
    "spirewater": dict(name="Spirewater", kind="city", xy=(1275, 215),
                       blurb="Skyscraper big city on the river: Crown Row towers, "
                             "Lantern Quarter Dive halls, the Understack."),
    "harbor_end": dict(name="Harbor End", kind="college_town", xy=(520, 735),
                       blurb="Existing college town. Harbor State College on the hill, "
                             "Cafe Row, the last bus at 23:45, the river mouth and harbor."),
    "gantry_ridge": dict(name="Gantry Ridge", kind="town", xy=(640, 370),
                         blurb="Rail-and-highway junction town: big-box strip, the "
                               "Fairgrounds Dive arena."),
    "saltgrass": dict(name="Saltgrass Landing", kind="hamlet", xy=(1010, 395),
                      blurb="Quiet river hamlet: ferry dock, fish shacks, one retired "
                            "engineer's barn."),
}

# river centreline (final-pixel coordinates), city at the top right, mouth at bottom left
RIVER_PTS = [(1520, 40), (1400, 150), (1285, 255), (1150, 350), (1030, 455),
             (910, 550), (790, 635), (665, 715), (545, 790), (430, 855), (320, 915), (200, 975)]

# links: (a, b, mode, minutes, label_offset)
LINKS = [
    ("harbor_end", "gantry_ridge", "rail", 22, (-52, -10)),
    ("gantry_ridge", "spirewater", "rail", 28, (0, -34)),
    ("harbor_end", "gantry_ridge", "hwy", 20, (46, 14)),
    ("gantry_ridge", "spirewater", "hwy", 25, (0, 26)),
    ("harbor_end", "saltgrass", "ferry", 35, (-34, 20)),
    ("saltgrass", "spirewater", "ferry", 40, (38, 6)),
    ("gantry_ridge", "saltgrass", "road", 18, (0, -16)),
]
# how each link bends (waypoints in final px) so they do not sit on top of each other
WAY = {
    ("harbor_end", "gantry_ridge", "rail"): [(550, 625), (585, 470)],
    ("harbor_end", "gantry_ridge", "hwy"): [(498, 625), (560, 460)],
    ("gantry_ridge", "spirewater", "rail"): [(790, 310), (1010, 238), (1150, 212)],
    ("gantry_ridge", "spirewater", "hwy"): [(800, 345), (1030, 290), (1160, 258)],
    ("gantry_ridge", "saltgrass", "road"): [(800, 405)],
}
MODE_STYLE = {
    "rail": dict(color=(40, 40, 60), width=5, dash=None, name="Regional rail"),
    "hwy": dict(color=(214, 120, 30), width=7, dash=None, name="Route 9 highway and express bus"),
    "ferry": dict(color=(30, 120, 200), width=5, dash=(18, 12), name="River ferry"),
    "road": dict(color=(120, 120, 120), width=4, dash=(10, 8), name="County road"),
}

DIVE_SPOTS = [
    ("Lantern Quarter Dive halls", (1130, 172)),
    ("Pixel Arcade, Cafe Row", (586, 752)),
    ("Fairgrounds Dive arena", (560, 345)),
]

NOTES = [
    "Not to scale. Times are rough design targets in game minutes.",
    "Local Harbor Transit loop in Harbor End is unchanged: last bus leaves Cafe Row 23:45.",
    "Last express rail Spirewater to Harbor End: 22:55 departs, 23:40 arrives. Miss it and you wait until morning.",
]

# ------------------------------------------------------------- drawing ----
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(FONT_DIR + name, size * S)


def sc(p):
    return (p[0] * S, p[1] * S)


def scl(pts):
    return [sc(p) for p in pts]


def smooth(points, n=14):
    """Catmull-Rom spline through points."""
    if len(points) < 3:
        return points
    pts = [points[0]] + list(points) + [points[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for t in [k / n for k in range(n)]:
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    out.append(points[-1])
    return out


def dashed(draw, pts, color, width, dash):
    """Dashed polyline; the on/off pattern carries across segments."""
    on, off = dash[0] * S, dash[1] * S
    period = on + off
    pos = 0.0  # distance travelled along the whole line
    for a, b in zip(pts, pts[1:]):
        x0, y0 = a
        x1, y1 = b
        dist = math.hypot(x1 - x0, y1 - y0)
        if dist == 0:
            continue
        ux, uy = (x1 - x0) / dist, (y1 - y0) / dist
        t = 0.0
        while t < dist:
            phase = (pos + t) % period
            if phase < on:
                run = min(on - phase, dist - t)
                draw.line([(x0 + ux * t, y0 + uy * t), (x0 + ux * (t + run), y0 + uy * (t + run))],
                          fill=color, width=width * S)
            else:
                run = min(period - phase, dist - t)
            t += run
        pos += dist


def path_for(a, b, mode):
    if mode == "ferry":
        river = smooth(RIVER_PTS, 16)
        def near(pt):
            return min(range(len(river)), key=lambda i: math.hypot(river[i][0] - pt[0], river[i][1] - pt[1]))
        ia, ib = near(PLACES[a]["xy"]), near(PLACES[b]["xy"])
        seg = river[min(ia, ib):max(ia, ib) + 1]
        if ia > ib:
            seg = seg[::-1]
        return [PLACES[a]["xy"]] + seg + [PLACES[b]["xy"]]
    pa = PLACES[a]["xy"]
    pb = PLACES[b]["xy"]
    way = WAY.get((a, b, mode), [])
    return smooth([pa] + way + [pb], 12)


def point_at(pts, frac=0.5):
    seglens = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seglens)
    target = total * frac
    acc = 0
    for (a, b), L in zip(zip(pts, pts[1:]), seglens):
        if acc + L >= target:
            t = (target - acc) / L if L else 0
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        acc += L
    return pts[-1]


def label_box(draw, xy, text, fill=(255, 255, 255), outline=(60, 60, 60), size=14, bold=True):
    f = font(size, bold)
    x, y = sc(xy)
    bbox = draw.textbbox((0, 0), text, font=f)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad = 6 * S
    draw.rounded_rectangle([x - w / 2 - pad, y - h / 2 - pad, x + w / 2 + pad, y + h / 2 + pad],
                           radius=6 * S, fill=fill, outline=outline, width=S)
    draw.text((x - w / 2 - bbox[0], y - h / 2 - bbox[1]), text, font=f, fill=(30, 30, 30))


def text_c(draw, xy, text, size=16, bold=False, fill=(20, 20, 20), anchor="mm"):
    draw.text(sc(xy), text, font=font(size, bold), fill=fill, anchor=anchor)


def draw_tower_cluster(draw, cx, cy):
    rnd = random.Random(7)
    base_cols = [(70, 80, 105), (88, 98, 126), (60, 68, 92), (102, 112, 140)]
    towers = []
    for i in range(22):
        x = cx - 120 + (i % 11) * 22 + rnd.randint(-4, 4)
        row = i // 11
        w = rnd.randint(12, 20)
        hgt = rnd.randint(38, 120) if row == 0 else rnd.randint(24, 80)
        y_base = cy + 28 + row * 34
        towers.append((x, y_base, w, hgt))
    towers.sort(key=lambda t: t[1])
    for x, yb, w, hgt in towers:
        col = rnd.choice(base_cols)
        draw.rectangle([x * S, (yb - hgt) * S, (x + w) * S, yb * S], fill=col, outline=(30, 34, 50), width=S)
        for wy in range(int(yb - hgt + 6), int(yb - 4), 9):
            for wx in range(int(x + 3), int(x + w - 3), 6):
                if rnd.random() < 0.55:
                    draw.rectangle([wx * S, wy * S, (wx + 2) * S, (wy + 3) * S], fill=(255, 226, 140))
    # a landmark spire
    draw.polygon([sc((cx + 3, cy - 150)), sc((cx - 5, cy - 90)), sc((cx + 11, cy - 90))],
                 fill=(200, 205, 225), outline=(30, 34, 50))
    draw.rectangle([sc((cx - 5, cy - 90)), sc((cx + 11, cy + 28))], fill=(120, 130, 160), outline=(30, 34, 50))


def draw_house(draw, x, y, s=1.0, wall=(235, 220, 190), roof=(170, 80, 70)):
    w, h = 20 * s, 14 * s
    draw.rectangle([sc((x - w / 2, y)), sc((x + w / 2, y + h))], fill=wall, outline=(60, 50, 40), width=S)
    draw.polygon([sc((x - w / 2 - 3, y)), sc((x, y - 11 * s)), sc((x + w / 2 + 3, y))], fill=roof, outline=(60, 50, 40))


def draw_dive_glyph(draw, x, y):
    # a little cabinet / rig glyph: purple square with a play triangle
    draw.rounded_rectangle([sc((x - 10, y - 10)), sc((x + 10, y + 10))], radius=3 * S, fill=(120, 60, 200), outline=(40, 20, 80), width=S)
    draw.polygon([sc((x - 3, y - 5)), sc((x - 3, y + 5)), sc((x + 5, y))], fill=(255, 255, 255))


def render():
    img = Image.new("RGB", (W * S, H * S), (234, 238, 226))
    d = ImageDraw.Draw(img)

    # land texture: light patches
    rnd = random.Random(3)
    for _ in range(90):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        r = rnd.randint(30, 90)
        shade = rnd.choice([(226, 233, 214), (240, 242, 230), (222, 230, 208)])
        d.ellipse([sc((x - r, y - r * 0.6)), sc((x + r, y + r * 0.6))], fill=shade)

    # sea (bottom-left) and river
    d.polygon(scl([(0, 880), (150, 900), (260, 960), (240, 1000), (0, 1000)]), fill=(150, 200, 235))
    d.ellipse([sc((-60, 880)), sc((330, 1060))], fill=(150, 200, 235))
    river = smooth(RIVER_PTS, 16)
    n = len(river)
    for i in range(n - 1):
        t = i / (n - 1)
        wdt = int(20 + 28 * t)  # widens toward the mouth
        d.line([sc(river[i]), sc(river[i + 1])], fill=(150, 200, 235), width=wdt * S)
    for i in range(n - 1):
        t = i / (n - 1)
        wdt = int(20 + 28 * t) - 6
        d.line([sc(river[i]), sc(river[i + 1])], fill=(170, 214, 243), width=max(wdt, 6) * S)

    # forest blobs
    for cx, cy in [(300, 420), (820, 180), (880, 760), (1260, 560), (1420, 420), (180, 560), (420, 220), (1100, 700)]:
        for _ in range(16):
            x, y = cx + rnd.randint(-50, 50), cy + rnd.randint(-34, 34)
            d.ellipse([sc((x - 9, y - 9)), sc((x + 9, y + 9))], fill=(150, 190, 140))

    # links (draw ferry first so it sits on the water)
    order = ["ferry", "road", "hwy", "rail"]
    for mode in order:
        st = MODE_STYLE[mode]
        for a, b, m, minutes, off in LINKS:
            if m != mode:
                continue
            pts = [sc(p) for p in path_for(a, b, m)]
            if st["dash"]:
                dashed(d, pts, st["color"], st["width"], st["dash"])
            else:
                d.line(pts, fill=st["color"], width=st["width"] * S, joint="curve")
                if mode == "rail":  # sleepers
                    for k in range(0, len(pts) - 1, 3):
                        (x0, y0), (x1, y1) = pts[k], pts[k + 1]
                        dx, dy = x1 - x0, y1 - y0
                        L = math.hypot(dx, dy) or 1
                        nx, ny = -dy / L, dx / L
                        d.line([(x0 - nx * 6 * S, y0 - ny * 6 * S), (x0 + nx * 6 * S, y0 + ny * 6 * S)], fill=st["color"], width=2 * S)

    # places
    for key, p in PLACES.items():
        x, y = p["xy"]
        if p["kind"] == "city":
            d.ellipse([sc((x - 200, y - 90)), sc((x + 180, y + 120))], fill=(210, 214, 226))
            draw_tower_cluster(d, x, y)
        elif p["kind"] == "college_town":
            d.ellipse([sc((x - 95, y - 70)), sc((x + 80, y + 55))], fill=(214, 226, 200))
            for dx, dy in [(-50, 8), (-28, 22), (-70, -8), (20, 26), (46, 10), (-8, 38), (-40, 40), (30, -10)]:
                draw_house(d, x + dx, y + dy, 0.8)
            # college on the hill: bigger building with flag
            d.rectangle([sc((x - 12, y - 52)), sc((x + 22, y - 30))], fill=(236, 226, 196), outline=(60, 50, 40), width=S)
            d.polygon([sc((x - 14, y - 52)), sc((x + 5, y - 66)), sc((x + 24, y - 52))], fill=(130, 60, 70), outline=(60, 50, 40))
            d.line([sc((x + 5, y - 66)), sc((x + 5, y - 80))], fill=(60, 50, 40), width=2 * S)
            d.polygon([sc((x + 5, y - 80)), sc((x + 18, y - 76)), sc((x + 5, y - 72))], fill=(220, 60, 60))
        elif p["kind"] == "town":
            d.ellipse([sc((x - 70, y - 44)), sc((x + 70, y + 44))], fill=(222, 226, 210))
            for dx, dy in [(-34, 6), (-12, 18), (14, 10), (36, 2), (-4, -14), (24, 24), (-40, 22)]:
                draw_house(d, x + dx, y + dy, 0.85, roof=(110, 120, 170))
            # rail junction mark
            d.ellipse([sc((x - 7, y - 7)), sc((x + 7, y + 7))], fill=(255, 255, 255), outline=(40, 40, 60), width=2 * S)
        else:  # hamlet
            d.ellipse([sc((x - 44, y - 28)), sc((x + 44, y + 28))], fill=(224, 230, 214))
            for dx, dy in [(-18, 4), (4, 10), (20, -2)]:
                draw_house(d, x + dx, y + dy, 0.7, roof=(150, 110, 70))
            d.rectangle([sc((x + 28, y + 14)), sc((x + 48, y + 20))], fill=(120, 90, 60))  # dock

    # dive spots
    for name, (x, y) in DIVE_SPOTS:
        draw_dive_glyph(d, x, y)

    # labels
    text_c(d, (1275, 98), "SPIREWATER", 30, True)
    text_c(d, (1275, 124), "skyscraper big city", 15)
    text_c(d, (428, 706), "HARBOR END", 24, True, (20, 20, 20), "rm")
    text_c(d, (428, 730), "college town", 14, False, (20, 20, 20), "rm")
    text_c(d, (428, 748), "Harbor State College", 14, False, (20, 20, 20), "rm")
    text_c(d, (640, 316), "GANTRY RIDGE", 20, True)
    text_c(d, (1010, 352), "SALTGRASS LANDING", 18, True)
    for name, (x, y) in DIVE_SPOTS:
        pass
    text_c(d, (1116, 172), "Lantern Quarter Dive halls", 12, False, (70, 30, 140), "rm")
    text_c(d, (600, 752), "Pixel Arcade", 12, False, (70, 30, 140), "lm")
    text_c(d, (545, 345), "Fairgrounds Dive arena", 12, False, (70, 30, 140), "rm")
    text_c(d, (1118, 215), "Crown Row", 12, False, (60, 60, 80))
    text_c(d, (1360, 295), "the Understack", 12, False, (60, 60, 80))
    text_c(d, (350, 835), "the harbor", 15, False, (40, 90, 140))
    text_c(d, (1110, 540), RIVER, 18, False, (40, 90, 140))

    # link time labels
    for a, b, m, minutes, off in LINKS:
        pts = path_for(a, b, m)
        x, y = point_at(pts, 0.5)
        st = MODE_STYLE[m]
        label_box(d, (x + off[0], y + off[1]), f"{minutes} min", outline=st["color"], size=13)

    # title
    text_c(d, (30, 28), "White Hat, Black Tricks: the region (design layout)", 26, True, (20, 20, 30), "lm")
    text_c(d, (30, 58), "Spirewater big city, Harbor End college town by the river, and two smaller towns", 15, False, (60, 60, 70), "lm")

    # legend
    lx, ly = 30, 100
    d.rounded_rectangle([sc((lx - 10, ly - 12)), sc((lx + 310, ly + 164))], radius=10 * S, fill=(255, 255, 255), outline=(150, 150, 150), width=S)
    text_c(d, (lx, ly + 6), "Legend", 15, True, (20, 20, 20), "lm")
    yy = ly + 34
    for mode in ["rail", "hwy", "ferry", "road"]:
        st = MODE_STYLE[mode]
        if st["dash"]:
            dashed(d, [sc((lx, yy)), sc((lx + 60, yy))], st["color"], st["width"], st["dash"])
        else:
            d.line([sc((lx, yy)), sc((lx + 60, yy))], fill=st["color"], width=st["width"] * S)
        text_c(d, (lx + 74, yy), st["name"], 13, False, (20, 20, 20), "lm")
        yy += 24
    draw_dive_glyph(d, lx + 10, yy + 4)
    text_c(d, (lx + 32, yy + 4), "Dive arcade or hall (arcade and VR)", 13, False, (20, 20, 20), "lm")
    yy += 28
    text_c(d, (lx, yy + 4), "Boxes show rough minutes (game time).", 12, False, (60, 60, 70), "lm")

    # info box
    bx, by = 1010, 700
    bw, bh = 560, 270
    d.rounded_rectangle([sc((bx, by)), sc((bx + bw, by + bh))], radius=10 * S, fill=(255, 255, 255), outline=(150, 150, 150), width=S)
    text_c(d, (bx + 16, by + 20), "Trips from Harbor End (design targets)", 15, True, (20, 20, 20), "lm")
    rows = [
        "Gantry Ridge: rail 22 min, highway 20 min",
        "Spirewater: express rail 45 min, highway 45 min",
        "Spirewater by river ferry via Saltgrass: 75 min",
        "Saltgrass Landing by ferry: 35 min",
        "Last express rail home from Spirewater:",
        "   leaves 22:55, arrives 23:40",
        "Last local bus leaves Cafe Row 23:45.",
        "Miss it and Jules waits for morning.",
    ]
    yy = by + 52
    for r in rows:
        text_c(d, (bx + 16, yy), r, 13, False, (20, 20, 20), "lm")
        yy += 24
    text_c(d, (bx + 16, by + bh - 18), "Not to scale. Fictional. Layout idea, not a build.", 12, False, (90, 90, 100), "lm")

    # compass
    cx, cy = 1520, 940
    d.ellipse([sc((cx - 26, cy - 26)), sc((cx + 26, cy + 26))], fill=(255, 255, 255), outline=(120, 120, 120), width=S)
    d.polygon([sc((cx, cy - 22)), sc((cx - 8, cy + 6)), sc((cx + 8, cy + 6))], fill=(60, 60, 80))
    text_c(d, (cx, cy + 16), "N", 12, True, (40, 40, 40))

    return img.resize((W, H), Image.LANCZOS)


# ------------------------------------------------------------- markdown ----
def build_md():
    lines = []
    A = lines.append
    A("# Region map: Spirewater, Harbor End, and the towns between")
    A("")
    A("Generated by `tools/region_map.py`. Edit the data at the top of that script and re-run it to change the picture and this file.")
    A("")
    A("![Region map](region_map.png)")
    A("")
    A("This is a design layout, not a build. All names are original and fictional. The big-city-plus-towns shape is a loose layout reference to the way Project Zomboid's Knox Country is organised (one very large city and several smaller towns on roads and a river). No names, shapes, or content are copied from it. See the design doc's Works Cited for the sources.")
    A("")
    A("## Places")
    A("")
    A("| Place | Kind | What it is |")
    A("| --- | --- | --- |")
    for p in PLACES.values():
        kind = {"city": "Big city", "college_town": "College town (existing)", "town": "Town", "hamlet": "Small town"}[p["kind"]]
        A(f"| {p['name']} | {kind} | {p['blurb']} |")
    A("")
    A("## Links and rough travel times")
    A("")
    A("| From | To | By | Minutes |")
    A("| --- | --- | --- | --- |")
    for a, b, m, minutes, _ in LINKS:
        A(f"| {PLACES[a]['name']} | {PLACES[b]['name']} | {MODE_STYLE[m]['name']} | {minutes} |")
    A(f"| Harbor End | Spirewater | Express rail (via Gantry Ridge) | 45 |")
    A(f"| Harbor End | Spirewater | Highway or express bus | 45 |")
    A(f"| Harbor End | Spirewater | River ferry via Saltgrass Landing | 75 |")
    A("")
    A("Times are rough design targets in game minutes, not measured and not built. Each leg is also in the other direction.")
    A("")
    A("## The last-bus rule and the big-city trip")
    A("")
    for n in NOTES:
        A(f"- {n}")
    A("- Harbor End is about half a kilometre across in the current greybox, so from the rail station near Old Mill Square to Cafe Row is a short run.")
    A("")
    A("## Dive spots")
    A("")
    for name, _ in DIVE_SPOTS:
        A(f"- {name}")
    A("")
    A("## Reference notes (layout reference only)")
    A("")
    A("- Project Zomboid's Knox Country is used only as the idea of one very large skyscraper city plus several smaller towns. PZwiki is community-maintained and its Louisville page says it was last updated for an older build (42.11.0). Relative positions of PZ's towns were not verified from game files.")
    A("- Dive modes echo common arcade-shooter shapes listed for Call of Duty: Black Ops 6's launch. Verified for that list only; every mode name here is original.")
    A("- Code Lyoko was not verified from an official source and is only a genre label. Sword Art Online and Ready Player One are cited from their publishers' pages in the design doc.")
    A("- All minutes and names are unbuilt design targets.")
    A("")
    A("Works Cited (MLA, accessed 4 Dec. 2026):")
    A("")
    A('- Doster, S. E. "All The Black Ops 6 Modes At Launch." GameSpot, 16 Oct. 2024, www.gamespot.com/gallery/call-of-duty-black-ops-6-modes/2900-5869/.')
    A('- "Louisville." PZwiki, pzwiki.net/wiki/Louisville. Page last updated for an older game build (42.11.0).')
    A("")
    A("## Rules that never change on this map")
    A("")
    A("- People keep their own routines. No one in any town follows or seeks out Jules.")
    A("- Everything in a Dive is fictional and sandboxed. No real network, no real target.")
    A("- No new partnerships. Nothing here is a license or a crossover.")
    A("")
    return "\n".join(lines)


def main():
    OUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    img = render()
    img.save(OUT_PNG, optimize=True)
    OUT_MD.write_text(build_md(), encoding="utf-8")
    print(f"wrote {OUT_PNG} ({OUT_PNG.stat().st_size} bytes, {img.size[0]}x{img.size[1]})")
    print(f"wrote {OUT_MD} ({OUT_MD.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
