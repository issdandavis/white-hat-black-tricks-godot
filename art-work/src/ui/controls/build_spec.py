"""Writes glyph_map.json, ui_tokens.json and UI_CONTROLS_SPEC.md (the mapping table is generated from one list so JSON and MD agree)."""
import json, os
from tokens import OUT, C, PROMPT_TYPES, dump
# action, label, kbd[], xbox, ps, touch, status, note
R = [
 ("move_forward","Move forward",["kbd_w"],"pad_ls_move","pad_ls_move","touch_stick","existing","Pad: left stick up. The four move actions are drawn as one W A S D group; the pad glyph is the stick."),
 ("move_back","Move back",["kbd_s"],"pad_ls_move","pad_ls_move","touch_stick","existing",""),
 ("move_left","Move left",["kbd_a"],"pad_ls_move","pad_ls_move","touch_stick","existing",""),
 ("move_right","Move right",["kbd_d"],"pad_ls_move","pad_ls_move","touch_stick","existing",""),
 ("cam_up","Look up",["kbd_up"],"pad_rs_look","pad_rs_look","touch_drag","existing","Mouse motion has no InputMap event (read in _unhandled_input). Show mouse_move as a second glyph on the keyboard tab."),
 ("cam_down","Look down",["kbd_down"],"pad_rs_look","pad_rs_look","touch_drag","existing",""),
 ("cam_left","Look left",["kbd_left"],"pad_rs_look","pad_rs_look","touch_drag","existing",""),
 ("cam_right","Look right",["kbd_right"],"pad_rs_look","pad_rs_look","touch_drag","existing",""),
 ("run","Run (hold)",["kbd_shift"],"xbox_rb","ps_r1","touch_stick_sprint","existing","Touch: push the stick past its outer ring. Jog speed."),
 ("sprint","Sprint (double-tap run)",["badge_double","kbd_shift"],"xbox_rb","ps_r1","touch_stick_sprint","existing (behaviour)","Not a separate action: player.gd treats tap-then-hold Run within 0.32 s as sprint (5.2 m/s). Glyph = badge_double + the run glyph. Touch: past the ring and hold 0.6 s (proposal)."),
 ("jump","Jump · climb",["kbd_space"],"xbox_a","ps_cross","touch_swipe_up","existing","Touch has no jump button; swipe up on the right half. A Setting adds a docked Jump button for people who prefer one."),
 ("interact","Talk · use · pick up · sit · door · Dive",["kbd_e"],"xbox_x","ps_square","touch_tap","existing","The prompt shows this glyph. Touch: tap the pill itself. Also LMB opens the gesture wheel entries."),
 ("punch","Punch",["kbd_f","mouse_left"],"xbox_y","ps_triangle","","existing","Touch has no Punch binding (gap). Mouse left punches only when the mouse is captured."),
 ("board","Board on / off",["kbd_q"],"xbox_b","ps_circle","touch_tap","existing","Touch: the Board button (tap)."),
 ("drop_board","Put the board down",["kbd_g"],"pad_dpad_left","pad_dpad_left","touch_hold","existing","Touch: press and hold the Board button."),
 ("manual","Manual",["kbd_ctrl"],"pad_ls_click","pad_ls_click","","existing","Touch has none yet (gap)."),
 ("low_cam","Low street cam",["kbd_c"],"pad_rs_click","pad_rs_click","touch_swipe_down","existing","Touch: swipe down on the right half toggles it."),
 ("route_view","HarborNet route view",["kbd_v"],"pad_dpad_up","pad_dpad_up","touch_hold","existing","Touch: press and hold the Map button."),
 ("map","Town map",["kbd_m"],"pad_dpad_down","pad_dpad_down","touch_tap","existing","Touch: the Map button (tap)."),
 ("gestures","Gestures",["kbd_r"],"pad_dpad_right","pad_dpad_right","touch_tap","proposed (pad, touch)","In the slice R is hardcoded in gesture_wheel.gd, not an InputMap action. Needs a 'gestures' action to be rebindable. Touch: the Gesture button."),
 ("planner","Day planner",["kbd_j"],"","","","existing (day_one.gd)","Registered in code by day_one.gd, so it is a real InputMap action once Day One loads. No pad or touch route. Suggest a pause-menu entry."),
 ("marker","Soft marker",["kbd_b"],"","","","existing (day_one.gd)","Registered by day_one.gd. No pad or touch route (gap)."),
 ("photo","Photo mode",["kbd_p"],"","","","hardcoded key","photo_mode.gd reads P (and its own inner keys) directly. Suggest a pause-menu entry for pad and touch."),
 ("help","Pause · controls",["kbd_f1","kbd_esc"],"xbox_menu","ps_options","","existing","Touch: the pause button, top right. Esc is also the reserved 'free the mouse' key."),
 ("save","Quick save",["kbd_f5"],"xbox_view","ps_create","","existing","Touch: in the pause menu."),
 ("load","Quick load",["kbd_f9"],"","","","existing","No pad binding. Pause menu."),
 ("skip_hour","Skip an hour (dev)",["kbd_t"],"xbox_lb","ps_l1","","dev-hidden","Never shown in the Controls screen. Do not draw its glyph in player-facing UI."),
 ("slower","Slower time (dev)",["kbd_bracketleft"],"","","","dev-hidden",""),
 ("faster","Faster time (dev)",["kbd_bracketright"],"","","","dev-hidden",""),
 ("new_game","New game (dev)",["kbd_f8"],"","","","dev-hidden",""),
 ("quality","Quality (dev)",["kbd_f2"],"","","","dev-hidden",""),
 ("dive_attack","Dive: attack (heavy: with Shift)",["kbd_f","mouse_left"],"xbox_y","ps_triangle","touch_tap","hardcoded key; pad proposed","dive_melee.gd reads F and LMB directly; Shift = heavy. Pad and touch are proposals so the sword floors are playable off-keyboard."),
 ("dive_parry","Dive: parry",["kbd_c","mouse_right"],"xbox_lb","ps_l1","touch_hold","hardcoded key; pad proposed","C conflicts with Low street cam on the keyboard (different context: Dive vs town). Proposed pad LB, which means skip_hour must stay dev-only."),
 ("dive_dodge","Dive: dodge",["kbd_space"],"xbox_a","ps_cross","touch_swipe_up","hardcoded key; pad proposed","Same key as Jump on purpose."),
 ("dive_rise","Dive: rise",["kbd_r"],"pad_dpad_right","pad_dpad_right","","hardcoded key; pad proposed","R doubles as Gestures in town."),
 ("choice_pick","Choose an answer",["kbd_1"],"xbox_a","ps_cross","touch_tap","hardcoded key","Keys 1 to 7 pick directly. Not rebindable. Pad: stick or D-pad to move, the Talk button to confirm."),
]
gm = {r[0]: dict(label=r[1], keyboard=r[2], xbox=r[3], playstation=r[4], touch=r[5], status=r[6]) for r in R}
json.dump(gm, open(f"{OUT}/glyph_map.json", "w"), indent=1); dump()
def g(n): return f"`{n}`" if n else "—"
rows = "\n".join(f"| `{r[0]}` | {r[1]} | {' '.join(g(k) for k in r[2]) or '—'} | {g(r[3])} | {g(r[4])} | {g(r[5])} | {r[6]} | {r[7]} |" for r in R)
col = "\n".join(f"| {k} | `{v}` |" for k, v in C.items())
pt = "\n".join(f"| {k} | {v['verb']} | `{v['icon']}` | `{v['accent']}` | `{v['plate']}` |" for k, v in PROMPT_TYPES.items())
spec = open("spec_template.md").read().replace("{{MAP_TABLE}}", rows).replace("{{COLORS}}", col).replace("{{PROMPT_TYPES}}", pt)
open(f"{OUT}/UI_CONTROLS_SPEC.md", "w").write(spec); print("spec", len(spec), "rows", len(R))
