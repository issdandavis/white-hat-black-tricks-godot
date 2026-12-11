"""Original control glyph set (keyboard keycaps, Xbox-style + PlayStation-style pad glyphs, mouse, touch). Drawn here, not copied.
Run with the venv python (cairosvg):  /workspace/ui-venv/bin/python glyphs.py
Writes ui/controls/glyphs/svg/*.svg and png/1x, png/2x (1x = viewBox px, 2x = double), plus glyph_index.json.
Text is converted to outlines (Inter, SIL OFL) so the SVGs need no font. Grid: every glyph is 64 px tall; width = 64 * units."""
import os, json, math, cairosvg
from tokens import C, OUT
from svgkit import *
G = f"{OUT}/glyphs"; INK, PAPER, LIP, PHI = C["ink"], C["paper"], C["lip"], C["paper_hi"]
index = {}
def save(name, w, body, group, desc):
    s = svg(w, 64, body, name)
    open(f"{G}/svg/{name}.svg", "w").write(s)
    for sc, d in ((1, "1x"), (2, "2x")):
        cairosvg.svg2png(bytestring=s.encode(), write_to=f"{G}/png/{d}/{name}.png", scale=sc)
    index[name] = dict(group=group, w=w, h=64, desc=desc)

# ---------------- keycaps ----------------
def keycap(name, label, units=1.0, size=28, body_extra="", desc=""):
    W = int(64 * units)
    b = rr(2, 8, W - 4, 54, 13, LIP, INK, 3) + rr(2, 2, W - 4, 50, 13, PAPER, INK, 3) + rr(8, 7, W - 16, 38, 9, PHI)
    if label: b += text(label, size, W / 2, 26, INK, wght=700)
    save(name, W, b + body_extra, "keyboard", desc or f"keycap {label}")
def arrow_cap(name, ang):
    cx, cy = 32, 26; pts = [(0, -10), (9, 7), (-9, 7)]; r = math.radians(ang)
    pp = [(cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)) for x, y in pts]
    keycap(name, "", 1, body_extra=path("M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" % (*pp[0], *pp[1], *pp[2]), INK, INK, 2), desc="arrow key")
LETTERS = "abcdefghijklmnopqrstuvwxyz"
for ch in LETTERS: keycap(f"kbd_{ch}", ch.upper())
for d in "0123456789": keycap(f"kbd_{d}", d)
for i in range(1, 13): keycap(f"kbd_f{i}", f"F{i}", size=24)
for n, lab, u, sz in [("shift", "Shift", 1.75, 20), ("ctrl", "Ctrl", 1.5, 20), ("alt", "Alt", 1.25, 20), ("space", "Space", 3.5, 20), ("tab", "Tab", 1.25, 20),
                      ("enter", "Enter", 1.75, 20), ("esc", "Esc", 1.25, 20), ("backspace", "Bksp", 1.5, 20), ("capslock", "Caps", 1.5, 20), ("delete", "Del", 1.25, 20)]:
    keycap(f"kbd_{n}", lab, u, sz)
for n, lab in [("bracketleft", "["), ("bracketright", "]"), ("semicolon", ";"), ("apostrophe", "'"), ("comma", ","), ("period", "."), ("slash", "/"),
               ("minus", "-"), ("equal", "="), ("grave", "`"), ("backslash", "\\")]: keycap(f"kbd_{n}", lab)
keycap("kbd_blank", "")
for n, a in (("up", 0), ("right", 90), ("down", 180), ("left", 270)): arrow_cap(f"kbd_{n}", a)

# ---------------- gamepad ----------------
def disc(inner, accent=None, ring=None):
    b = circ(32, 35, 27, LIP, INK, 3) + circ(32, 32, 27, PAPER, INK, 3)
    if ring: b += circ(32, 32, 21, "none", ring, 3.5)
    return b + inner
def face_letter(name, letter, accent, desc):
    save(name, 64, disc(text(letter, 30, 32, 32, accent, wght=800), ring=accent), "xbox", desc)
def face_shape(name, shape, accent, desc):
    if shape == "cross": s = line(21, 21, 43, 43, accent, 5.5) + line(43, 21, 21, 43, accent, 5.5)
    elif shape == "circle": s = circ(32, 32, 12, "none", accent, 5)
    elif shape == "square": s = rr(20, 20, 24, 24, 3, "none", accent, 5)
    else: s = path("M32 18 L45 41 L19 41 Z", "none", accent, 5)
    save(name, 64, disc(s, ring=accent), "ps", desc)
face_letter("xbox_a", "A", C["pad_a"], "bottom face button (Godot JOY_BUTTON_A)"); face_letter("xbox_b", "B", C["pad_b"], "right face button (JOY_BUTTON_B)")
face_letter("xbox_x", "X", C["pad_x"], "left face button (JOY_BUTTON_X)"); face_letter("xbox_y", "Y", C["pad_y"], "top face button (JOY_BUTTON_Y)")
face_shape("ps_cross", "cross", C["pad_x"], "bottom face button (JOY_BUTTON_A)"); face_shape("ps_circle", "circle", C["pad_b"], "right face button (JOY_BUTTON_B)")
face_shape("ps_square", "square", C["pad_pink"], "left face button (JOY_BUTTON_X)"); face_shape("ps_triangle", "triangle", C["pad_a"], "top face button (JOY_BUTTON_Y)")
def bumper(name, label, group, desc):
    b = rr(2, 22, 92, 36, 17, LIP, INK, 3) + rr(2, 16, 92, 36, 17, PAPER, INK, 3) + rr(9, 21, 78, 18, 9, PHI) + text(label, 22, 48, 34, INK, wght=800)
    save(name, 96, b, group, desc)
def trigger(name, label, group, desc):
    d = "M10 56 L15 16 Q17 7 27 7 H69 Q79 7 81 16 L86 56 Q86.5 60 82 60 H14 Q9.5 60 10 56 Z"
    b = path(d, PAPER, INK, 3) + path("M16 43 H80", "none", C["gold"], 5) + text(label, 22, 48, 28, INK, wght=800)
    save(name, 96, b, group, desc)
for n, l in (("lb", "LB"), ("rb", "RB")): bumper(f"xbox_{n}", l, "xbox", "shoulder bumper")
for n, l in (("lt", "LT"), ("rt", "RT")): trigger(f"xbox_{n}", l, "xbox", "analog trigger")
for n, l in (("l1", "L1"), ("r1", "R1")): bumper(f"ps_{n}", l, "ps", "shoulder bumper")
for n, l in (("l2", "L2"), ("r2", "R2")): trigger(f"ps_{n}", l, "ps", "analog trigger")
def stick(name, letter, click=False, move=False, desc=""):
    b = circ(32, 36, 26, C["plate"], INK, 3) + circ(32, 31, 18, C["plate_hi"], INK, 3) + circ(32, 31, 12.5, "none", C["plate_line"], 2.5)
    b += text(letter, 21, 32, 31, PAPER, wght=800)
    if click: b += circ(32, 31, 22, "none", C["gold"], 3.5, 'stroke-dasharray="6 5"')
    if move:
        for ang in (0, 90, 180, 270):
            r = math.radians(ang); cx, cy = 32 + 29 * math.sin(r), 31 - 29 * math.cos(r)
            pts = [(0, -5), (5.5, 4), (-5.5, 4)]; q = [(cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)) for x, y in pts]
            b += path("M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" % (*q[0], *q[1], *q[2]), C["gold"], INK, 2)
    save(name, 64, b, "pad", desc)
stick("pad_ls", "L", desc="left stick (JOY_AXIS_LEFT_X/Y)"); stick("pad_rs", "R", desc="right stick (JOY_AXIS_RIGHT_X/Y)")
stick("pad_ls_click", "L", click=True, desc="left stick press (JOY_BUTTON_LEFT_STICK, L3)"); stick("pad_rs_click", "R", click=True, desc="right stick press (JOY_BUTTON_RIGHT_STICK, R3)")
stick("pad_ls_move", "L", move=True, desc="left stick, any direction (move)"); stick("pad_rs_look", "R", move=True, desc="right stick, any direction (look)")
PLUS = "M22 5 H42 V22 H59 V42 H42 V59 H22 V42 H5 V22 H22 Z"
def dpad(name, hi, desc):
    b = path(PLUS, C["plate_line"], INK, 3)
    arms = {"up": (22, 5, 20, 17), "down": (22, 42, 20, 17), "left": (5, 22, 17, 20), "right": (42, 22, 17, 20)}
    tri = {"up": "M32 10 L38 18 H26 Z", "down": "M32 54 L38 46 H26 Z", "left": "M10 32 L18 26 V38 Z", "right": "M54 32 L46 26 V38 Z"}
    if hi:
        x, y, w, h = arms[hi]; b += rr(x + 1.5, y + 1.5, w - 3, h - 3, 3, C["gold"])
    for k, d in tri.items(): b += path(d, INK if k == hi else PAPER)
    save(name, 64, b, "pad", desc)
dpad("pad_dpad", None, "D-pad"); [dpad(f"pad_dpad_{k}", k, f"D-pad {k} (JOY_BUTTON_DPAD_{k.upper()})") for k in ("up", "down", "left", "right")]
def pill(name, inner, group, desc): save(name, 64, rr(3, 14, 58, 38, 19, LIP, INK, 3, 'transform="translate(0 3)"') + rr(3, 12, 58, 38, 19, PAPER, INK, 3) + inner, group, desc)
three = "".join(line(20, y, 44, y, INK, 3.5) for y in (23, 31, 39))
pill("xbox_menu", three, "xbox", "menu / start (JOY_BUTTON_START)")
pill("xbox_view", rr(20, 22, 18, 14, 3, "none", INK, 3) + rr(26, 27, 18, 14, 3, PAPER, INK, 3), "xbox", "view / back (JOY_BUTTON_BACK)")
pill("ps_options", "".join(line(22, y, 42, y, INK, 3.5) for y in (24, 31, 38)) + circ(46, 24, 2.5, INK), "ps", "options / start (JOY_BUTTON_START)")
pill("ps_create", rr(21, 24, 22, 16, 3, "none", INK, 3) + path("M32 33 V15 M26 21 L32 15 L38 21", "none", INK, 3), "ps", "create / back (JOY_BUTTON_BACK)")

# ---------------- mouse ----------------
def mouse(name, part, desc):
    b = ""
    if part == "left": b += path("M32 5 L32 27 L15 27 V21 A16 16 0 0 1 32 5 Z", C["gold"])
    if part == "right": b += path("M32 5 L32 27 L49 27 V21 A16 16 0 0 0 32 5 Z", C["gold"])
    body = rr(15, 4, 34, 56, 17, PAPER if not part else "none", INK, 3)
    if part: b = rr(15, 4, 34, 56, 17, PAPER) + b
    b += body + line(15, 27, 49, 27, INK, 2.5) + line(32, 4, 32, 27, INK, 2.5) + rr(29, 10, 6, 12, 3, C["gold"] if part == "mid" else PHI, INK, 2)
    if part == "move":
        for a in (0, 90, 180, 270):
            r = math.radians(a); cx, cy = 32 + 29 * math.sin(r), 32 - 29 * math.cos(r)
            if a in (90, 270): cx = 32 + (28 if a == 90 else -28)
            pts = [(0, -4.5), (5, 3.5), (-5, 3.5)]; q = [(cx + x * math.cos(r) - y * math.sin(r), cy + x * math.sin(r) + y * math.cos(r)) for x, y in pts]
            b += path("M%.1f %.1f L%.1f %.1f L%.1f %.1f Z" % (*q[0], *q[1], *q[2]), C["gold"], INK, 2) if a in (90, 270) else ""
    save(name, 64, b, "mouse", desc)
mouse("mouse_left", "left", "left click (MOUSE_BUTTON_LEFT)"); mouse("mouse_right", "right", "right click"); mouse("mouse_middle", "mid", "wheel"); mouse("mouse_move", "move", "move the mouse (look)")

# ---------------- touch ----------------
def tdisc(inner): return circ(32, 35, 27, LIP, INK, 3) + circ(32, 32, 27, PAPER, INK, 3) + inner
def dot(x, y, r=7): return circ(x, y, r, C["gold"], INK, 3)
def arrow(x1, y1, x2, y2):
    a = math.atan2(y2 - y1, x2 - x1); hx, hy = x2, y2
    h = [(hx - 9 * math.cos(a - .5), hy - 9 * math.sin(a - .5)), (hx, hy), (hx - 9 * math.cos(a + .5), hy - 9 * math.sin(a + .5))]
    return line(x1, y1, x2, y2, INK, 4) + path("M%.1f %.1f L%.1f %.1f L%.1f %.1f" % (*h[0], *h[1], *h[2]), "none", INK, 4)
save("touch_tap", 64, tdisc(circ(32, 32, 17, "none", C["steel"], 3) + dot(32, 32, 8)), "touch", "tap")
save("touch_double_tap", 64, tdisc(circ(24, 32, 11, "none", C["steel"], 2.5) + circ(40, 32, 11, "none", C["steel"], 2.5) + dot(24, 32, 5.5) + dot(40, 32, 5.5)), "touch", "double tap")
save("touch_hold", 64, tdisc(path("M32 14 A18 18 0 1 1 15 38", "none", C["linen"], 4.5) + dot(32, 32, 8)), "touch", "press and hold")
for n, (x1, y1, x2, y2) in dict(up=(32, 44, 32, 16), down=(32, 20, 32, 48), left=(44, 32, 16, 32), right=(20, 32, 48, 32)).items():
    save(f"touch_swipe_{n}", 64, tdisc(dot(x1, y1, 5.5) + arrow(x1, y1, x2, y2)), "touch", f"swipe {n}")
save("touch_drag", 64, tdisc(dot(22, 40, 5.5) + path("M22 40 Q22 22 42 22", "none", INK, 4) + path("M36 15 L43 22 L36 29", "none", INK, 4)), "touch", "drag")
save("touch_stick", 64, tdisc(circ(32, 32, 19, "none", C["plate_line"], 3.5, 'stroke-dasharray="5 4"') + circ(32, 32, 9, C["gold"], INK, 3)), "touch", "floating stick")
save("touch_stick_sprint", 64, tdisc(circ(32, 32, 19, "none", C["plate_line"], 3.5, 'stroke-dasharray="5 4"') + dot(32, 17, 7) + path("M24 26 L32 17 L40 26", "none", INK, 3.5)), "touch", "push past the ring (jog; hold 0.6 s to sprint)")
# badges: small chips that sit on the corner of a glyph
def badge(name, label, w=64):
    save(name, w, rr(2, 18, w - 4, 30, 15, C["gold"], INK, 3) + text(label, 20, w / 2, 33, INK, wght=800), "badge", f"modifier badge {label}")
badge("badge_double", "x2"); badge("badge_hold", "hold")
json.dump(index, open(f"{G}/glyph_index.json", "w"), indent=1)
print("GLYPHS", len(index), {g: sum(1 for v in index.values() if v["group"] == g) for g in sorted({v["group"] for v in index.values()})})
