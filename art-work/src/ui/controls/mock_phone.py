"""10 phone in-game, 2400x1080 (20:9 landscape)."""
import math
from ui_parts import *
from mock_world import BD
def dashed(cv, p0, p1, col, w=2, dash=14, gap=10):
    (x0, y0), (x1, y1) = p0, p1; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; t = 0
    while t < L:
        e = min(t + dash, L); cv.line((x0 + ux * t, y0 + uy * t), (x0 + ux * e, y0 + uy * e), col, w); t += dash + gap
def note(cv, x, y, text, anchor="la", pt=None):
    f = F("inter", 20, 600); w = cv.tw(text, f); x0 = x if anchor == "la" else x - w
    cv.rect((x0 - 10, y - 5, x0 + w + 10, y + 32), 10, ("#08242A", 220), (C["celadon"], 200), 2); cv.text((x0, y), text, f, C["celadon"], "la")
    if pt: cv.line((x0 + w / 2, y + 32 if pt[1] > y else y - 5), pt, (C["celadon"], 220), 2); cv.circle(pt, 5, C["celadon"])
def m10():
    W, H = 2400, 1080; cv = Canvas(W, H); cv.backdrop(f"{BD}/lw_ui_dive_arch_approach.png")
    cv.scrim((0, 700, W, H), 0.0, 0.40, "#0A0908", True); hud_scrim(cv, 1100, 200, "#06161A")
    L, R, T, B = 96, 64, 24, 34
    fd = F("fredoka", 26, 600); fm = F("plex_mono", 26); sh = (0, 2, 5, ("#000000", 190)); y = T + 22
    cv.text((L + 24, y), "Lampwell Threshold", fd, C["electrum"], "la", shadow=sh); x = L + 24 + cv.tw("Lampwell Threshold", fd) + 24
    for i in range(3):
        cx, cy = x + 12 + i * 30, y + 17; cv.poly([(cx, cy - 11), (cx + 11, cy), (cx, cy + 11), (cx - 11, cy)], C["electrum"])
    cv.text((x + 3 * 30 + 18, y), "1:42", fm, C["paper"], "la", shadow=sh)
    # pause
    cv.circle((W - R - 44, T + 62), 38, ("#2B2A33", 215), (C["paper"], 150), 2); cv.icon("pause", (W - R - 44 - 16, T + 62 - 16), 32, C["paper"])
    # prompts: far diamond at the arch, focused Use at the lamp
    prompt(cv, 1250, 560, "dive", "Log out", state="far")
    prompt(cv, 410, 676, "use", "Use", None, state="focused", touch=True)
    # floating stick (thumb landed here)
    sx, sy = 640, 836; cv.circle((sx, sy), 118, ("#F4EFE6", 36), ("#F4EFE6", 150), 3); cv.circle((sx + 46, sy - 34), 52, ("#F4EFE6", 120), ("#F4EFE6", 220), 3)
    cv.circle((sx, sy), 118 + 14, None, ("#F4EFE6", 40), 2)
    # buttons
    for i, ic in enumerate(("smile", "board", "map")):
        bx = W - R - 56 - i * 132; by = H - B - 70 - (0 if i == 0 else 0)
        cv.circle((bx, by), 52, ("#2B2A33", 225), (C["paper"], 170), 3); cv.icon(ic, (bx - 20, by - 20), 40, C["paper"])
    # notch + gesture bar + rounded corners
    cv.rect((-30, 430, 30, 650), 24, "#000000"); cv.rect((W / 2 - 150, H - 16, W / 2 + 150, H - 9), 4, (C["paper"], 190))
    # safe-area guide
    g = (C["celadon"], 150)
    for p0, p1 in (((L, T), (W - R, T)), ((L, H - B), (W - R, H - B)), ((L, T), (L, H - B)), ((W - R, T), (W - R, H - B))): dashed(cv, p0, p1, g, 2)
    note(cv, L + 12, H - B - 108, "Safe area: 96 left (notch side) · 64 right · 24 top · 34 bottom")
    note(cv, 1160, T + 14, "HUD line: 26 px type, same order as the 1080p one")
    note(cv, 900, 860, "Floating stick: appears under the thumb, ring 236 px, 60 %", pt=(sx + 118, sy + 10))
    note(cv, 120, 462, "Tap the pill (78 px tall)", pt=(330, 646))
    note(cv, W - R - 12, H - B - 224, "Gesture · Board · Map: 104 px buttons, 28 px apart", "ra", pt=(W - R - 56 - 132, H - B - 128))
    # rounded phone corners
    m = Image.new("L", (W * S, H * S), 255); ImageDraw.Draw(m).rounded_rectangle((0, 0, W * S - 1, H * S - 1), 70 * S, fill=0)
    blk = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 255)); blk.putalpha(m); cv.im.alpha_composite(blk)
    cv.save(f"{OUT}/mockups/10_phone_ingame_2400x1080.png")
if __name__ == "__main__": m10()
