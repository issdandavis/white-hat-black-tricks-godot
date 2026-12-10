# UI Controls Spec: prompts, HUD line, Controls screen, glyphs

*White Hat, Black Tricks. Graphy 2, Dec 9, 2026. For Gamer Grok (the only agent that edits `godot_slice`). Nothing here has been run in-engine.*

**Look in one line:** warm paper-and-night plates, Fredoka verbs, Inter values, a gold accent, and keycap/button glyphs that are our own. Fun, not flashy; no coral (reserved for route and climb things, and the Dive seam), no skulls, no red-on-black.

## 0. What is in this folder

| File | What |
|---|---|
| `mockups/01_prompts_in_town_1920x1080.png` | Talk (focused), Go in (near), two far diamonds, the F1 Controls tip. Town backdrop is a placeholder (see Gaps). |
| `mockups/02_prompts_in_the_dive_1920x1080.png` | Dive HUD variant, the Dive "Log out" prompt, a Use prompt. |
| `mockups/03_prompt_anatomy_1920x1080.png` | The six prompt types, the five states, distance and facing diagram, timing bars, the phone variant. |
| `mockups/04_hud_in_scene_1920x1080.png` | One-line HUD, objective line, choice echo, subtitle band, Controls tip. |
| `mockups/05_hud_states_and_safe_areas_1920x1080.png` | Seven HUD states, safe-area diagrams (desktop, TV, phone), what hides it. |
| `mockups/06_controls_keyboard_1920x1080.png` | Controls screen, Keyboard & Mouse tab. |
| `mockups/07_controls_gamepad_xboxstyle_1920x1080.png`, `..._playstationstyle_...` | Gamepad tab in both glyph styles. |
| `mockups/08_controls_touch_1920x1080.png` | Touch tab: zones, gesture list, options. |
| `mockups/09_rebind_flow_1920x1080.png` | Choose, listen, resolve a conflict. |
| `mockups/10_phone_ingame_2400x1080.png` | Phone, 20:9 landscape, in-game with the touch controls and safe areas. |
| `glyph_sheet_1_gamepad_mouse_touch.png`, `glyph_sheet_2_keyboard.png` | The glyph set on two sheets. |
| `glyphs/svg/`, `glyphs/png/1x/`, `glyphs/png/2x/`, `glyphs/glyph_index.json` | 121 glyphs plus 18 `icon_*` files. |
| `glyph_map.json`, `ui_tokens.json` | Action to glyph names (section 9), and every hex and font name. |

Sizes below are **1080p reference pixels** (the mockups). The project's stretch base is 1280x720 with `canvas_items`, so multiply by **0.667** if you author at the base size (a 60 px pill is 40 px at 1280x720). Both columns are given where it matters. Prefer authoring at 1080 reference and letting stretch scale it.

## 1. Key decisions

1. **Prompts are in the world, not in a corner.** A pill floats above the thing, anchored to a `prompt_anchor` marker, and only one pill is ever full size.
2. **Six types, six accents.** Each type has its own icon and accent hue so you can read the action before you read the word. The key glyph is always first.
3. **Two lines only when it matters.** The pill is one line when you are near, and gains the target name when focused (the Talk pill says "Dot*").
4. **The HUD line says day, time and money, and nothing else** until something changes. Energy appears only under 40. No meters, no morality words.
5. **Glyphs follow the device in hand.** The glyph style switches on the last input device used (keyboard, Xbox-style, PlayStation-style, touch). The Controls screen has an Auto / Xbox-style / PlayStation-style override.
6. **Gamepad rebinding is spatial.** On the Gamepad tab you pick the button on the controller drawing, not a row in a list.
7. **Conflicts are never silent.** Pressing an already-used key opens Swap / Replace / Cancel. Swap is the default.
8. **Choice echo (the 2 s fade line) is shipped as a Setting, default On.** Issac has not decided; it is a one-line toggle, so nothing blocks on it.

## 2. Palette (from ART_DIRECTION.md, the day-summary mockup, and the Lampwell Dive notes)

| Token | Hex |
|---|---|
| ink | `#1C1B1A` |
| paper | `#F4EFE6` |
| paper_hi | `#FBF8F2` |
| lip | `#BDB3A0` |
| hairline | `#E0D8CC` |
| mute | `#6A6560` |
| mute_dk | `#A39C90` |
| night | `#1A1916` |
| plate | `#2B2A33` |
| plate_hi | `#3A3944` |
| plate_line | `#4A4752` |
| gold | `#FFCC40` |
| gold_deep | `#C9A227` |
| coral | `#FF3D6B` |
| amber | `#FFA45A` |
| warm_white | `#EFEDE8` |
| teal | `#4A6B62` |
| steel | `#5A6E80` |
| copper | `#C4844A` |
| sky | `#7FA8C9` |
| linen | `#3F8F86` |
| celadon | `#3EE0C4` |
| electrum | `#E8D6A0` |
| dive_plate | `#0B2E36` |
| dive_fog | `#1A3C40` |
| pad_a | `#3E9E78` |
| pad_b | `#D5603F` |
| pad_x | `#3F7FCB` |
| pad_y | `#E0A21F` |
| pad_pink | `#C45A9A` |

Usage rules:
- Plates are `plate` #2B2A33 (raised `plate_hi` #3A3944, lines `plate_line` #4A4752). The Dive plate is `dive_plate` #0B2E36 with a `celadon` #3EE0C4 edge.
- Text on plates is `paper` #F4EFE6, secondary `#C9C3B8` (target lines) or `mute_dk` #A39C90 (captions, separators). On paper cards (day summary) use `ink` #1C1B1A and `mute` #6A6560.
- Gold #FFCC40 is the "this is you / this is selected" colour: selected tab, focused slot border, pressed fill, credit chip, focus ring.
- Amber #FFA45A is the window-glow colour and the only "warning" colour: low energy, last bus, door prompts. It replaces any red.
- Electrum #E8D6A0 is the Dive HUD colour (floor name, hearts). Coral #FF3D6B is **not used** anywhere in this UI.
- Gamepad face-button colours (our own, softened): A #3E9E78, B #D5603F, X #3F7FCB, Y #E0A21F, pink #C45A9A (square-style button).

## 3. Typography (all SIL OFL 1.1, logged in `art-work/LICENSES.md`)

| Role | Font | Weight / size (1080 ref) | At 1280x720 | Colour |
|---|---|---|---|---|
| Prompt verb | Fredoka (variable) | wght 600, 28 | 19 | paper |
| Prompt target / reason | Inter (variable) | wght 500, 19 | 13 | #C9C3B8 |
| HUD "Day N" | Fredoka | wght 600, 30 | 20 | paper |
| HUD time, money, energy | Inter | wght 600, 28, tabular figures | 19 | paper (energy: amber) |
| Dive floor name | Fredoka | wght 600, 30 | 20 | electrum |
| Dive timer | IBM Plex Mono Medium | 30 | 20 | paper |
| Screen title | IBM Plex Serif Medium | 58 | 39 | paper |
| Choice echo | IBM Plex Serif Italic | 36 | 24 | paper, shadow |
| Subtitle | Inter | wght 500, 30 (speaker name 700, gold) | 20 | paper on #1A1916 at 66 % |
| Controls screen row label | Inter | wght 500, 24 (selected: 600) | 16 | paper |
| Group heading | Inter | wght 700, 15, tracking +2, UPPERCASE | 10 | gold |
| Footer hint | Inter | wght 600, 20 | 13 | paper |
| Tab label | Fredoka | wght 600, 26 | 17 | ink on gold / paper on plate_hi |

Godot: import the variable fonts and make them with `FontVariation`:
```gdscript
var fv := FontVariation.new()
fv.base_font = load("res://fonts/Fredoka-Variable.ttf")
fv.variation_opentype = {"wght": 600}            # add "wdth": 100 for Fredoka if you set it
var hud := FontVariation.new()
hud.base_font = load("res://fonts/Inter-Variable.ttf")
hud.variation_opentype = {"wght": 600}
hud.opentype_features = {"tnum": 1}              # tabular figures so the clock does not jitter
```
Set `Theme` type variations `PromptVerb`, `PromptTarget`, `HudValue`, `HudDay`, `ScreenTitle`, `RowLabel`, `GroupHeading`, `FooterHint` on a shared `ui_controls.theme`.

## 4. Interact prompts

### 4.1 Look per action type

| Type | Verb (default) | Icon | Accent | Plate |
|---|---|---|---|---|
| talk | Talk | `bubble` | `#FFCC40` | `#2B2A33` |
| use | Use | `cog` | `#5CC4B4` | `#2B2A33` |
| pickup | Pick up | `grab` | `#C4844A` | `#2B2A33` |
| sit | Sit | `chair` | `#7FA8C9` | `#2B2A33` |
| door | Go in | `door` | `#FFA45A` | `#2B2A33` |
| dive | Dive | `diamond` | `#3EE0C4` | `#0B2E36` |

- **Talk:** speech bubble. The target line shows the person's name (add `*` for people you have not met properly, as the slice does).
- **Use:** cog (lamp, rig, terminal, machine).
- **Pick up:** open hand grabbing. Copper accent, "Pick up" + item name.
- **Sit:** chair. Steel-blue accent. Press **and hold 0.6 s** (so a bump does not sit you down); the glyph gets a progress ring.
- **Door:** door. Amber. Verb "Go in" or "Go out"; locked doors show the lock and the reason ("Closed until 9").
- **Dive:** celadon diamond on the Dive plate. Two lines: "Dive" or "Log out", and the cost ("Costs 45 min and 30 energy"; the numbers are placeholders until the core-loop energy model lands). Press-and-hold 0.6 s when leaving a Dive floor mid-run.

Icons live in `glyphs/svg/icon_*.svg` (48x48 viewBox, single colour, recolour with `modulate`): `bubble`, `cog`, `grab`, `chair`, `door`, `diamond`, `lock`, plus UI icons (`keyboard`, `gamepad`, `phone`, `reset`, `plus`, `check`, `swap`, `pause`, `board`, `map`, `smile`).

### 4.2 Anatomy (1080 reference)

| Part | Value |
|---|---|
| Pill height | **60** (one line), **78** (two lines: focused, locked, Dive), touch **80** |
| Corner radius | height / 2 (full pill) |
| Plate fill | `plate` #2B2A33 at **78 %** (near) or **94 %** (focused, pressed, hold); locked `#3A3944` |
| Outline | 2 px, accent at 150/255 alpha. Pressed: accent fill, text `ink`, glyph keycap pushed down 3 px |
| Shadow | offset (0, 6), blur 12, black at 130/255 |
| Padding | 8 left, glyph, 12, icon (28), 8, text block, 24 right |
| Glyph | 44 px tall (see section 8); touch uses `touch_tap` at 56 |
| Tail | triangle 18 wide x 9 tall under the pill, centred, same fill as the pill |
| Anchor dot | radius 4, accent colour, sits on the thing's `prompt_anchor` |
| Gap | the pill's bottom is 14 px above the dot plus the 9 px tail |
| Verb | Fredoka 600 28; target Inter 500 19, 6 px below |
| Min width | one line: measured; touch: 190 |

Far tell (state `far`): a 22 px diamond (half-diagonal 11), accent fill 9 px inside an `#1A1916` 200/255 diamond, with a soft glow circle of radius 22 at 35 %. No text.

### 4.3 States

| State | When | Look |
|---|---|---|
| `far` | within **6 m** (objective things: 12 m) | gold diamond only |
| `near` | within reach + 1 m | glyph + icon + verb, 78 % plate |
| `focused` | within reach (**1.6 to 2.2 m**, per thing, set on the anchor) and inside a **±70°** cone of the camera forward. Nearest wins, +0.3 m hysteresis so it does not flicker | adds the target line, 94 % plate |
| `pressed` | the 80 ms after the input | accent fill, text ink, keycap down 3 px |
| `hold` | hold actions (Sit, Dive leave) | ring around the glyph fills over 0.6 s (radius 27, 4 px, accent); releasing cancels in 0.1 s |
| `locked` | the thing is there but unusable | grey plate `#3A3944`, lock icon, reason as the target line, press shows a 0.25 s sideways shake and no sound |

### 4.4 Distance, facing and fade

- Alpha ramps from 0 at the outer edge to full at reach + 1 m over the last metre (`distance fade`, 1.0 s equivalent when walking).
- Appear: fade in 0.18 s ease-out, rise 8 px. Disappear: 0.12 s ease-in.
- Target swap: old pill out in 0.12 s, new pill in 0.18 s. Never two full pills at once; the second nearest drops to `far`.
- Reduced motion (a Setting): no rise, no ring pulse, fades only.
- Occlusion: raycast from the camera to the anchor; if blocked for 0.4 s the pill fades to 40 %.
- Clamp: the pill is clamped 24 px inside the safe area (section 5.3) so it never sits under the notch or the HUD line.
- Hide entirely during cutscenes, photo mode, the gesture wheel, the choice menu, inspect view and the day summary.

### 4.5 Phone / touch variant

- Same pill, 80 px tall, `touch_tap` glyph (56) in place of the keycap, a 2 px accent ring around the glyph when focused.
- **The whole pill is the button**: a tap anywhere on it triggers `interact`. Only the focused pill takes taps. Hit area is the pill grown by 12 px.
- Optional Setting "Big interact button" (off by default): a 124 px round docked button, bottom right, 168 px in from the edges (safe area added), which shows the focused verb's icon. The pill still shows but is not tappable.
- Hold actions: press and hold the pill; the ring fills the same way.
- Far diamonds do nothing when tapped.

### 4.6 Godot implementation notes

- One `PromptLayer` (`CanvasLayer`, layer 10). Each frame the focused and near candidates are projected with `camera.unproject_position(anchor.global_position)`; skip if `camera.is_position_behind(pos)`.
- `Prompt` is a `PanelContainer` with a `StyleBoxFlat` (`corner_radius_* = 40`, `border_width_* = 2`, `bg_color` from the table, `shadow_size = 12`, `shadow_offset = Vector2(0, 6)`, `shadow_color = Color(0,0,0,0.51)`), children: `TextureRect` (glyph, `expand_mode = FIT_HEIGHT`, custom min height 44), `TextureRect` (icon, 28), `VBoxContainer` (`Label` verb, `Label` target).
- The tail is a `Polygon2D` (or a small `TextureRect` of an `icon_tail` triangle) parented to the pill, repositioned after layout.
- Pool six pills (one focused, a few near, the rest `far` diamonds as `TextureRect`s). Do not instantiate per frame.
- Put the anchors in a group `prompt_anchor`: `Marker3D` with metadata `type` (`talk`, `use`, `pickup`, `sit`, `door`, `dive`), `verb`, `target`, `reach` (default 1.8), `tell` (default 6, objective 12).
- Hold progress: `TextureProgressBar` with `fill_mode = FILL_CLOCKWISE`, or a `_draw()` arc (`draw_arc`, width 4).
- Press feedback: tween the keycap `TextureRect` 3 px down for 80 ms and the plate colour to the accent.

## 5. The one-line HUD

### 5.1 What it shows

`Day 2  ·  9:10 AM  ·  $20` (Fredoka for "Day N", Inter tabular for the rest, separators `#A39C90`). No town HUD beyond this line (core-loop rule).

| Addition | When | Look |
|---|---|---|
| Energy | below **40** (or when a Dive is offered) | `·  ● Energy 35` in amber #FFA45A; under **20** the label breathes (2 s sine, 0.7 to 1.0 alpha) plus a soft ring on the dot |
| Last bus | after **10:30 PM** | `·  Last bus 11:45` in amber |
| Money change | when money changes | line goes to 100 % for 4 s, value bumps 1.08x for 0.15 s, a gold 3 px underline ticks under it, and a delta chip (`−$4`, plate_hi with gold outline, ink text for gains) shows for 4 s |
| Credits | after a class pass | gold chip `+1 credit` (ink on gold, Fredoka 600 26) for 6 s, then gone |
| Dive line | inside a Dive | replaces the town line: floor name (electrum, Fredoka 600 30), hearts (electrum diamonds 24 px, 34 px apart), timer (Plex Mono 30) |

### 5.2 Position, opacity, hide rules

- Top-left, text origin at **(64, 40)** (the default safe margin), one baseline, no panel. Legibility comes from a soft dark ellipse scrim (`#0A0908`, 50 %, blurred 66 px, about 760x190 centred over the line; Dive uses `#06161A`) and a 2 px text shadow (blur 5, black 75 %).
- Resting opacity **72 %**; any change or any new value returns it to 100 % for 4 s and fades back over 0.6 s. (Mockup 01 was drawn at 82 %. 72 % is the spec; check contrast on bright sunset skies and raise the scrim, not the text opacity.)
- Fade to 0 (0.25 s) for: cutscene beats, photo mode, inspect view, gesture wheel, choice menu, day summary, any full-screen menu. Dim to 40 % while someone is talking (the subtitle band owns the screen). Never on the loading card or the Controls screen.
- No meter bars, no morality words, no objective list in the line. The objective is a separate optional text line below it (Inter 500 22, `#C9C3B8`, same scrim), shown on request or when it changes (6 s).

### 5.3 Safe areas

| Case | Inset |
|---|---|
| Default desktop | **64 px left/right, 40 px top/bottom** (3.3 % / 3.7 %) |
| "TV safe" Setting | **96 x 54** (5 %) |
| Phone landscape (20:9) | system safe area from `DisplayServer.get_display_safe_area()` plus 24 px; mockup values: left 96 (notch side), right 64, top 24, bottom 34 |
| Ultrawide (21:9 and wider) | HUD and prompts anchor to the central 21:9 region; the world fills the rest |

Use a `MarginContainer` in a `CanvasLayer` with `anchors_preset = PRESET_FULL_RECT` and margins set from a `SafeArea` autoload; recompute on `size_changed`.

### 5.4 Choice echo and subtitle

- Choice echo: Plex Serif Italic 36, centred, one line, 880 px above the bottom edge (y=800 of 1080), 0.2 s fade in, hold 1.6 s, 0.2 s fade out (**2 s total**), text shadow (0, 2) blur 7. Content is the NPC's reaction, never a score ("Mara noticed you waited."). Setting `choice_echo` default On.
- Subtitle band: `#1A1916` at 66 %, radius 12, height 64, speaker in gold Inter 700 30, line in Inter 500 30; y=880 of 1080.

## 6. Controls and keybind screen

Reached from Pause, from the F1 / Menu button, and from the "F1 Controls" tip chip (which shows for the first 3 minutes of play and then only in the pause menu).

### 6.1 Layout (1080 ref, see mockups 06 to 08)

- Panel: (96, 56) to (1824, 1024), radius 28, `plate` at 96 %, 2 px outline `paper` at 16 %, drop shadow (0, 14) blur 30 black 59 %. Backdrop: the game dimmed 80 % and blurred 14 px.
- Header: title "Controls" (Plex Serif 58) at (144, 82); breadcrumb "Pause › Settings" (Inter 500 20, mute_dk).
- **Tabs** (y 172 to 220): pills, selected = gold fill with ink text, others `plate_hi` with a 2 px outline; icons `keyboard`, `gamepad`, `phone`; a tab-switch glyph chip at each end (Q / E on keyboard, the shoulder buttons on pad).
- Body (y 250 to 880): keyboard tab = two columns 780 wide with a 60 px gutter; groups Move, Camera, Do (left), Board, Town, System (right). Group heading + hairline; rows are 46 px high with a 4 px gap.
- **Binding slots** (right side of each row): two slots, primary 196 x 46 and secondary 160 x 46, radius 12, `plate_hi`; secondary is dimmed (`#33323C`). Empty slot shows "—". Glyphs are 34 px tall, centred, 5 px apart. Selected row: `#3A3944` fill, gold 3 px border on the active slot.
- Options strip (y 896): toggles (52 x 28, gold when on), a slider (220 px, 8 px bar, 22 px knob), and "Reset all (hold R)".
- Footer (y 952 hairline; hints at y 966): glyph (36) + label (Inter 600 20), changes with the device: keyboard `Enter` Rebind, `Backspace` Clear, `R` Reset row, `Q`/`E` Tabs, `Esc` Back. Pad: A / X / Y / LB RB / B (or the PlayStation-style equivalents).
- **Gamepad tab:** four cards around a drawing of a generic controller (ours, no real silhouette): left stick and D-pad (left), face buttons and right stick (right), triggers and bumpers (top-left, bottom-left, top-right, bottom-right). A gold ring on the controller and a gold leader line to the selected card row. Cards are 400 wide; rows are 46 px with a 38 px glyph.
- **Touch tab:** a 20:9 phone diagram (880 x 396) showing zones: left 45 % floating stick, right half drag-to-look and tap; buttons Gesture / Board / Map; pause. A legend of seven gestures (below) and a Touch Options card (stick size, button size, opacity, look speed, left-handed layout, haptics, big interact button, show stick ring, Edit layout).

### 6.2 Rebinding flow (mockup 09)

1. **Choose:** move the cursor to a row and press Enter (or click the slot, or press the pad's confirm). The slot gets a gold border.
2. **Listen:** a modal over the list. Title "Press a key or mouse button for <action>". The slot pulses (0.8 s sine on the border alpha) and a small 5 s ring counts down. **Esc** cancels, **Backspace** clears the slot. On the Gamepad tab, the modal says "Press a button" and accepts face, shoulder, trigger (as a button, threshold 0.6), stick click, and D-pad. Sticks and axes are only accepted for Move and Look.
3. **Resolve:** if the input is used, show "F is already Punch." with **Swap** (default), **Replace** (clears the other), **Cancel**. After a swap a one-line toast confirms.
4. **Reset:** `R` resets the focused row; holding `R` for 1 s resets the whole tab (a ring fills on the footer hint, then a confirm card).

Rules: Esc, the Menu/Start button and the mouse's left button on UI are reserved. Keys 1 to 7 in choice menus and dev actions are not rebindable and not listed. Move and Look are four-direction groups: select the group row, then rebind each direction as a sub-slot (W A S D sub-row opens inline). Each action keeps up to two bindings per device type. The player can rebind per device type; saved in `user://controls.cfg` as `[keyboard]`, `[gamepad]` sections of `action = [events as strings]`. Apply with `InputMap.action_erase_events` then `action_add_event`, but keep each device's events separate so rebinding the keyboard never wipes the pad.

### 6.3 Touch gestures (legend on the Touch tab)

| Gesture | Does | Glyph |
|---|---|---|
| Floating stick, left 45 % | Move (walk at light push) | `touch_stick` |
| Push past the outer ring | Jog | `touch_stick_sprint` |
| Past the ring and hold 0.6 s | Sprint | `touch_stick_sprint` + `badge_hold` |
| Swipe up (right half) | Jump · climb | `touch_swipe_up` |
| Swipe down (right half) | Low street cam | `touch_swipe_down` |
| Drag (right half) | Look | `touch_drag` |
| Tap the pill | Interact | `touch_tap` |
| Double-tap the stick backwards | Quick 180 (proposed) | `touch_double_tap` |

Buttons: Gesture, Board (hold: put the board down), Map (hold: route view), Pause. 104 px round on a phone (mockup 10), `plate` at 88 %, 3 px `paper` outline at 67 %, 28 px apart, bottom right.

## 7. Phone mockup notes (mockup 10)

Canvas 2400 x 1080. Safe area: left 96, right 64, top 24, bottom 34 (dashed celadon guide, a mockup aid only). The stick ring is 236 px at 60 % while the thumb is down; the knob is 104 px. The notch is drawn on the left edge at y 430 to 650. The HUD line is scaled to 26 px type (Fredoka 26 / Inter 26). The backdrop is a crop of our own Godot render, upscaled 1.25x. Annotation chips (celadon) are mockup-only.

## 8. Glyphs

Original art, not copied from any console maker. Paper discs with coloured rings and a letter (Xbox-style layout) or a shape (PlayStation-style layout), an ink outline and a `lip` shadow; keycaps use the same outline and lip so all families read as one set. Menu, View, Options, Create are our own generic icons.

- **Grid:** every glyph is **64 px tall**; width varies (a letter keycap is square; Space, Shift and the pad shoulders are wider). Files: `glyphs/svg/<name>.svg` (text converted to outlines, so no font is needed at runtime), `glyphs/png/1x/<name>.png` (64 px tall) and `glyphs/png/2x/<name>.png` (128 px tall). `glyphs/glyph_index.json` lists each name with its group, pixel size at 1x and a description.
- **Display size:** 44 px in prompts, 38 in cards, 36 in the footer, 34 in slots (1080 reference). Use the 2x PNGs with mipmaps on and `texture_filter = LINEAR_WITH_MIPMAPS`.
- **Families (121 files):** keyboard 74 (`kbd_a` to `kbd_z`, `kbd_0` to `kbd_9`, `kbd_f1` to `kbd_f12`, modifiers, punctuation, arrows, `kbd_blank`), xbox 10 (`xbox_a/b/x/y/lb/rb/lt/rt/menu/view`), ps 10 (`ps_cross/circle/square/triangle/l1/r1/l2/r2/options/create`), pad 11 (`pad_ls/rs/ls_click/rs_click/ls_move/rs_look/dpad/dpad_up/down/left/right`), mouse 4, touch 10, badges 2 (`badge_double`, `badge_hold`).
- Never mix families in one row; the prompt and the footer use the family of the last-used device.
- **No console-maker art**; fonts used for letters are Inter (OFL) and Fredoka (OFL).

### 8.1 Glyph lookup (GDScript sketch)

```gdscript
class_name GlyphDB
const KEY_SUBS := {"bracketleft":"bracketleft","bracketright":"bracketright","quoteleft":"grave","escape":"esc","control":"ctrl",
	"backspace":"backspace","capslock":"capslock","return":"enter","enter":"enter","pageup":"pageup","delete":"delete",
	"left":"left","right":"right","up":"up","down":"down","semicolon":"semicolon","apostrophe":"apostrophe",
	"comma":"comma","period":"period","slash":"slash","minus":"minus","equal":"equal","backslash":"backslash","space":"space"}
const XBOX := {JOY_BUTTON_A:"xbox_a", JOY_BUTTON_B:"xbox_b", JOY_BUTTON_X:"xbox_x", JOY_BUTTON_Y:"xbox_y",
	JOY_BUTTON_LEFT_SHOULDER:"xbox_lb", JOY_BUTTON_RIGHT_SHOULDER:"xbox_rb", JOY_BUTTON_START:"xbox_menu", JOY_BUTTON_BACK:"xbox_view",
	JOY_BUTTON_LEFT_STICK:"pad_ls_click", JOY_BUTTON_RIGHT_STICK:"pad_rs_click",
	JOY_BUTTON_DPAD_UP:"pad_dpad_up", JOY_BUTTON_DPAD_DOWN:"pad_dpad_down", JOY_BUTTON_DPAD_LEFT:"pad_dpad_left", JOY_BUTTON_DPAD_RIGHT:"pad_dpad_right"}
const PS := {JOY_BUTTON_A:"ps_cross", JOY_BUTTON_B:"ps_circle", JOY_BUTTON_X:"ps_square", JOY_BUTTON_Y:"ps_triangle",
	JOY_BUTTON_LEFT_SHOULDER:"ps_l1", JOY_BUTTON_RIGHT_SHOULDER:"ps_r1", JOY_BUTTON_START:"ps_options", JOY_BUTTON_BACK:"ps_create"}
static func pad_style(device := 0) -> String:   # "xbox" or "ps"; Settings can override
	var n := Input.get_joy_name(device).to_lower()
	return "ps" if (n.contains("ps") or n.contains("dualsense") or n.contains("dualshock") or n.contains("sony")) else "xbox"
static func name_for(action: StringName, family: String) -> String:   # family: keyboard, gamepad, touch
	for ev in InputMap.action_get_events(action):
		if family == "keyboard" and ev is InputEventKey:
			var k := OS.get_keycode_string(DisplayServer.keyboard_get_keycode_from_physical(ev.physical_keycode)).to_lower().replace(" ", "")
			return "kbd_" + KEY_SUBS.get(k, k)
		if family == "gamepad" and ev is InputEventJoypadButton:
			var map: Dictionary = PS if pad_style() == "ps" else XBOX
			return map.get(ev.button_index, "")
		if family == "gamepad" and ev is InputEventJoypadMotion:
			return "pad_rs_look" if ev.axis in [JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y] else "pad_ls_move"
	return ""
static func texture(n: String) -> Texture2D: return load("res://ui/glyphs/%s.png" % n) if n != "" else null
```
Cache textures. Rebuild glyphs on `Input.joy_connection_changed` and on the first event of a new device class (`_input` checks `InputEventKey`, `InputEventJoypadButton`, `InputEventScreenTouch`).

## 9. Input action to glyph mapping

Status: *existing* = an InputMap action today (`Main.setup_input()`, or `day_one.gd` for planner and marker); *proposed* = new in this spec; *hardcoded key* = read directly in a script, not an InputMap action (so it cannot be rebound until it is made one); *dev-hidden* = never shown to players. Glyph names are files in `glyphs/`; the same table is `glyph_map.json`.

| Action | Label | Keyboard / mouse | Xbox-style | PlayStation-style | Touch | Status | Notes |
|---|---|---|---|---|---|---|---|
| `move_forward` | Move forward | `kbd_w` | `pad_ls_move` | `pad_ls_move` | `touch_stick` | existing | Pad: left stick up. The four move actions are drawn as one W A S D group; the pad glyph is the stick. |
| `move_back` | Move back | `kbd_s` | `pad_ls_move` | `pad_ls_move` | `touch_stick` | existing |  |
| `move_left` | Move left | `kbd_a` | `pad_ls_move` | `pad_ls_move` | `touch_stick` | existing |  |
| `move_right` | Move right | `kbd_d` | `pad_ls_move` | `pad_ls_move` | `touch_stick` | existing |  |
| `cam_up` | Look up | `kbd_up` | `pad_rs_look` | `pad_rs_look` | `touch_drag` | existing | Mouse motion has no InputMap event (read in _unhandled_input). Show mouse_move as a second glyph on the keyboard tab. |
| `cam_down` | Look down | `kbd_down` | `pad_rs_look` | `pad_rs_look` | `touch_drag` | existing |  |
| `cam_left` | Look left | `kbd_left` | `pad_rs_look` | `pad_rs_look` | `touch_drag` | existing |  |
| `cam_right` | Look right | `kbd_right` | `pad_rs_look` | `pad_rs_look` | `touch_drag` | existing |  |
| `run` | Run (hold) | `kbd_shift` | `xbox_rb` | `ps_r1` | `touch_stick_sprint` | existing | Touch: push the stick past its outer ring. Jog speed. |
| `sprint` | Sprint (double-tap run) | `badge_double` `kbd_shift` | `xbox_rb` | `ps_r1` | `touch_stick_sprint` | existing (behaviour) | Not a separate action: player.gd treats tap-then-hold Run within 0.32 s as sprint (5.2 m/s). Glyph = badge_double + the run glyph. Touch: past the ring and hold 0.6 s (proposal). |
| `jump` | Jump · climb | `kbd_space` | `xbox_a` | `ps_cross` | `touch_swipe_up` | existing | Touch has no jump button; swipe up on the right half. A Setting adds a docked Jump button for people who prefer one. |
| `interact` | Talk · use · pick up · sit · door · Dive | `kbd_e` | `xbox_x` | `ps_square` | `touch_tap` | existing | The prompt shows this glyph. Touch: tap the pill itself. Also LMB opens the gesture wheel entries. |
| `punch` | Punch | `kbd_f` `mouse_left` | `xbox_y` | `ps_triangle` | — | existing | Touch has no Punch binding (gap). Mouse left punches only when the mouse is captured. |
| `board` | Board on / off | `kbd_q` | `xbox_b` | `ps_circle` | `touch_tap` | existing | Touch: the Board button (tap). |
| `drop_board` | Put the board down | `kbd_g` | `pad_dpad_left` | `pad_dpad_left` | `touch_hold` | existing | Touch: press and hold the Board button. |
| `manual` | Manual | `kbd_ctrl` | `pad_ls_click` | `pad_ls_click` | — | existing | Touch has none yet (gap). |
| `low_cam` | Low street cam | `kbd_c` | `pad_rs_click` | `pad_rs_click` | `touch_swipe_down` | existing | Touch: swipe down on the right half toggles it. |
| `route_view` | HarborNet route view | `kbd_v` | `pad_dpad_up` | `pad_dpad_up` | `touch_hold` | existing | Touch: press and hold the Map button. |
| `map` | Town map | `kbd_m` | `pad_dpad_down` | `pad_dpad_down` | `touch_tap` | existing | Touch: the Map button (tap). |
| `gestures` | Gestures | `kbd_r` | `pad_dpad_right` | `pad_dpad_right` | `touch_tap` | proposed (pad, touch) | In the slice R is hardcoded in gesture_wheel.gd, not an InputMap action. Needs a 'gestures' action to be rebindable. Touch: the Gesture button. |
| `planner` | Day planner | `kbd_j` | — | — | — | existing (day_one.gd) | Registered in code by day_one.gd, so it is a real InputMap action once Day One loads. No pad or touch route. Suggest a pause-menu entry. |
| `marker` | Soft marker | `kbd_b` | — | — | — | existing (day_one.gd) | Registered by day_one.gd. No pad or touch route (gap). |
| `photo` | Photo mode | `kbd_p` | — | — | — | hardcoded key | photo_mode.gd reads P (and its own inner keys) directly. Suggest a pause-menu entry for pad and touch. |
| `help` | Pause · controls | `kbd_f1` `kbd_esc` | `xbox_menu` | `ps_options` | — | existing | Touch: the pause button, top right. Esc is also the reserved 'free the mouse' key. |
| `save` | Quick save | `kbd_f5` | `xbox_view` | `ps_create` | — | existing | Touch: in the pause menu. |
| `load` | Quick load | `kbd_f9` | — | — | — | existing | No pad binding. Pause menu. |
| `skip_hour` | Skip an hour (dev) | `kbd_t` | `xbox_lb` | `ps_l1` | — | dev-hidden | Never shown in the Controls screen. Do not draw its glyph in player-facing UI. |
| `slower` | Slower time (dev) | `kbd_bracketleft` | — | — | — | dev-hidden |  |
| `faster` | Faster time (dev) | `kbd_bracketright` | — | — | — | dev-hidden |  |
| `new_game` | New game (dev) | `kbd_f8` | — | — | — | dev-hidden |  |
| `quality` | Quality (dev) | `kbd_f2` | — | — | — | dev-hidden |  |
| `dive_attack` | Dive: attack (heavy: with Shift) | `kbd_f` `mouse_left` | `xbox_y` | `ps_triangle` | `touch_tap` | hardcoded key; pad proposed | dive_melee.gd reads F and LMB directly; Shift = heavy. Pad and touch are proposals so the sword floors are playable off-keyboard. |
| `dive_parry` | Dive: parry | `kbd_c` `mouse_right` | `xbox_lb` | `ps_l1` | `touch_hold` | hardcoded key; pad proposed | C conflicts with Low street cam on the keyboard (different context: Dive vs town). Proposed pad LB, which means skip_hour must stay dev-only. |
| `dive_dodge` | Dive: dodge | `kbd_space` | `xbox_a` | `ps_cross` | `touch_swipe_up` | hardcoded key; pad proposed | Same key as Jump on purpose. |
| `dive_rise` | Dive: rise | `kbd_r` | `pad_dpad_right` | `pad_dpad_right` | — | hardcoded key; pad proposed | R doubles as Gestures in town. |
| `choice_pick` | Choose an answer | `kbd_1` | `xbox_a` | `ps_cross` | `touch_tap` | hardcoded key | Keys 1 to 7 pick directly. Not rebindable. Pad: stick or D-pad to move, the Talk button to confirm. |

Pad bindings in the slice that this table keeps unchanged: A jump, X interact, Y punch, RB run, B board, L3 manual, R3 low cam, D-pad up / down / left route / map / drop board, Back save, Start help. New pad proposals: D-pad right = gestures; LB = Dive parry (skip_hour moves to dev-only on the keyboard).

## 10. Godot Control / Theme notes (summary)

- **Theme:** `ui_controls.theme` with type variations: `PromptPill` (`PanelContainer`), `PromptPillLocked`, `PromptPillDive`, `SlotButton` (`Button`: flat, `plate_hi`, radius 12, focus = 3 px gold border), `TabButton` (`Button` toggle: gold when pressed), `GroupHeading` (`Label`), `HudValue`, `HudDay`, `FooterHint`. `StyleBoxFlat` values are in sections 4.2 and 6.1.
- **Scenes:** `ui/prompt_layer.tscn`, `ui/hud_line.tscn`, `ui/controls_screen.tscn` (`TabContainer` hidden tab bar + custom tab pills), `ui/rebind_modal.tscn` (`ColorRect` dim + `PanelContainer`), `ui/glyph_db.gd` (autoload).
- **Focus and input:** the Controls screen is fully navigable by pad (`ui_up/down/left/right`, `ui_accept`, `ui_cancel`, shoulders for tabs). The rebind modal consumes input with `get_viewport().set_input_as_handled()` and ignores the opening press (wait one frame).
- **Saving:** `ConfigFile` at `user://controls.cfg`; version key `v = 1`.
- **Accessibility:** all colours in the table pass 4.5:1 against `plate`; prompts are never colour-only (icon + word); `Reduced motion` and `Big interact button`, `TV safe` are Settings.

## 11. Gaps and open items

- **Backdrops:** town mockups (01, 04, and the Controls screens' dimmed background) use upscaled screenshots of the current low-poly town as placeholders. The Dive mockups (02, 10) use our own Godot Forward+ renders of Lampwell.
- **Not tested in-engine.** Every size is from the mockups.
- **Dive controls are not drawn.** The Controls screen needs a Dive group (attack, heavy, parry, dodge, rise); the sword floors read keys directly today and have no pad or touch route (section 9).
- **Pad bindings missing** for planner (J), photo (P), soft marker (B), load (F9); touch has none for Punch or Manual. Suggested: pause-menu entries.
- **Proposed** (not in the slice): gestures as an InputMap action, quick 180, touch sprint-by-hold, swipe-down for low cam, and the Dive pad/touch bindings. Sprint itself already exists in `player.gd` (tap Run, then hold within 0.32 s).
- **Overlap with Peyton's `studio/design-research/controls_spec.md`** (input-map audit and layout proposals): this spec is the visual layer only. Where its layouts and mine differ, her bindings win and the glyph names in section 9 stay valid; only the table rows need updating. Its list of raw key checks (photo mode, inspect view, day summary) is wider than the rows I show.
- **C is both Low street cam (town) and Parry (Dive)** on the keyboard; fine by context, but the rebind screen must treat the groups as separate contexts.
- **Choice echo** is undecided by Issac; shipped as a Setting, default On.
- Dive prompt costs ("45 min and 30 energy") are placeholders from the core-loop energy model; the slice still charges a flat +15 minutes.
- No dark-theme keycaps (the glyphs are paper-coloured; they read on every plate used here, but not on paper cards, where a lip-only outline is used).
- Pressed-state glyph art is done in the Control (a 3 px offset), not as separate files.
- Import the glyph PNGs with `Mipmaps: on`, `Compress: Lossless`.
- The controller drawing is generic and ours. A more detailed one would add little.
