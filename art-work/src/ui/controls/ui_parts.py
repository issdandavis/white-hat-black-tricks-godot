"""Shared drawing for prompts and HUD. All sizes are 1920x1080 reference px. These ARE the spec values (see UI_CONTROLS_SPEC.md)."""
from ui_kit import *
from tokens import PROMPT_TYPES
PILL_H1, PILL_H2, GLYPH_H = 60, 78, 44
SAFE_X, SAFE_Y = 64, 40
def f_verb(): return F("fredoka", 28, 600)
def f_tgt(): return F("inter", 19, 500)
def measure(cv, ptype, verb, target=None, glyph="kbd_e", touch=False):  # target may be the lock reason
    t = PROMPT_TYPES[ptype]; gw = cv.gw(glyph, GLYPH_H) if glyph else 0
    tw = max(cv.tw(verb, f_verb()), cv.tw(target, f_tgt()) if target else 0)
    left = 8 + (gw + 12 if glyph else 14)
    return int(left + 28 + 8 + tw + 24), left
def prompt(cv, ax, ay, ptype, verb, target=None, glyph="kbd_e", state="focused", touch=False, hold=0.0, reason=None, gap=14):
    """Draw one world-space prompt whose anchor (the thing's prompt_anchor, projected) is at (ax, ay). Pill sits above it."""
    t = PROMPT_TYPES[ptype]; acc = t["accent"]
    if state == "far":
        cv.glow((ax, ay), 22, acc, 0.35); d = 11
        cv.poly([(ax, ay - d), (ax + d, ay), (ax, ay + d), (ax - d, ay)], ("#1A1916", 200)); d2 = 9
        cv.poly([(ax, ay - d2), (ax + d2, ay), (ax, ay + d2), (ax - d2, ay)], acc); return (ax, ay)
    two = bool(target) and state in ("focused", "pressed", "locked", "hold")
    if touch: h = 80; two = bool(target)
    else: h = PILL_H2 if two else PILL_H1
    w, left = measure(cv, ptype, verb, (reason or target) if two else None, None if touch else glyph, touch)
    if touch: w = int(max(w + 36, 190)); left = 8 + 56 + 12
    alpha = 0.78 if state == "near" else 0.94
    plate = ("#3A3944" if state == "locked" else t["plate"], int(255 * alpha))
    x0 = ax - w / 2; y0 = ay - gap - 9 - h; x1 = ax + w / 2; y1 = y0 + h
    pressed = state == "pressed"
    fill = (acc, 255) if pressed else plate
    cv.rect((x0, y0, x1, y1), h / 2, fill, (acc, 150) if not pressed else (acc, 255), 2, shadow=(0, 6, 12, ("#000000", 130)))
    cv.poly([(ax - 9, y1 - 1), (ax + 9, y1 - 1), (ax, y1 + 9)], fill)
    cv.circle((ax, ay), 4, acc if not pressed else "#F4EFE6")
    gx = x0 + 8; cy = (y0 + y1) / 2
    if touch:
        cv.glyph("touch_tap", (gx, cy - 28), 56)
        if state in ("focused", "pressed"): cv.circle((gx + 28, cy), 38, None, (acc, 120), 2)
    elif glyph:
        gw = cv.glyph(glyph, (gx, cy - GLYPH_H / 2), GLYPH_H, 1.0, down=pressed)
        if hold > 0: cv.arc((gx + gw / 2, cy), 27, -90, -90 + 360 * hold, acc, 4)
    ix = x0 + left; ink = "#1C1B1A" if pressed else None
    icon_name = "lock" if state == "locked" else t["icon"]; icol = "#1C1B1A" if pressed else ("#8F897E" if state == "locked" else acc)
    cv.icon(icon_name, (ix, cy - 14), 28, icol)
    tx = ix + 36; vcol = "#1C1B1A" if pressed else ("#A39C90" if state == "locked" else "#F4EFE6")
    if two:
        cv.text((tx, y0 + 12), verb, f_verb(), vcol, "la"); cv.text((tx, y0 + 12 + 34), reason or target, f_tgt(), "#1C1B1A" if pressed else "#C9C3B8", "la")
    else: cv.text((tx, cy), verb, f_verb(), vcol, "lm")
    return (x0, y0, x1, y1)
def hud_line(cv, x, y, day=2, clock="9:10 AM", money="$20", energy=None, extra=None, opacity=1.0, scale=1.0):
    """The one-line HUD. Returns the right edge. Day = Fredoka 600 30, values = Inter 600 28 (tabular figures in Godot), separators = mute."""
    fd, fv = F("fredoka", int(30 * scale), 600), F("inter", int(28 * scale), 600)
    sh = (0, 2, 5, ("#000000", int(190 * opacity))); a = int(255 * opacity); paper = (C["paper"], a); sep = ("#A39C90", int(a * 0.9))
    cx = x
    def put(s, font, col):
        nonlocal cx
        cv.text((cx, y), s, font, col, "la", shadow=sh); cx += cv.tw(s, font)
    put(f"Day {day}", fd, paper); put("  ·  ", fv, sep); put(clock, fv, paper); put("  ·  ", fv, sep); put(money, fv, paper)
    if energy is not None:
        put("  ·  ", fv, sep); cv.circle((cx + 7, y + 20 * scale), 6, (C["amber"], a)); cx += 20; put(f"Energy {energy}", fv, (C["amber"], a))
    if extra:
        for label, col in extra: put("  ·  ", fv, sep); put(label, fv, (col, a))
    return cx
def hud_scrim(cv, w=760, h=190, color="#0A0908"): cv.soft_ellipse((-w * 0.45, -h * 1.1, w * 0.85, h * 0.95), color, 0.5, h * 0.35)
def choice_echo(cv, cx, y, text, opacity=1.0):
    f = F("plex_serif_italic", 36)
    cv.text((cx, y), text, f, (C["paper"], int(255 * opacity)), "ma", shadow=(0, 2, 7, ("#000000", int(200 * opacity))))
def subtitle(cv, cx, y, who, line, w=1100):
    f = F("inter", 30, 500); fb = F("inter", 30, 700); full = f"{who}: {line}"; tw = max(cv.tw(full, f) + 60, 420)
    cv.rect((cx - tw / 2, y, cx + tw / 2, y + 64), 12, ("#1A1916", 168))
    cv.text((cx - tw / 2 + 30, y + 32), f"{who}:", fb, C["gold"], "lm"); cv.text((cx - tw / 2 + 30 + cv.tw(f"{who}: ", fb), y + 32), line, f, C["paper"], "lm")
def tip_controls(cv, x, y, glyph="kbd_f1", label="Controls", opacity=0.9):
    w = cv.gw(glyph, 36); lw = cv.tw(label, F("inter", 20, 600))
    cv.rect((x, y, x + w + lw + 36, y + 48), 24, ("#2B2A33", int(180 * opacity)))
    cv.glyph(glyph, (x + 8, y + 6), 36); cv.text((x + 8 + w + 10, y + 24), label, F("inter", 20, 600), (C["paper"], int(255 * opacity)), "lm")
def vignette(cv):
    cv.scrim((0, 760, cv.w, cv.h), 0.0, 0.40, "#0A0908", True)
