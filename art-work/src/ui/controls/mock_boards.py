"""03 prompt anatomy board, 05 HUD states + safe areas board."""
import math
from ui_parts import *
from mock_world import STREET, BD
def head(cv, t, sub):
    cv.text((64, 34), t, F("plex_serif", 46), C["paper"]); cv.text((64, 98), sub, F("inter", 20, 500), C["mute_dk"])
def sec(cv, x, y, label, w):
    cv.text((x, y), label.upper(), F("inter", 16, 700), C["gold"], tracking=2); cv.line((x, y + 28), (x + w, y + 28), (C["paper"], 38), 1)
def small(cv, x, y, s, col="#A39C90", size=15, wght=500, anchor="la"): cv.text((x, y), s, F("inter", size, wght), col, anchor)
def m03():
    cv = Canvas(1920, 1080, C["night"]); head(cv, "Interact prompts", "World-space pill above the thing's prompt_anchor. One full prompt at a time. 1920x1080 reference px; at the project's 1280x720 base multiply by 0.667.")
    sec(cv, 64, 140, "Six action types: icon, accent, verb. Plate #2B2A33 at 94 %, Dive plate #0B2E36", 1266)
    types = [("talk", "Talk", "Mara", "bubble · #FFCC40", "people; verbs: Talk, Chat, Greet"), ("use", "Use", "Your PC", "cog · #5CC4B4", "machines, props; verbs: Use, Open, Read"),
             ("pickup", "Pick up", "Skateboard", "grab · #C4844A", "loose items; verbs: Pick up, Take"),
             ("sit", "Sit", "Green couch", "chair · #7FA8C9", "seats and beds; Sit, Lie down, Get up"), ("door", "Go in", "Mara's Cafe", "door · #FFA45A", "doors, stairs; Go in, Go out, Upstairs"),
             ("dive", "Dive", "Lampwell · Floor 1", "diamond · #3EE0C4", "rigs and the Dive threshold; Dive, Log out")]
    for i, (k, v, tg, cap, sub) in enumerate(types):
        cx = 275 + (i % 3) * 422; ay = 292 + (i // 3) * 168
        prompt(cv, cx, ay, k, v, tg, state="focused")
        small(cv, cx, ay + 16, k.upper() + "  ·  " + cap, C["paper"], 15, 700, "ma"); small(cv, cx, ay + 38, sub, "#A39C90", 14, 500, "ma")
    sec(cv, 64, 540, "States (the Talk prompt; same for all six types)", 1266)
    st = [("far", "FAR  ≤ 6 m", "gold diamond, no text"), ("near", "NEAR  ≤ reach + 1 m", "glyph + verb, 78 %"), ("focused", "FOCUSED  ≤ reach", "+ name line, 94 %"),
          ("pressed", "PRESSED  80 ms", "cap −3 px, accent fill"), ("hold", "HOLD  0.6 s", "ring fills, release cancels"), ("locked", "LOCKED", "grey + lock + reason")]
    for i, (s, a, b) in enumerate(st):
        cx = 169 + i * 211; ay = 665
        if s == "hold": prompt(cv, cx, ay, "sit", "Sit", "Couch", state="focused", hold=0.65)
        elif s == "locked": prompt(cv, cx, ay, "door", "Go in", "Closed", state="locked", reason="Closed until 9")
        elif s == "pressed": prompt(cv, cx, ay, "talk", "Talk", "Dot*", state="pressed")
        else: prompt(cv, cx, ay, "talk", "Talk", "Dot*" if s == "focused" else None, state=s)
        small(cv, cx, ay + 16, a, C["paper"], 14, 700, "ma"); small(cv, cx, ay + 36, b, "#A39C90", 13, 500, "ma")
    sec(cv, 64, 735, "Distance and facing (top-down)", 556)
    ox, oy = 170, 905; k = 18
    for rm, col, lab in ((6, "#FFCC40", "6 m  diamond"), (3.0, "#F4EFE6", "reach + 1 m: pill"), (2.0, "#5CC4B4", "reach 2.0 m: focus")):
        cv.circle((ox, oy), rm * k, None, (col, 190), 2)
    cv.poly([(ox, oy), (ox + 2.0 * k * math.sin(math.radians(-70)), oy - 2.0 * k * math.cos(math.radians(-70))), (ox + 2.0 * k * math.sin(math.radians(70)), oy - 2.0 * k * math.cos(math.radians(70)))], ("#5CC4B4", 70))
    cv.circle((ox, oy), 7, "#F4EFE6"); cv.poly([(ox, oy - 15), (ox + 6, oy - 7), (ox - 6, oy - 7)], "#F4EFE6")
    for (dx, dy, kind) in ((0, -1.5, "focus"), (1.5, -2.7, "near"), (-3, -4.5, "far"), (4.5, 2.5, "far")):
        cv.circle((ox + dx * k, oy + dy * k), 5, {"focus": "#5CC4B4", "near": "#F4EFE6", "far": "#FFCC40"}[kind])
    lx = 300
    for j, (col, t1, t2) in enumerate((("#FFCC40", "6 m", "tell diamond (objective: 12 m)"), ("#F4EFE6", "reach + 1 m", "pill fades in 0.18 s; alpha 0 at the edge"), ("#5CC4B4", "reach 1.6 to 2.2 m (per thing)", "inside the ±70° cone; nearest wins; +0.3 m hysteresis"))):
        y = 775 + j * 60; cv.circle((lx, y + 9), 6, None, (col, 255), 2); small(cv, lx + 18, y, t1, C["paper"], 15, 700); small(cv, lx + 18, y + 21, t2, "#A39C90", 13, 500)
    sec(cv, 660, 735, "Timing", 670)
    rows = [("Appear", 0.18, "#F4EFE6", "ease-out, rises 8 px"), ("Disappear", 0.12, "#F4EFE6", "ease-in"), ("Press feedback", 0.08, "#FFCC40", "cap −3 px, then accent flash 0.12 s"),
            ("Hold ring", 0.60, "#5CC4B4", "linear; release cancels in 0.1 s"), ("Target swap", 0.30, "#7FA8C9", "old out 0.12, new in 0.18; never two full prompts"), ("Distance fade", 1.00, "#C4844A", "alpha over the last metre")]
    for j, (a, sec_, col, note) in enumerate(rows):
        y = 778 + j * 40; small(cv, 660, y, a, C["paper"], 15, 600); cv.rect((800, y + 3, 800 + 220 * sec_, y + 19), 8, col); small(cv, 800 + 220 * sec_ + 10, y + 1, f"{sec_:.2f} s  {note}", "#A39C90", 13, 500)
    # touch panel
    px = 1380; cv.rect((px, 140, 1856, 1030), 22, (C["plate"], 255)); cv.text((px + 24, 160), "PHONE / TOUCH", F("inter", 16, 700), C["gold"], tracking=2)
    prompt(cv, px + 238, 320, "talk", "Talk", "Mara", state="focused", touch=True)
    w, left = measure(cv, "talk", "Talk", "Mara", None, True); w = int(max(w + 36, 190))
    hx0, hx1 = px + 238 - max(w, 192) / 2, px + 238 + max(w, 192) / 2
    cv.rect((hx0 - 6, 320 - 14 - 9 - 96 + 3, hx1 + 6, 320 - 14 - 9 + 3), 20, None, ("#FF40BF", 200), 2)
    small(cv, px + 238, 330, "hit area ≥ 96 x 96 px (48 dp); tap the pill itself", C["paper"], 14, 600, "ma")
    small(cv, px + 238, 352, "no key glyph: tap-ripple icon instead, 80 px tall, 30 px verb", "#A39C90", 13, 500, "ma")
    cv.text((px + 24, 420), "OPTIONAL DOCKED CONTEXT BUTTON", F("inter", 14, 700), "#A39C90", tracking=1)
    cv.circle((px + 100, 530), 62, ("#3A3944", 255), ("#FFCC40", 255), 3); cv.icon("bubble", (px + 76, 494), 48, "#FFCC40"); small(cv, px + 100, 606, "Talk", C["paper"], 18, 700, "ma")
    small(cv, px + 190, 480, "Setting: 'Big interact button' (off by default).", C["paper"], 14, 600); small(cv, px + 190, 502, "Bottom right, 124 px round, 168 px in", "#A39C90", 13, 500); small(cv, px + 190, 520, "from the edges (safe area added).", "#A39C90", 13, 500)
    small(cv, px + 190, 548, "Shows the same verb + icon as the pill;", "#A39C90", 13, 500); small(cv, px + 190, 566, "the world pill stays as a tell.", "#A39C90", 13, 500)
    ys = 650
    for t in ("Far tell: diamond stays 22 px.", "Hold actions: press and hold the pill, ring fills.", "Only the focused pill takes taps; others ignore them.", "Reduced motion: no pulse, no rise, fades only.", "Pill is clamped 24 px inside the safe area.", "If occluded for 0.4 s, fade to 40 % (raycast)."):
        small(cv, px + 24, ys, "•  " + t, "#C9C3B8", 14, 500); ys += 28
    cv.save(f"{OUT}/mockups/03_prompt_anatomy_1920x1080.png")
def strip(label, build, dive=False):
    s = Canvas(880, 84, "#000000"); bd = Image.open(STREET).convert("RGB").resize((1920, 1080), Image.LANCZOS).crop((0, 0, 880, 84)); s.im = bd.resize((880 * S, 84 * S), Image.LANCZOS).convert("RGBA")
    if dive: s.im = Image.open(f"{BD}/lw_ui_dive_arch_approach.png").convert("RGB").resize((1920, 1080)).crop((0, 0, 880, 84)).resize((880 * S, 84 * S), Image.LANCZOS).convert("RGBA")
    hud_scrim(s, 700, 100, "#06161A" if dive else "#0A0908"); build(s); return s
def m05():
    cv = Canvas(1920, 1080, C["night"]); head(cv, "The one-line HUD", "Top-left, one line, no band by default. Fredoka 30 for the day, Inter 28 for values. A soft scrim keeps it readable on bright streets.")
    sec(cv, 64, 140, "States", 880)
    def b_rest(s): hud_line(s, 28, 18, 2, "9:10 AM", "$20", opacity=0.72)
    def b_money(s):
        x = hud_line(s, 28, 18, 2, "9:12 AM", "$16"); cv_ = s; cv_.rect((x + 14, 16, x + 84, 60), 12, ("#2B2A33", 230), (C["gold"], 160), 2); cv_.text((x + 49, 38), "−$4", F("inter", 26, 700), C["paper"], "mm")
        cv_.line((x - 68, 58), (x - 6, 58), C["gold"], 3)
    def b_e40(s): hud_line(s, 28, 18, 2, "3:20 PM", "$16", energy=35, opacity=0.9)
    def b_e20(s):
        x = hud_line(s, 28, 18, 2, "5:05 PM", "$16", energy=15); s.circle((x - 126, 38), 17, None, (C["amber"], 120), 2); s.circle((x - 126, 38), 24, None, (C["amber"], 60), 2)
    def b_credit(s):
        x = hud_line(s, 28, 18, 2, "11:05 AM", "$16"); s.rect((x + 14, 16, x + 178, 60), 22, (C["gold"], 255)); s.text((x + 96, 38), "+1 credit", F("inter", 25, 700), C["ink"], "mm")
    def b_bus(s): hud_line(s, 28, 18, 2, "10:40 PM", "$16", extra=[("Last bus 11:45", C["amber"])], opacity=0.95)
    def b_dive(s):
        fd = F("fredoka", 30, 600); fv = F("inter", 28, 600); sh = (0, 2, 5, ("#000000", 190)); s.text((28, 18), "Lampwell Threshold", fd, C["electrum"], "la", shadow=sh)
        x = 28 + s.tw("Lampwell Threshold", fd) + 28
        for i in range(3): cx, cy = x + 14 + i * 34, 38; s.poly([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], C["electrum"])
        s.text((x + 3 * 34 + 22, 18), "1:42", F("plex_mono", 30), C["paper"], "la", shadow=sh)
    items = [("Resting: 72 % opacity", b_rest, 0), ("Value just changed: 100 % for 4 s, bump + gold tick, delta chip", b_money, 0), ("Energy under 40: amber dot + label (hidden above)", b_e40, 0),
             ("Energy under 20: amber label breathes (2 s); the rig says no", b_e20, 0), ("Credits: chip for 6 s after a class pass, then gone", b_credit, 0), ("After 10:30 PM: last bus appended in window-glow amber", b_bus, 0), ("In the Dive: floor, hearts (electrum), timer. No coral.", b_dive, 1)]
    y = 182
    for lab, fn, dv in items:
        st = strip(lab, fn, bool(dv)); cv.paste(st.im, (64, y), (880, 84)); small(cv, 64, y + 88, lab, C["paper"], 14, 600); y += 118
    # right: safe areas
    X = 1010; sec(cv, X, 140, "Safe areas (1920x1080 reference)", 846)
    fx, fy, fw, fh = X + 10, 186, 640, 360
    cv.rect((fx, fy, fx + fw, fy + fh), 6, ("#2B2A33", 255), (C["paper"], 150), 2)
    k = fw / 1920
    cv.rect((fx + 64 * k, fy + 40 * k, fx + fw - 64 * k, fy + fh - 40 * k), 2, None, (C["gold"], 230), 2); cv.rect((fx + 96 * k, fy + 54 * k, fx + fw - 96 * k, fy + fh - 54 * k), 2, None, ("#7FA8C9", 230), 2)
    z = lambda x0, y0, x1, y1, col, lab: (cv.rect((fx + x0 * k, fy + y0 * k, fx + x1 * k, fy + y1 * k), 4, (col, 70), (col, 200), 1), small(cv, fx + (x0 + x1) / 2 * k, fy + (y0 + y1) / 2 * k - 6, lab, C["paper"], 12, 600, "ma"))
    z(64, 40, 700, 100, C["gold"], "status line"); z(64, 104, 620, 140, C["copper"], "objective (6 s)"); z(1380, 40, 1856, 100, "#7FA8C9", "place sting (3 s)")
    z(480, 760, 1440, 810, C["paper"], "choice echo (2 s)"); z(380, 830, 1540, 900, C["steel"], "subtitles"); z(64, 990, 330, 1040, C["linen"], "controls tip")
    z(560, 200, 1360, 700, C["celadon"], "world prompts (clamped 24 px inside)")
    small(cv, fx + fw + 20, fy + 0, "gold: default safe margin 64 x 40 px", C["gold"], 14, 600); small(cv, fx + fw + 20, fy + 24, "(3.3 % / 3.7 %)", "#A39C90", 13, 500)
    small(cv, fx + fw + 20, fy + 62, "blue: 'TV safe' option 96 x 54 px", "#7FA8C9", 14, 600); small(cv, fx + fw + 20, fy + 86, "(5 %, for living-room sets)", "#A39C90", 13, 500)
    small(cv, fx + fw + 20, fy + 124, "Ultrawide: UI stays in the", C["paper"], 14, 600); small(cv, fx + fw + 20, fy + 146, "central 21:9; anchor to it,", "#A39C90", 13, 500); small(cv, fx + fw + 20, fy + 166, "not to the far screen edge.", "#A39C90", 13, 500)
    # phone landscape safe area
    pw, ph = 420, 189; px0, py0 = X + 10, 590
    cv.rect((px0, py0, px0 + pw, py0 + ph), 22, ("#2B2A33", 255), (C["paper"], 150), 2); cv.rect((px0 + 2, py0 + 80, px0 + 13, py0 + 110), 5, ("#0A0908", 255))
    kk = pw / 2400; cv.rect((px0 + 120 * kk, py0 + 24 * kk, px0 + pw - 100 * kk, py0 + ph - 34 * kk), 4, None, (C["gold"], 230), 2)
    cv.text((px0 + 150 * kk, py0 + 34 * kk), "Day 2 · 9:10 AM · $20", F("inter", 12, 600), C["paper"], "la")
    small(cv, px0 + pw + 20, py0 - 2, "Phone (20:9 landscape)", C["paper"], 14, 700); small(cv, px0 + pw + 20, py0 + 22, "Left/right inset = DisplayServer.get_display_safe_area()", "#A39C90", 13, 500)
    small(cv, px0 + pw + 20, py0 + 42, "+ 24 px. Bottom keeps 34 px for the gesture bar.", "#A39C90", 13, 500); small(cv, px0 + pw + 20, py0 + 62, "Status line scales to 26 px (Fredoka 28).", "#A39C90", 13, 500)
    sec(cv, X, 810, "Hides or dims", 846)
    for j, t in enumerate(("Fade to 0 (0.25 s): cutscene beats, photo mode, inspect view, gesture wheel, choice menu, day summary, any full-screen menu.", "Dim to 40 % while someone is talking (subtitle band owns the screen).",
                            "Never shown on the loading card or in the Controls screen.", "Dive replaces the line with the Dive line (floor, hearts, timer).", "No meter, no morality words. Energy shows only under 40 or when a Dive is offered.")):
        small(cv, X + 4, 856 + j * 30, "•  " + t, "#C9C3B8", 14, 500)
    cv.save(f"{OUT}/mockups/05_hud_states_and_safe_areas_1920x1080.png")
if __name__ == "__main__": m03(); m05()
