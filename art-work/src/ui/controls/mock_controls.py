"""06 keyboard & mouse tab, 07 gamepad tab, 08 touch tab, 09 rebinding flow. 1920x1080."""
import math
from ui_parts import *
from mock_world import STREET, BD
PX0, PY0, PX1, PY1 = 96, 56, 1824, 1024
PADCHIPS = ("xbox_lb", "xbox_rb")
def chrome(tab, hints, title="Controls", extra=None):
    cv = Canvas(1920, 1080, C["night"]); cv.backdrop(STREET, dim=0.80, blur=14)
    cv.rect((PX0, PY0, PX1, PY1), 28, (C["plate"], 246), (C["paper"], 40), 2, shadow=(0, 14, 30, ("#000000", 150)))
    cv.text((144, 82), title, F("plex_serif", 58), C["paper"], "la")
    cv.text((144 + cv.tw(title, F("plex_serif", 58)) + 24, 108), "Pause  ›  Settings", F("inter", 20, 500), C["mute_dk"], "la")
    tabs = [("keyboard", "Keyboard & Mouse"), ("gamepad", "Gamepad"), ("phone", "Touch")]
    x = 144 + (66 if tab != "phone" else 0)
    kg = {"keyboard": ("kbd_q", "kbd_e"), "gamepad": PADCHIPS, "phone": ("kbd_q", "kbd_e")}[tab if tab != "phone" else "keyboard"]
    chips = tab != "phone"
    if chips: cv.glyph(kg[0], (144, 172), 44)
    for k, lab in tabs:
        f = F("fredoka", 26, 600); w = cv.tw(lab, f) + 92; sel = k == tab
        cv.rect((x, 172, x + w, 220), 24, (C["gold"], 255) if sel else (C["plate_hi"], 255), None if sel else (C["paper"], 40), 2)
        cv.icon(k, (x + 18, 182), 28, C["ink"] if sel else C["paper"]); cv.text((x + 56, 196), lab, f, C["ink"] if sel else C["paper"], "lm"); x += w + 14
    if chips: cv.glyph(kg[1], (x + 2, 172), 44)
    footer(cv, hints); return cv
def footer(cv, hints):
    cv.line((144, 952), (1776, 952), (C["paper"], 38), 1); x = 144
    for g, lab in hints:
        gw = sum(cv.gw(n, 36) + 4 for n in g) if isinstance(g, list) else cv.gw(g, 36)
        xx = x
        for n in (g if isinstance(g, list) else [g]): xx += cv.glyph(n, (xx, 966), 36) + 4
        cv.text((xx + 6, 984), lab, F("inter", 20, 600), C["paper"], "lm"); x = xx + 6 + cv.tw(lab, F("inter", 20, 600)) + 34
def slot(cv, x, y, w, glyphs, selected=False, listening=False, h=46, dim=False):
    cv.rect((x, y, x + w, y + h), 12, (C["plate_hi"], 255) if not dim else ("#33323C", 255), (C["gold"], 255) if selected else (C["paper"], 36), 3 if selected else 2)
    if not glyphs: cv.text((x + w / 2, y + h / 2), "—", F("inter", 22, 500), C["mute_dk"], "mm"); return
    gh = 34; tot = sum(cv.gw(g, gh) for g in glyphs) + 5 * (len(glyphs) - 1); gx = x + (w - tot) / 2
    for g in glyphs: gx += cv.glyph(g, (gx, y + (h - gh) / 2 - 1), gh) + 5
def group(cv, x, y, w, label):
    cv.text((x, y), label.upper(), F("inter", 15, 700), C["gold"], "la", tracking=2); cv.line((x, y + 26), (x + w, y + 26), (C["paper"], 36), 1); return y + 36
def row(cv, x, y, w, label, s1, s2, sel=False, rh=46, hint=None):
    if sel: cv.rect((x - 8, y - 3, x + w + 8, y + rh + 3), 14, ("#3A3944", 255))
    cv.text((x + 6, y + rh / 2), label, F("inter", 24, 600 if sel else 500), C["paper"] if sel else "#DDD7CB", "lm")
    if hint: cv.text((x + 6 + cv.tw(label, F("inter", 24, 600)) + 12, y + rh / 2 + 1), hint, F("inter", 15, 500), C["mute_dk"], "lm")
    slot(cv, x + w - 160, y, 160, s2, False, dim=True); slot(cv, x + w - 160 - 8 - 196, y, 196, s1, sel)
    return y + rh + 4
def toggle(cv, x, y, on, label, w=None):
    cv.rect((x, y, x + 52, y + 28), 14, (C["gold"], 255) if on else ("#4A4752", 255)); cv.circle((x + (38 if on else 14), y + 14), 10, "#F4EFE6")
    cv.text((x + 64, y + 14), label, F("inter", 19, 500), C["paper"], "lm"); return x + 64 + cv.tw(label, F("inter", 19, 500)) + 34
def slider(cv, x, y, w, v, label, val):
    cv.text((x, y), label, F("inter", 19, 500), C["paper"], "lm"); bx = x + 190
    cv.rect((bx, y - 4, bx + w, y + 4), 4, "#4A4752"); cv.rect((bx, y - 4, bx + w * v, y + 4), 4, C["gold"]); cv.circle((bx + w * v, y), 11, "#F4EFE6", C["ink"], 2)
    cv.text((bx + w + 16, y), val, F("inter", 18, 600), C["mute_dk"], "lm")
def m06():
    cv = chrome("keyboard", [("kbd_enter", "Rebind"), ("kbd_backspace", "Clear"), ("kbd_r", "Reset row"), (["kbd_q", "kbd_e"], "Tabs"), ("kbd_esc", "Back")])
    L, R = 144, 984; W = 780
    y = group(cv, L, 252, W, "Move")
    y = row(cv, L, y, W, "Move", ["kbd_w", "kbd_a", "kbd_s", "kbd_d"], [])
    y = row(cv, L, y, W, "Run", ["kbd_shift"], [], hint="hold")
    y = row(cv, L, y, W, "Sprint", ["badge_double", "kbd_shift"], [], hint="double-tap, hold")
    y = row(cv, L, y, W, "Jump · climb", ["kbd_space"], [])
    y = group(cv, L, y + 8, W, "Camera")
    y = row(cv, L, y, W, "Look", ["mouse_move"], ["kbd_up", "kbd_down", "kbd_left", "kbd_right"])
    y = row(cv, L, y, W, "Low street cam", ["kbd_c"], [])
    y = group(cv, L, y + 8, W, "Do")
    y = row(cv, L, y, W, "Talk · use · pick up · sit", ["kbd_e"], [], sel=True)
    y = row(cv, L, y, W, "Punch", ["kbd_f"], ["mouse_left"])
    y = row(cv, L, y, W, "Gestures", ["kbd_r"], [])
    y = group(cv, R, 252, W, "Board")
    y = row(cv, R, y, W, "Board on / off", ["kbd_q"], [])
    y = row(cv, R, y, W, "Put the board down", ["kbd_g"], [])
    y = row(cv, R, y, W, "Manual", ["kbd_ctrl"], [])
    y = group(cv, R, y + 8, W, "Town")
    y = row(cv, R, y, W, "Town map", ["kbd_m"], []); y = row(cv, R, y, W, "HarborNet route view", ["kbd_v"], [])
    y = row(cv, R, y, W, "Day planner", ["kbd_j"], []); y = row(cv, R, y, W, "Photo mode", ["kbd_p"], []); y = row(cv, R, y, W, "Soft marker", ["kbd_b"], [])
    y = group(cv, R, y + 8, W, "System")
    y = row(cv, R, y, W, "Pause · controls", ["kbd_f1"], ["kbd_esc"]); y = row(cv, R, y, W, "Quick save · load", ["kbd_f5"], ["kbd_f9"])
    yy = 896; xx = 144
    xx = toggle(cv, xx, yy, False, "Toggle run"); xx = toggle(cv, xx, yy, True, "Double-tap sprint"); xx = toggle(cv, xx, yy, False, "Invert look Y")
    slider(cv, xx + 10, yy + 14, 220, 0.45, "Mouse speed", "45")
    cv.text((1776, yy + 14), "Reset all (hold R)", F("inter", 18, 600), C["mute_dk"], "rm")
    cv.save(f"{OUT}/mockups/06_controls_keyboard_1920x1080.png")
def card(cv, x, y, w, title, rows, style="xbox"):
    h = 44 + len(rows) * 46 + 10
    cv.rect((x, y, x + w, y + h), 18, (C["plate_hi"], 255), (C["paper"], 36), 2); cv.text((x + 20, y + 14), title.upper(), F("inter", 14, 700), C["gold"], "la", tracking=2)
    yy = y + 44
    for g, lab, sel in rows:
        if sel: cv.rect((x + 8, yy - 3, x + w - 8, yy + 43), 12, ("#4A4752", 255), (C["gold"], 255), 2)
        gx = x + 20
        for n in (g if isinstance(g, list) else [g]): gx += cv.glyph(n, (gx, yy + 2), 38) + 4
        cv.text((x + 20 + 92, yy + 22), lab, F("inter", 21, 600 if sel else 500), C["paper"], "lm"); yy += 46
    return h
def m07(style="xbox"):
    X = {"a": "xbox_a", "b": "xbox_b", "x": "xbox_x", "y": "xbox_y", "lb": "xbox_lb", "rb": "xbox_rb", "lt": "xbox_lt", "rt": "xbox_rt", "menu": "xbox_menu", "view": "xbox_view"}
    P = {"a": "ps_cross", "b": "ps_circle", "x": "ps_square", "y": "ps_triangle", "lb": "ps_l1", "rb": "ps_r1", "lt": "ps_l2", "rt": "ps_r2", "menu": "ps_options", "view": "ps_create"}
    G = X if style == "xbox" else P
    global PADCHIPS; PADCHIPS = (G["lb"], G["rb"])
    cv = chrome("gamepad", [(G["a"], "Rebind"), (G["x"], "Clear"), (G["y"], "Reset"), ([G["lb"], G["rb"]], "Tabs"), (G["b"], "Back")])
    cards_y = 252
    hL = card(cv, 144, cards_y, 400, "Left stick and D-pad", [("pad_ls_move", "Move", False), ("pad_ls_click", "Manual", False), ("pad_dpad_up", "Route view", False), ("pad_dpad_left", "Put the board down", False), ("pad_dpad_down", "Town map", False), ("pad_dpad_right", "Gestures", False)])
    card(cv, 144, cards_y + hL + 18, 400, "Triggers and bumpers", [(G["lt"], "Unassigned", False), (G["lb"], "Unassigned", False)])
    hR = card(cv, 1376, cards_y, 400, "Face buttons and right stick", [(G["y"], "Punch", False), (G["x"], "Talk · use · pick up · sit", True), (G["b"], "Board on / off", False), (G["a"], "Jump · climb", False), ("pad_rs_look", "Look", False), ("pad_rs_click", "Low street cam", False)])
    card(cv, 1376, cards_y + hR + 18, 400, "Triggers and bumpers", [(G["rt"], "Unassigned", False), (G["rb"], "Run · hold (2x: sprint)", False)])
    # controller diagram (generic silhouette, ours)
    bx0, by0, bx1, by1 = 640, 380, 1280, 660; cx = 960
    cv.circle((706, 600), 120, (C["plate_hi"], 255), (C["paper"], 40), 2); cv.circle((1214, 600), 120, (C["plate_hi"], 255), (C["paper"], 40), 2)
    cv.rect((bx0, by0, bx1, by1), 130, (C["plate_hi"], 255), (C["paper"], 40), 2); cv.rect((bx0 + 14, by0 + 14, bx1 - 14, by1 - 14), 118, (C["plate_hi"], 255))
    cv.rect((702, 344, 842, 392), 22, ("#4A4752", 255), (C["paper"], 40), 2); cv.rect((1078, 344, 1218, 392), 22, ("#4A4752", 255), (C["paper"], 40), 2)
    cv.glyph(G["lb"], (722, 340), 48); cv.glyph(G["rb"], (1098, 340), 48); cv.glyph(G["lt"], (730, 270), 64); cv.glyph(G["rt"], (1110, 270), 64)
    cv.glyph("pad_ls_move", (740, 440), 92); cv.glyph("pad_dpad", (846, 548), 80); cv.glyph("pad_rs_look", (1010, 548), 92)
    cv.glyph(G["y"], (1160, 428), 56); cv.glyph(G["x"], (1104, 484), 56); cv.glyph(G["b"], (1216, 484), 56); cv.glyph(G["a"], (1160, 540), 56)
    cv.glyph(G["view"], (908, 468), 46); cv.glyph(G["menu"], (996, 468), 46)
    # selected (X / Square) highlight + leader line to its card row
    cv.circle((1132, 512), 38, None, (C["gold"], 255), 4); cv.line((1170, 512), (1376, 252 + 44 + 46 + 20), (C["gold"], 200), 2)
    cv.text((960, 700), "Select a button, press the new one", F("inter", 20, 600), C["paper"], "ma"); cv.text((960, 728), "Menu is reserved. Sticks can only be Move and Look.", F("inter", 16, 500), C["mute_dk"], "ma")
    # options strip
    yy = 896; cv.text((144, yy + 14), "Glyphs", F("inter", 19, 600), C["paper"], "lm"); sx = 222
    for lab in ("Auto", "Xbox-style", "PlayStation-style"):
        w = cv.tw(lab, F("inter", 18, 600)) + 30; sel = (lab == "Xbox-style" and style == "xbox") or (lab == "PlayStation-style" and style == "ps")
        cv.rect((sx, yy, sx + w, yy + 30), 15, (C["gold"], 255) if sel else (C["plate_hi"], 255)); cv.text((sx + w / 2, yy + 15), lab, F("inter", 18, 600), C["ink"] if sel else C["paper"], "mm"); sx += w + 8
    slider(cv, sx + 30, yy + 14, 160, 0.5, "Stick deadzone", "0.25"); xx = sx + 520
    xx = toggle(cv, xx, yy, False, "Invert look Y"); toggle(cv, xx, yy, True, "Vibration")
    cv.save(f"{OUT}/mockups/07_controls_gamepad_{'xbox' if style == 'xbox' else 'playstation'}style_1920x1080.png")
def m08():
    cv = chrome("phone", [("touch_tap", "Select"), ("touch_hold", "Drag buttons to move them"), ("touch_double_tap", "Reset layout (hold)")])
    px, py, pw, ph = 144, 262, 880, 396
    cv.rect((px - 10, py - 10, px + pw + 10, py + ph + 10), 34, ("#101010", 255), (C["paper"], 60), 3)
    bd = Image.open(f"{BD}/lw_ui_dive_court_wide.png").convert("RGB").resize((pw * S, ph * S), Image.LANCZOS)
    mask = Image.new("L", bd.size, 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, bd.width, bd.height), 26 * S, fill=255); l = Image.new("RGBA", cv.im.size, (0, 0, 0, 0)); tile = bd.convert("RGBA"); tile.putalpha(mask); cv.im.alpha_composite(tile, (px * S, py * S))
    cv.rect((px, py, px + pw, py + ph), 24, ("#0A0908", 120))
    cv.rect((px + 12, py + 40, px + pw * 0.45, py + ph - 24), 18, (C["linen"], 40), (C["linen"], 220), 2)
    cv.text((px + 26, py + ph - 56), "Floating stick: touch anywhere here", F("inter", 15, 600), C["paper"], "la"); cv.glyph("touch_stick", (px + pw * 0.2, py + ph * 0.42), 64)
    cv.rect((px + pw * 0.5, py + 40, px + pw - 12, py + ph - 24), 18, (C["sky"], 24), (C["sky"], 160), 2); cv.text((px + pw * 0.5 + 16, py + 54), "Drag = look · tap prompt = interact", F("inter", 15, 600), C["paper"], "la")
    cv.glyph("touch_swipe_up", (px + pw * 0.62, py + 120), 56); cv.text((px + pw * 0.62 + 64, py + 148), "Jump · up", F("inter", 15, 600), C["paper"], "lm"); cv.glyph("touch_swipe_down", (px + pw * 0.62, py + 190), 56); cv.text((px + pw * 0.62 + 64, py + 218), "Low street cam", F("inter", 15, 600), C["paper"], "lm")
    for i, ic in enumerate(("smile", "board", "map")):
        bx = px + pw - 78 - i * 76; by = py + ph - 78; cv.circle((bx + 30, by + 30), 31, ("#2B2A33", 230), (C["paper"], 160), 2); cv.icon(ic, (bx + 14, by + 14), 32, C["paper"])
    cv.circle((px + pw - 34, py + 34), 20, ("#2B2A33", 230), (C["paper"], 140), 2); cv.icon("pause", (px + pw - 46, py + 22), 24, C["paper"])
    cv.text((px + 26, py + 14), "Day 2 · 9:10 AM · $20", F("inter", 16, 600), C["paper"], "la")
    prompt(cv, px + pw * 0.43, py + ph * 0.62, "use", "Use", None, state="focused", touch=True, gap=4)
    ly = py + ph + 36; items = [("touch_stick", "Move", "floating stick, left 45 % of the screen"), ("touch_stick_sprint", "Jog", "push past the outer ring"), ("touch_stick_sprint", "Sprint", "past the ring and hold 0.6 s"),
                                ("touch_swipe_up", "Jump · climb", "swipe up on the right half"), ("touch_drag", "Look", "drag on the right half"), ("touch_tap", "Interact", "tap the glowing prompt"), ("touch_double_tap", "Quick 180", "double-tap the stick backwards")]
    for i, (g, a, b) in enumerate(items):
        xx = 144 + (i % 2) * 450; yy = ly + (i // 2) * 52 if i < 6 else ly + 3 * 52
        if i == 6: xx = 144
        cv.glyph(g, (xx, yy), 44); cv.text((xx + 56, yy + 12), a, F("inter", 19, 700), C["paper"], "lm"); cv.text((xx + 56, yy + 33), b, F("inter", 15, 500), C["mute_dk"], "lm")
    ox = 1090; cv.rect((ox, 252, 1776, 900), 20, (C["plate_hi"], 255), (C["paper"], 36), 2); cv.text((ox + 24, 272), "TOUCH OPTIONS", F("inter", 14, 700), C["gold"], "la", tracking=2)
    slider(cv, ox + 24, 336, 240, 0.5, "Stick size", "Medium"); slider(cv, ox + 24, 392, 240, 0.65, "Button size", "Large"); slider(cv, ox + 24, 448, 240, 0.6, "Control opacity", "60 %"); slider(cv, ox + 24, 504, 240, 0.5, "Look speed", "50")
    toggle(cv, ox + 24, 556, False, "Left-handed layout"); toggle(cv, ox + 24, 604, True, "Haptics"); toggle(cv, ox + 24, 652, False, "Big interact button (docked)"); toggle(cv, ox + 24, 700, True, "Show the stick ring")
    cv.text((ox + 24, 760), "Camera auto-recenter is always on (comfort).", F("inter", 16, 500), C["mute_dk"], "lm"); cv.text((ox + 24, 786), "Buttons can be dragged in Edit layout. Touch has no key rebinding.", F("inter", 16, 500), C["mute_dk"], "lm")
    cv.rect((ox + 24, 826, ox + 24 + 200, 872), 23, (C["gold"], 255)); cv.text((ox + 124, 849), "Edit layout", F("fredoka", 22, 600), C["ink"], "mm")
    cv.save(f"{OUT}/mockups/08_controls_touch_1920x1080.png")
def m09():
    cv = chrome("keyboard", [("kbd_enter", "Rebind"), ("kbd_esc", "Cancel"), ("kbd_backspace", "Clear")], title="Rebinding")
    cv.rect((120, 236, 1800, 940), 0, ("#2B2A33", 0))
    cols = [(144, "1  Choose"), (712, "2  Listen"), (1280, "3  Resolve")]; W = 496
    for x, t in cols:
        cv.text((x, 244), t.upper(), F("inter", 15, 700), C["gold"], "la", tracking=2); cv.rect((x, 276, x + W, 786), 18, ("#23222A", 255), (C["paper"], 36), 2)
    # 1 choose
    x = 144; yy = 296; cv.text((x + 18, yy), "DO", F("inter", 13, 700), C["gold"], "la", tracking=2); yy += 24
    for lab, g, sel in (("Talk · use · pick up · sit", ["kbd_e"], True), ("Punch", ["kbd_f"], False), ("Gestures", ["kbd_r"], False)):
        if sel: cv.rect((x + 10, yy - 4, x + W - 10, yy + 52), 14, ("#3A3944", 255))
        cv.text((x + 24, yy + 24), lab, F("inter", 21, 600 if sel else 500), C["paper"], "lm"); slot(cv, x + W - 24 - 120, yy + 2, 120, g, sel); yy += 62
    cv.text((x + 24, 540), "Pick a row, then press Enter or click the slot.", F("inter", 18, 500), C["paper"], "la"); cv.text((x + 24, 570), "Each action has two slots. The second is optional.", F("inter", 16, 500), C["mute_dk"], "la")
    cv.glyph("kbd_enter", (x + 24, 640), 44); cv.text((x + 24 + cv.gw("kbd_enter", 44) + 14, 662), "Rebind", F("inter", 20, 600), C["paper"], "lm"); cv.glyph("kbd_r", (x + 24, 704), 44); cv.text((x + 24 + 58, 726), "Reset this row", F("inter", 20, 600), C["paper"], "lm")
    # 2 listen
    x = 712; cv.rect((x + 40, 330, x + W - 40, 740), 20, ("#2B2A33", 255), (C["gold"], 255), 3)
    cv.text((x + W / 2, 372), "Press a key or mouse button for", F("inter", 19, 500), C["mute_dk"], "ma"); cv.text((x + W / 2, 404), "Talk · use · pick up · sit", F("fredoka", 30, 600), C["paper"], "ma")
    cv.rect((x + W / 2 - 110, 478, x + W / 2 + 110, 570), 20, ("#3A3944", 255), (C["gold"], 255), 4); cv.text((x + W / 2, 524), "…", F("inter", 50, 700), C["gold"], "mm")
    cv.arc((x + W / 2 - 104, 628), 13, -90, 200, (C["gold"], 255), 4); cv.text((x + W / 2 - 80, 628), "Cancels itself in 5 s", F("inter", 17, 500), C["mute_dk"], "lm")
    gx = x + 80
    for g, l in (("kbd_esc", "Cancel"), ("kbd_backspace", "Clear")): gx += cv.glyph(g, (gx, 660), 38) + 8; cv.text((gx, 679), l, F("inter", 18, 600), C["paper"], "lm"); gx += cv.tw(l, F("inter", 18, 600)) + 28
    # 3 resolve
    x = 1280; cv.rect((x + 28, 310, x + W - 28, 750), 20, ("#2B2A33", 255), (C["paper"], 60), 2)
    cv.glyph("kbd_f", (x + 52, 336), 52); cv.text((x + 120, 362), "F is already Punch.", F("fredoka", 28, 600), C["paper"], "lm")
    cv.text((x + 52, 416), "Swapping gives Talk · use the F key and puts", F("inter", 17, 500), C["mute_dk"], "la"); cv.text((x + 52, 440), "Punch on E, so nothing is left unbound.", F("inter", 17, 500), C["mute_dk"], "la")
    for i, (lab, main) in enumerate((("Swap", True), ("Replace", False), ("Cancel", False))):
        by = 486 + i * 64; cv.rect((x + 52, by, x + W - 52, by + 50), 25, (C["gold"], 255) if main else (C["plate_hi"], 255), None if main else (C["paper"], 50), 2)
        cv.text((x + W / 2, by + 25), lab, F("fredoka", 24, 600), C["ink"] if main else C["paper"], "mm")
    cv.text((x + 52, 696), "Replace clears Punch. Nothing is ever stolen silently.", F("inter", 15, 500), C["mute_dk"], "la")
    # after-state strip
    cv.text((144, 810), "AFTER SWAP", F("inter", 14, 700), C["gold"], "la", tracking=2)
    xx = 144
    for lab, g in (("Talk · use · pick up · sit", "kbd_f"), ("Punch", "kbd_e")):
        cv.text((xx, 856), lab, F("inter", 21, 600), C["paper"], "lm"); w = cv.tw(lab, F("inter", 21, 600)); slot(cv, xx + w + 16, 833, 96, [g], False, h=46); xx += w + 16 + 96 + 80
    [cv.text((1000, 830 + i * 28), t, F("inter", 17, 500), C["mute_dk"], "la") for i, t in enumerate(("Esc and the Menu button are reserved.", "Keys 1 to 7 in choice menus are not rebindable.", "Saved per device type in user://controls.cfg."))]
    cv.save(f"{OUT}/mockups/09_rebind_flow_1920x1080.png")
if __name__ == "__main__": m06(); m07("xbox"); m07("ps"); m08(); m09()
