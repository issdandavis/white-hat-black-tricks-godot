"""Glyph sheets (2 pages, 1920x1080): gamepad + mouse + touch, keyboard. Uses the 2x PNGs."""
import json
from ui_kit import *
idx = json.load(open(f"{OUT}/glyphs/glyph_index.json"))
def title(cv, t, sub):
    cv.text((64, 40), t, F("plex_serif", 46), C["paper"]); cv.text((64, 100), sub, F("inter", 20, 500), C["mute_dk"])
def section(cv, x, y, label, w):
    cv.text((x, y), label.upper(), F("inter", 17, 600), C["gold"], tracking=2); cv.line((x, y + 30), (x + w, y + 30), (C["paper"], 40), 1)
def place(cv, names, x, y, w, h=56, gap=22, lab=True):
    cx, cy = x, y
    for n in names:
        gw = cv.gw(n, h)
        if cx + max(gw, 70) > x + w: cx = x; cy += h + (34 if lab else 18)
        cv.glyph(n, (cx, cy), h)
        if lab: cv.text((cx + gw / 2, cy + h + 4), n.split("_", 1)[1], F("inter", 12, 500), C["mute_dk"], anchor="ma")
        cx += max(gw, 56) + gap
    return cy + h + (40 if lab else 20)
def page1():
    cv = Canvas(1920, 1080, C["night"]); title(cv, "Control glyphs 1/2: gamepad, mouse, touch", "Original set drawn by Graphy 2. Face buttons sit on a paper disc with a coloured ring; Xbox-style uses letters, PlayStation-style uses shapes. 64 px grid; PNG @1x/@2x, SVG.")
    sx = 64; y = 150
    section(cv, sx, y, "Xbox-style layout (JOY_BUTTON_A is the bottom face button)", 880)
    y = place(cv, ["xbox_a", "xbox_b", "xbox_x", "xbox_y"], sx, y + 46, 880) ; y = place(cv, ["xbox_lb", "xbox_rb", "xbox_lt", "xbox_rt", "xbox_menu", "xbox_view"], sx, y, 880)
    section(cv, sx, y + 6, "PlayStation-style layout", 880)
    y = place(cv, ["ps_cross", "ps_circle", "ps_square", "ps_triangle"], sx, y + 52, 880); y = place(cv, ["ps_l1", "ps_r1", "ps_l2", "ps_r2", "ps_options", "ps_create"], sx, y, 880)
    section(cv, sx, y + 6, "Shared pad glyphs (sticks, D-pad)", 880)
    y = place(cv, ["pad_ls", "pad_rs", "pad_ls_click", "pad_rs_click", "pad_ls_move", "pad_rs_look"], sx, y + 52, 880)
    y = place(cv, ["pad_dpad", "pad_dpad_up", "pad_dpad_down", "pad_dpad_left", "pad_dpad_right"], sx, y, 880)
    x2 = 1000
    section(cv, x2, 150, "Mouse", 856); y2 = place(cv, ["mouse_left", "mouse_right", "mouse_middle", "mouse_move"], x2, 196, 856)
    section(cv, x2, y2 + 6, "Touch (generic gesture shapes)", 856)
    y2 = place(cv, ["touch_tap", "touch_double_tap", "touch_hold", "touch_drag", "touch_stick", "touch_stick_sprint", "touch_swipe_up", "touch_swipe_down", "touch_swipe_left", "touch_swipe_right"], x2, y2 + 52, 856)
    section(cv, x2, y2 + 6, "Modifier badges and UI icons", 856); y2 += 52
    y2 = place(cv, ["badge_double", "badge_hold"], x2, y2, 856)
    ic = [n for n in idx if False]
    xx = x2
    for n in ["bubble", "cog", "grab", "chair", "door", "diamond", "lock", "keyboard", "gamepad", "phone", "reset", "swap", "board", "map", "pause", "check", "plus", "smile"]:
        cv.icon(n, (xx, y2), 40, C["paper"]); cv.text((xx + 20, y2 + 44), n, F("inter", 11, 500), C["mute_dk"], anchor="ma"); xx += 52
        if xx > x2 + 820: xx = x2; y2 += 70
    cv.save(f"{OUT}/glyph_sheet_1_gamepad_mouse_touch.png")
def page2():
    cv = Canvas(1920, 1080, C["night"]); title(cv, "Control glyphs 2/2: keyboard keycaps", "Paper keycap, ink outline, 3 px lip; 1u = 64 px. Label is Inter Bold converted to outlines. Pressed state = move the cap down 3 px (done in the Control, not in the art).")
    section(cv, 64, 150, "Letters and digits", 1792)
    y = place(cv, [f"kbd_{c}" for c in "qwertyuiop"], 64, 196, 1792, 56, 16, False); y = place(cv, [f"kbd_{c}" for c in "asdfghjkl"], 64 + 30, y - 18 + 4, 1700, 56, 16, False)
    y = place(cv, [f"kbd_{c}" for c in "zxcvbnm"], 64 + 60, y - 18 + 4, 1700, 56, 16, False)
    y = place(cv, [f"kbd_{c}" for c in "1234567890"], 64, y + 6, 1792, 56, 16, False)
    section(cv, 64, y + 14, "Function keys", 1792); y = place(cv, [f"kbd_f{i}" for i in range(1, 13)], 64, y + 60, 1792, 56, 16, False)
    section(cv, 64, y + 14, "Modifiers, navigation and punctuation", 1792)
    y = place(cv, ["kbd_shift", "kbd_ctrl", "kbd_alt", "kbd_tab", "kbd_enter", "kbd_esc", "kbd_backspace", "kbd_capslock", "kbd_delete", "kbd_space"], 64, y + 60, 1792, 56, 16, False)
    y = place(cv, ["kbd_up", "kbd_down", "kbd_left", "kbd_right", "kbd_bracketleft", "kbd_bracketright", "kbd_semicolon", "kbd_apostrophe", "kbd_comma", "kbd_period", "kbd_slash", "kbd_minus", "kbd_equal", "kbd_grave", "kbd_backslash", "kbd_blank"], 64, y, 1792, 56, 16, False)
    cv.save(f"{OUT}/glyph_sheet_2_keyboard.png")
if __name__ == "__main__": page1(); page2()
