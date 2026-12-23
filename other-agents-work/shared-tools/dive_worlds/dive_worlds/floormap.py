"""PNG floor maps and a 'system window' world card (Pillow). Pure drawing: no assets, fonts from the system.

floor_map(world, floor_index, path) -> path ; world_card(world, path) -> path ; render_all(world, out_dir) -> [paths]
Raises EnvironmentError when Pillow is missing (CLI exit 3).
"""
import math
import os

from . import data as D

try:
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
except Exception:  # pragma: no cover - environment
    Image = None

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu", "/usr/share/fonts/TTF"]
RANK_COLORS = {"E": "#9aa5b1", "D": "#5cf28a", "C": "#4aa8ff", "B": "#c46bff", "A": "#ffb238", "S": "#ff3d6b"}
EDGE_STYLE = {"dive_path": "solid", "dive_bridge": "double", "dive_locked": "lock", "dive_hidden": "dotted", "dive_gate": "gate"}
CELL = 180


def _need_pil():
    if Image is None:
        raise EnvironmentError("Pillow (PIL) is required for PNG maps: pip install pillow")


def _font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _mono(size):
    for d in FONT_DIRS:
        p = os.path.join(d, "DejaVuSansMono.ttf")
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return _font(size)


def rgb(h, a=None):
    t = tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    return t + (a,) if a is not None else t


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def _gradient(w, h, top, bottom):
    img = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(img)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=mix(top, bottom, y / max(1, h - 1)))
    return img


def _dashed(d, p0, p1, color, width, dash=14, gap=10):
    (x0, y0), (x1, y1) = p0, p1
    L = math.hypot(x1 - x0, y1 - y0)
    if L == 0:
        return
    ux, uy = (x1 - x0) / L, (y1 - y0) / L
    t = 0.0
    while t < L:
        e = min(L, t + dash)
        d.line([(x0 + ux * t, y0 + uy * t), (x0 + ux * e, y0 + uy * e)], fill=color, width=width)
        t = e + gap


def _icon(d, kind, cx, cy, s, col):
    if kind == "safe_town":      # house
        d.polygon([(cx - s, cy), (cx, cy - s), (cx + s, cy)], outline=col, width=4)
        d.rectangle([cx - s * 0.7, cy, cx + s * 0.7, cy + s * 0.9], outline=col, width=4)
    elif kind == "trial":        # star
        pts = []
        for i in range(10):
            ang = -math.pi / 2 + i * math.pi / 5
            rr = s if i % 2 == 0 else s * 0.45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, outline=col, width=4)
    elif kind == "puzzle":       # diamond with dot
        d.polygon([(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)], outline=col, width=4)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=col)
    elif kind == "code_lock":    # </>
        f = _mono(int(s * 1.3))
        d.text((cx, cy), "</>", fill=col, font=f, anchor="mm")
    elif kind == "mob_arena":    # crossed blades
        d.line([(cx - s, cy - s), (cx + s, cy + s)], fill=col, width=5)
        d.line([(cx + s, cy - s), (cx - s, cy + s)], fill=col, width=5)
        d.ellipse([cx - s * 0.35, cy - s * 0.35, cx + s * 0.35, cy + s * 0.35], outline=col, width=3)
    elif kind == "boss_gate":    # crown
        d.polygon([(cx - s, cy + s * 0.6), (cx - s, cy - s * 0.5), (cx - s * 0.45, cy), (cx, cy - s * 0.8),
                   (cx + s * 0.45, cy), (cx + s, cy - s * 0.5), (cx + s, cy + s * 0.6)], outline=col, width=4)
    elif kind == "hidden":       # dotted eye
        d.ellipse([cx - s, cy - s * 0.55, cx + s, cy + s * 0.55], outline=col, width=3)
        d.ellipse([cx - s * 0.3, cy - s * 0.3, cx + s * 0.3, cy + s * 0.3], fill=col)


def _lock(d, cx, cy, col, bg):
    d.rounded_rectangle([cx - 13, cy - 4, cx + 13, cy + 16], 4, fill=bg, outline=col, width=3)
    d.arc([cx - 9, cy - 18, cx + 9, cy + 4], 180, 360, fill=col, width=3)


def _speed_lines(img, cx, cy, r0, r1, col, n=56, seed=1):
    import random
    rr = random.Random(seed)
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for i in range(n):
        a = i * 2 * math.pi / n + rr.uniform(-0.03, 0.03)
        ra = r0 + rr.uniform(0, 30)
        w = rr.choice([1, 2, 2, 3])
        d.line([(cx + ra * math.cos(a), cy + ra * math.sin(a)), (cx + r1 * math.cos(a), cy + r1 * math.sin(a))],
               fill=col + (rr.randint(60, 150),), width=w)
    img.alpha_composite(ov) if img.mode == "RGBA" else img.paste(ov, (0, 0), ov)


def floor_map(world, fi, path, cell=CELL):
    _need_pil()
    fl = world["floors"][fi - 1]
    P = world["palette"]
    cols, rows = fl["grid"]
    mx, top, foot = 40, 120, 130
    W, H = mx * 2 + cols * cell, top + rows * cell + foot + 20
    W = max(W, 760)
    bg = rgb(P["ui_bg"])
    img = _gradient(W, H, mix(bg, (0, 0, 0), 0.35), mix(bg, rgb(P["sky_horizon"]), 0.18)).convert("RGBA")
    d = ImageDraw.Draw(img)
    ox = (W - cols * cell) // 2
    oy = top
    # grid
    for c in range(cols + 1):
        d.line([(ox + c * cell, oy), (ox + c * cell, oy + rows * cell)], fill=rgb(P["ui_border"], 28), width=1)
    for r in range(rows + 1):
        d.line([(ox, oy + r * cell), (ox + cols * cell, oy + r * cell)], fill=rgb(P["ui_border"], 28), width=1)
    pos = {rm["id"]: rm for rm in fl["rooms"]}

    def ctr(rid):
        c, r = pos[rid]["cell"]
        return (ox + c * cell + cell / 2, oy + r * cell + cell / 2)
    # neon glow layer for edges + rooms
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    crit = set(zip(fl["critical_path"], fl["critical_path"][1:]))
    for e in fl["edges"]:
        p0, p1 = ctr(e["a"]), ctr(e["b"])
        st = EDGE_STYLE.get(e["kind"], "solid")
        col = {"solid": rgb(P["accent2"]), "double": rgb(P["accent2"]), "lock": rgb(D.ZONE_DEFAULT_COLORS["dive_code"]),
               "dotted": (170, 170, 180), "gate": rgb(P["warning"])}[st]
        if st != "dotted":
            g.line([p0, p1], fill=col + (150,), width=22 if ((e["a"], e["b"]) in crit) else 16)
    glow = glow.filter(ImageFilter.GaussianBlur(9))
    img.alpha_composite(glow)
    d = ImageDraw.Draw(img)
    for e in fl["edges"]:
        p0, p1 = ctr(e["a"]), ctr(e["b"])
        st = EDGE_STYLE.get(e["kind"], "solid")
        if st == "solid":
            d.line([p0, p1], fill=rgb(P["accent2"]), width=8 if (e["a"], e["b"]) in crit else 5)
        elif st == "double":
            dx, dy = (p1[1] - p0[1]), -(p1[0] - p0[0])
            L = math.hypot(dx, dy) or 1
            dx, dy = dx / L * 5, dy / L * 5
            d.line([(p0[0] + dx, p0[1] + dy), (p1[0] + dx, p1[1] + dy)], fill=rgb(P["accent2"]), width=3)
            d.line([(p0[0] - dx, p0[1] - dy), (p1[0] - dx, p1[1] - dy)], fill=rgb(P["accent2"]), width=3)
        elif st == "lock":
            d.line([p0, p1], fill=rgb(D.ZONE_DEFAULT_COLORS["dive_code"]), width=7)
        elif st == "dotted":
            _dashed(d, p0, p1, (190, 190, 200), 4, dash=6, gap=9)
        elif st == "gate":
            d.line([p0, p1], fill=rgb(P["warning"]), width=10)
    # rooms
    rglow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    rg = ImageDraw.Draw(rglow)
    inset = 24
    for rm in fl["rooms"]:
        c, r = rm["cell"]
        x0, y0 = ox + c * cell + inset, oy + r * cell + inset
        col = rgb(D.ZONE_DEFAULT_COLORS[D.ARCHETYPES[rm["archetype"]]["zone"]])
        if rm["archetype"] == "boss_gate":
            col = rgb(P["warning"])
        rg.rounded_rectangle([x0 - 6, y0 - 6, x0 + cell - 2 * inset + 6, y0 + cell - 2 * inset + 6], 22, fill=col + (120,))
    rglow = rglow.filter(ImageFilter.GaussianBlur(12))
    img.alpha_composite(rglow)
    d = ImageDraw.Draw(img)
    f_lab, f_id, f_small = _font(17, True), _font(13), _font(12, True)
    for rm in fl["rooms"]:
        c, r = rm["cell"]
        x0, y0 = ox + c * cell + inset, oy + r * cell + inset
        x1, y1 = x0 + cell - 2 * inset, y0 + cell - 2 * inset
        col = rgb(D.ZONE_DEFAULT_COLORS[D.ARCHETYPES[rm["archetype"]]["zone"]])
        if rm["archetype"] == "boss_gate":
            col = rgb(P["warning"])
        fill = mix(bg, col, 0.22)
        d.rounded_rectangle([x0, y0, x1, y1], 18, fill=fill + (255,), outline=col, width=4)
        if rm["archetype"] == "hidden":
            d.rounded_rectangle([x0 + 6, y0 + 6, x1 - 6, y1 - 6], 14, outline=col + (160,), width=1)
        cx, cy = (x0 + x1) / 2, y0 + 48
        _icon(d, rm["archetype"], cx, cy, 22, col)
        d.text((cx, y1 - 38), rm["label"].upper(), fill=rgb(P["ui_text"]), font=f_lab, anchor="mm")
        d.text((cx, y1 - 17), rm["id"], fill=mix(rgb(P["ui_text"]), bg, 0.35), font=f_id, anchor="mm")
        if rm.get("grants"):
            gx, gy = x1 - 16, y0 + 16
            d.polygon([(gx, gy - 9), (gx + 9, gy), (gx, gy + 9), (gx - 9, gy)], fill=rgb("#ffd166"), outline=(40, 30, 0))
        if rm["archetype"] == "boss_gate":
            d.text((x0 + 10, y0 + 8), f"needs {len(rm.get('requires', []))}", fill=rgb("#ffd166"), font=f_small)
        if rm["archetype"] == "safe_town":
            d.text((x0 + 10, y0 + 8), "START" if fi == 1 else "ARRIVE", fill=rgb(P["ui_text"]), font=f_small)
    for e in fl["edges"]:
        if e["kind"] == "dive_locked":
            p0, p1 = ctr(e["a"]), ctr(e["b"])
            _lock(d, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 4, rgb(D.ZONE_DEFAULT_COLORS["dive_code"]), bg)
    # header
    rk = world["rank"]
    _speed_lines(img, 70, 62, 34, 120, rgb(RANK_COLORS[rk]), n=40, seed=world["seed"] + fi)
    d = ImageDraw.Draw(img)
    d.ellipse([40, 32, 100, 92], fill=rgb(P["ui_bg"]), outline=rgb(RANK_COLORS[rk]), width=5)
    d.text((70, 62), rk, fill=rgb(RANK_COLORS[rk]), font=_font(34, True), anchor="mm")
    d.text((118, 30), world["name"], fill=rgb(P["ui_text"]), font=_font(28, True))
    sub = f"{fl['name']}   |   {world['theme_label']}   |   seed {world['seed']}"
    if fl.get("red_gate"):
        sub += "   |   RED GATE"
    d.text((118, 68), sub, fill=rgb(P["ui_border"]), font=_font(16))
    if world.get("keywords"):
        d.text((118, 90), "gate code: " + world["keywords"]["gate_code"], fill=rgb(P["accent"]), font=_font(14, True))
    # legend
    ly = oy + rows * cell + 22
    lx = 30
    f_leg = _font(13)
    for a in D.ARCHETYPES:
        col = rgb(D.ZONE_DEFAULT_COLORS[D.ARCHETYPES[a]["zone"]]) if a != "boss_gate" else rgb(P["warning"])
        d.rounded_rectangle([lx, ly, lx + 18, ly + 18], 4, fill=mix(bg, col, 0.3), outline=col, width=2)
        d.text((lx + 24, ly + 9), D.ARCHETYPES[a]["label"], fill=rgb(P["ui_text"]), font=f_leg, anchor="lm")
        lx += 24 + int(d.textlength(D.ARCHETYPES[a]["label"], font=f_leg)) + 18
        if lx > W - 140:
            lx, ly = 30, ly + 26
    ly += 30
    lx = 30
    for kind, lab in [("dive_path", "path"), ("dive_bridge", "light bridge"), ("dive_locked", "code-locked door"),
                      ("dive_hidden", "hidden passage"), ("dive_gate", "boss gate")]:
        st = EDGE_STYLE[kind]
        col = {"solid": rgb(P["accent2"]), "double": rgb(P["accent2"]), "lock": rgb(D.ZONE_DEFAULT_COLORS["dive_code"]),
               "dotted": (190, 190, 200), "gate": rgb(P["warning"])}[st]
        if st == "dotted":
            _dashed(d, (lx, ly + 9), (lx + 40, ly + 9), col, 4, 6, 7)
        elif st == "double":
            d.line([(lx, ly + 6), (lx + 40, ly + 6)], fill=col, width=2)
            d.line([(lx, ly + 12), (lx + 40, ly + 12)], fill=col, width=2)
        else:
            d.line([(lx, ly + 9), (lx + 40, ly + 9)], fill=col, width=6)
        d.text((lx + 48, ly + 9), lab, fill=rgb(P["ui_text"]), font=f_leg, anchor="lm")
        lx += 48 + int(d.textlength(lab, font=f_leg)) + 22
    gx = lx + 4
    if gx < W - 120:
        d.polygon([(gx, ly), (gx + 9, ly + 9), (gx, ly + 18), (gx - 9, ly + 9)], fill=rgb("#ffd166"))
        d.text((gx + 16, ly + 9), "sigil", fill=rgb(P["ui_text"]), font=f_leg, anchor="lm")
    img.convert("RGB").save(path, optimize=True)
    return path


def _wrap(text, font, width, d):
    out = []
    for para in text.split("\n"):
        line = ""
        for wd in para.split(" "):
            t = (line + " " + wd).strip()
            if d.textlength(t, font=font) <= width:
                line = t
            else:
                if line:
                    out.append(line)
                line = wd
        out.append(line)
    return out


def world_card(world, path, floor_pngs=None):
    """A 1600x900 'status window' card: stats, the first scenario window, floor thumbnails, palette and tags."""
    _need_pil()
    P = world["palette"]
    W, H = 1600, 900
    bg = rgb(P["ui_bg"])
    img = _gradient(W, H, rgb(P["sky_top"]), mix(rgb(P["sky_horizon"]), bg, 0.45)).convert("RGBA")
    _speed_lines(img, 300, 250, 60, 900, rgb(P["accent"]), n=90, seed=world["seed"])
    d = ImageDraw.Draw(img)

    def window(x0, y0, x1, y1, title):
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle([x0 - 4, y0 - 4, x1 + 4, y1 + 4], 16, outline=rgb(P["ui_border"], 200), width=10)
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(8)))
        dd = ImageDraw.Draw(img)
        dd.rounded_rectangle([x0, y0, x1, y1], 14, fill=bg + (225,), outline=rgb(P["ui_border"]), width=3)
        dd.rectangle([x0 + 3, y0 + 3, x1 - 3, y0 + 40], fill=mix(bg, rgb(P["ui_border"]), 0.25) + (255,))
        dd.text(((x0 + x1) / 2, y0 + 22), title, fill=rgb(P["ui_text"]), font=_font(20, True), anchor="mm")
        return dd
    # status window
    dd = window(40, 40, 600, 520, "[ GATE STATUS ]")
    rk = world["rank"]
    dd.ellipse([70, 100, 170, 200], fill=bg, outline=rgb(RANK_COLORS[rk]), width=6)
    dd.text((120, 150), rk, fill=rgb(RANK_COLORS[rk]), font=_font(60, True), anchor="mm")
    dd.text((195, 105), world["name"], fill=rgb(P["ui_text"]), font=_font(30, True))
    dd.text((195, 148), f"{world['theme_label']}  ·  {world['tone']}", fill=rgb(P["accent"]), font=_font(18))
    if world.get("keywords"):
        dd.text((195, 176), "gate code: " + world["keywords"]["gate_code"], fill=rgb(P["accent2"]), font=_font(16, True))
    s = world["stats"]
    rows = [("Floors", world["floors_count"]), ("Rooms", s["rooms"]), ("Sigils", s["sigils"]), ("Code locks", s["code_locks"]),
            ("Hidden rooms", s["hidden_rooms"]), ("Red gate", f"floor {world['red_gate']['floor']}" if world.get("red_gate") else "no"),
            ("Overflow", f"after {world['overflow']['after_days']} days -> {world['overflow']['leak_site']}" if world.get("overflow") else "none"),
            ("Watchers", ", ".join(world["watchers"]))]
    y = 222
    fk, fv = _font(17, True), _font(17)
    for k, v in rows:
        dd.text((70, y), k, fill=rgb(P["ui_border"]), font=fk)
        for i, ln in enumerate(_wrap(str(v), fv, 340, dd)[:2]):
            dd.text((230, y + i * 22), ln, fill=rgb(P["ui_text"]), font=fv)
        y += 28 + (22 if len(_wrap(str(v), fv, 340, dd)) > 1 else 0)
    # scenario window
    sc = next((m["text"] for m in world["messages"] if m["trigger"] == "on_enter_floor:1" and m["style"] == "scenario"), "")
    dd = window(40, 545, 600, 860, "[ SCENARIO ]")
    fm = _mono(15)
    y = 595
    for ln in _wrap(sc, fm, 520, dd)[:12]:
        dd.text((65, y), ln, fill=rgb(P["ui_text"]), font=fm)
        y += 21
    # floors window with thumbnails
    dd = window(640, 40, 1560, 700, "[ FLOOR MAPS ]")
    thumbs = floor_pngs or []
    n = max(1, len(thumbs))
    colsn = 1 if n == 1 else 2 if n <= 4 else 3
    rowsn = math.ceil(n / colsn)
    aw, ah = (1540 - 660) // colsn, (690 - 60 - 50) // rowsn
    for i, p in enumerate(thumbs):
        try:
            t = Image.open(p).convert("RGBA")
        except Exception:
            continue
        t.thumbnail((aw - 16, ah - 16))
        cx = 660 + (i % colsn) * aw + (aw - t.width) // 2
        cy = 100 + (i // colsn) * ah + (ah - t.height) // 2
        img.alpha_composite(t, (cx, cy))
    dd = ImageDraw.Draw(img)
    # palette + tags
    dd = window(640, 725, 1560, 860, "[ PALETTE · LIGHT · MUSIC ]")
    x = 665
    for k in ("sky_top", "sky_horizon", "ground", "accent", "accent2", "ui_border", "warning"):
        dd.rounded_rectangle([x, 780, x + 56, 820], 8, fill=rgb(P[k]), outline=(255, 255, 255), width=1)
        dd.text((x + 28, 832), k.replace("_", " "), fill=rgb(P["ui_text"]), font=_font(11), anchor="mm")
        x += 70
    dd.text((x + 20, 782), f"light: {world['lighting']['preset']}", fill=rgb(P["ui_text"]), font=_font(16))
    dd.text((x + 20, 808), f"music: {world['music']['world']['cue']} ({world['music']['world']['bpm']} bpm)",
            fill=rgb(P["ui_text"]), font=_font(16))
    img.convert("RGB").save(path, optimize=True)
    return path


def render_all(world, out_dir):
    _need_pil()
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for fl in world["floors"]:
        paths.append(floor_map(world, fl["index"], os.path.join(out_dir, f"floor_{fl['index']}.png")))
    card = world_card(world, os.path.join(out_dir, "world_card.png"), floor_pngs=paths)
    return paths + [card]
