# Touch controls (mobile / tablet): status

Ask: Issac via Peyton, Dec 10 ("Add mobile friendly controls and ill test it"). Owner: Gamer Grok.
Backup before editing: `../godot_slice.bak-2026-12-10-touch-controls.tgz`. Times are PT (box clock).

## What's in the game
`scripts/touch_controls.gd` (`TouchControls`, a CanvasLayer at layer 60) is created by `main.gd` right after the HUD.
Original vector UI only (StyleBoxFlat pills, draw_circle/arc buttons, the default font); no third-party assets.
It presses the SAME InputMap actions the keyboard and pad use (`Input.action_press(action, strength)` /
`action_release`), so Town, Dive, Parry Pulse and the bridge didn't need a touch branch.

| mode (`user://controls_settings.json` `touch_controls_mode`, also in the touch Menu) | behaviour |
|---|---|
| `auto` (default) | hidden and inert on desktop. Turns on when `DisplayServer.is_touchscreen_available()` is true, a real `InputEventScreenTouch` / `ScreenDrag` arrives, or the `-- --touch-ui` flag is given. Scripted runs (automation, agent bridge) only turn on with `--touch-ui` |
| `on` / `off` | forced. In `off` on a touch device a small **Touch** chip stays top-right to open the Menu again |

While touch is active: the mouse is never captured (`main.gd` and `dive.gd` skip `MOUSE_MODE_CAPTURED`, which breaks
mobile browsers), and mouse-button bindings (LMB `dive_attack`, RMB `dive_parry`) are lifted from the InputMap so the
OS touch->mouse emulation can't swing the sword when you drag the camera. They are put back when touch turns off.
Every held virtual action is released on touch-up, on a context change (Town/Dive/arcade/menu), on opening the Menu
and on focus loss. A quick tap stays pressed at least 0.06 s so polled `is_action_just_pressed` always sees it; the
overlay runs at `process_priority -100` so its releases land before the game polls (tap-light / hold-heavy timing).

| context | controls |
|---|---|
| all | top-right **Menu** (pauses: Resume, Touch controls Auto/On/Off, Town map, Help, Full screen on web, Graphics, Save, Load) |
| Town | left: floating analog **stick** (`move_*` with strength, 0.12 own deadzone rescaled past the InputMap's 0.25; full push = jog) + **Sprint** toggle beside it. Right side: **drag anywhere open = camera** (multi-touch by `event.index`; a drag that starts on a button never turns the camera). Right thumb: **Interact** (shows the prompt verb: Talk / Use / Sit / Open...), **Jump** (ollie), **Board**, **Punch**; top bar **Planner** (J) |
| Lampwell Dive | stick + Dive camera drag; **Attack** (tap = light, hold 0.40 s = heavy, gold charge ring), **Parry**, **Dodge**, **Rise** (Rise-Step), **Log Out** (hold 0.5 s, ring) |
| sim Dives (range etc.) | stick + look; **Fire** (punch), **Aim** (ADS), **Run**, **Log Out** |
| choice menus (dialogue) | stick + buttons hidden; the choice rows become 56 px tap targets (`choice_menu.gd`, tap = pick, 0.25 s open cool-down so one tap can't answer the next menu). Cutscene panels and their 2 choices already took taps (touch -> click) |
| Parry Pulse | big **PARRY** / **DODGE** (left margin), **ATTACK** (right, hold = heavy) beside the cabinet, **Exit** top-right; then **Back**. Cabinet prompt line + hint say "tap" instead of keys while touch is on |
| PC (CampusOS) | **Close PC** (the terminal is a normal GUI, taps work; the phone keyboard opens for its text box on web) |
| night card / inspect | **Wake up** / **Back** |
| intro movie | a tap skips it (`intro.gd`, ScreenTouch only, desktop unchanged) |

Small engine hooks: `player.gd` `touch_gait` ("" / "jog" / "sprint") + `touch_look()`; `InputConfig.touch_mode`
(loaded/saved with the other control settings; `--default-input` resets it to auto); `arcade_host.gd` touch prompts.

## Verification
`tools/agent_client/touch_controls_check.gd` on the real `main.tscn` (`-- --day1`), simulated touches through
`Input.parse_input_event` in window coordinates (the path a phone takes), multi-touch by index. It backs up and restores
`user://controls_settings.json` (there was none on this box; it's removed again after the run).
```
godot --headless --fixed-fps 60 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1            # desktop default
godot --headless --fixed-fps 60 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1 --touch-ui # forced
```
| check | result |
|---|---|
| `touch_controls_check.gd`, desktop default (no flag) | **PASS 57/57** |
| `touch_controls_check.gd -- --touch-ui` | **PASS 54/54** |
| same check, rendered with `--stills` | **PASS 54/54** (21:00 PT) |
| `hbt_checks.py --with-godot` | game 100, campusos 332, choicescript 30, godot_runs 50 passed, godot PASSED; drift WARNING (pre-existing CampusOS copies) → **ALL GREEN (with warnings)** |
| `controls_regression` | **CONTROLS PASS** walk/sprint/interact/camera/bindings |
| `play_day1` seed 1 | DONE, 62 steps, 0 errors |
| `play_day2` seed 1 | DONE, 100 steps, 0 errors |
| `replay_check` Day 1 / Day 2 (2 copies each) | **REPLAY_IDENTICAL / REPLAY_IDENTICAL** |
| web build in headless Chrome, emulated 1280x800 touch tablet | started in 6-9 s on localhost (WebGL2, Compatibility); taps skipped the Moving Day panels, the 2-choice ending and got into the game; touch overlay showed itself (auto); Menu tap opened pause incl. Touch controls / Full screen; stick drag pushed the puck. Stills `renders/touch_controls/web/web3_*.png` |

Rendered stills (final layout, `--touch-ui`, 1280x720): `renders/touch_controls/town_touch.png`, `dive_touch.png`,
`arcade_touch.png`, `dialogue_touch.png`, `menu_touch.png`.

## Web export (private)
Refreshed Dec 10, 21:00 PT: `godot --headless --path . --export-release "Web" ../web-export/index.html` (exit 0).
Web templates 4.7.2 are installed; the project already renders with `gl_compatibility` on web, so Forward+ is not a blocker.
The previous export is kept at `../web-export-prev-2026-12-10-pre-touch/`.

| file | bytes | sha256 |
|---|---|---|
| `web-export/index.pck` | 291,768,236 | `4ad32bc6aa4bad834fa27fcf1b700880d9422ef0f8329d71e47f752361140413` |
| `web-export/index.wasm` | 39,514,754 | `fc74679e3b97f76878947fcd4fbe1268cbfa6188182a2e33bbc3f5dc9bfa57d0` |
| `web-export/index.js` | 279,815 | `33c94cb3175f3333b82e2a3be5e8e86f77986f0aa2042b1631f6367a4e5bb6ba` |
| `web-export/index.html` | 5,474 | `dfcd8b477762b080b9a8d553a9f9e9fb4d38e873c204aa4ac05461074765aa35` |
| `web-export/serve_lan.py` (new, stdlib) | 2,062 | `8b04b9fc445059c27b6db03e4d82b5cbe07504f862500636298b0f1c8e745315` |

Whole folder ≈ 331 MB. Local check: `serve_lan.py` served every file with the right content types (200).

### How Issac tests on the phone / Galaxy Tab S
1. Copy the whole `web-export/` folder to the laptop (OneDrive, private, or a USB copy). **Keep it private:** the pack
   contains `data/dorm_items.json` (Issac's real PC parts list). Don't upload it to a public host or itch.io.
2. On the laptop, in that folder: `python serve_lan.py` (prints the laptop address, e.g. `http://192.168.x.x:8060`).
3. Godot web needs a "secure context". `localhost` is one, plain `http://192.168...` is not, so on the tablet in Chrome,
   once: open `chrome://flags/#unsafely-treat-insecure-origin-as-secure`, enter the printed address, set Enabled, Relaunch.
   (Or host the folder over HTTPS; not set up here.)
4. Open the address on the tablet, turn it sideways. Tap to skip the intro/cutscene panels. The touch controls appear by
   themselves on the first touch.
Windows export: possible (template installed) but not useful for a tablet, so not rebuilt.
Android APK: the Android export templates are installed, but there is no Android SDK, JDK or debug keystore on the box, so no APK.

## Known limits
- Not yet tried on a real phone/tablet; the web check used emulated touch in headless Chrome on the box.
- HUD hint lines still show key prompts ("[E] PUSH", "[E] next · [Esc] skip"); the touch buttons carry their own labels.
- Cutscene skip is Esc only (taps advance one panel at a time).
- OneDrive upload was not done (needs the user's go-ahead / their account).
