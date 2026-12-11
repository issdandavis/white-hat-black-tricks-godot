"""01 prompts in town, 02 prompts in the Dive (Forward+ render), 04 HUD in scene."""
from ui_parts import *
BD = "/workspace/college-hacker-game/art-work/src/ui/controls/backdrops"
TOWN = "/workspace/college-hacker-game/screenshots-art/05_after_cast_scale_lineup.png"
STREET = "/workspace/college-hacker-game/screenshots-art/09_after_golden_hour_front_st.png"
def m01():
    cv = Canvas(1920, 1080); cv.backdrop(TOWN); vignette(cv); hud_scrim(cv)
    hud_line(cv, SAFE_X, SAFE_Y, 2, "9:10 AM", "$20", opacity=0.82)
    prompt(cv, 756, 408, "talk", "Talk", glyph="kbd_e", state="far")
    prompt(cv, 1160, 408, "talk", "Talk", glyph="kbd_e", state="far")
    prompt(cv, 958, 430, "talk", "Talk", "Dot*", state="focused")
    prompt(cv, 870, 650, "door", "Go in", glyph="kbd_e", state="near")
    tip_controls(cv, SAFE_X, 1080 - SAFE_Y - 48)
    cv.save(f"{OUT}/mockups/01_prompts_in_town_1920x1080.png")
def m02():
    cv = Canvas(1920, 1080); cv.backdrop(f"{BD}/lw_ui_dive_arch_approach.png"); vignette(cv); hud_scrim(cv, 900, 190, "#06161A")
    # Dive HUD variant: floor name + 3 hearts + timer, same type scale
    fd = F("fredoka", 30, 600); fv = F("inter", 28, 600); sh = (0, 2, 5, ("#000000", 190))
    cv.text((SAFE_X, SAFE_Y), "Lampwell Threshold", fd, C["electrum"], "la", shadow=sh)
    x = SAFE_X + cv.tw("Lampwell Threshold", fd) + 28
    for i in range(3):
        cx, cy = x + 14 + i * 34, SAFE_Y + 20
        cv.poly([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], C["electrum"] if i < 3 else "#3A3944"); cv.poly([(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], C["dive_plate"]) if False else None
    cv.text((x + 3 * 34 + 22, SAFE_Y), "1:42", F("plex_mono", 30), C["paper"], "la", shadow=sh)
    prompt(cv, 1003, 540, "dive", "Log out", "Costs 45 min and 30 energy", state="focused")
    prompt(cv, 360, 640, "use", "Use", glyph="kbd_e", state="near")
    tip_controls(cv, SAFE_X, 1080 - SAFE_Y - 48, "kbd_f1", "Controls")
    cv.save(f"{OUT}/mockups/02_prompts_in_the_dive_1920x1080.png")
def m04():
    cv = Canvas(1920, 1080); cv.backdrop(STREET, dim=0.0); vignette(cv); hud_scrim(cv, 900, 220)
    x = hud_line(cv, SAFE_X, SAFE_Y, 2, "5:48 PM", "$16", energy=None, opacity=1.0)
    # objective line (second quiet line, appears for ~6 s on change)
    cv.icon("diamond", (SAFE_X, SAFE_Y + 52), 22, C["gold"]); cv.text((SAFE_X + 32, SAFE_Y + 63), "Head to the Dive Lab by 6:30", F("inter", 24, 500), C["paper"], "lm", shadow=(0, 2, 5, ("#000000", 190)))
    # choice echo (2 s fade line) above the subtitle band
    choice_echo(cv, 960, 800, "Mara noticed you waited.")
    subtitle(cv, 960, 880, "Mara", "Last bus is at a quarter to midnight. Don't be a hero.")
    tip_controls(cv, SAFE_X, 1080 - SAFE_Y - 48)
    cv.save(f"{OUT}/mockups/04_hud_in_scene_1920x1080.png")
if __name__ == "__main__": m01(); m02(); m04()
