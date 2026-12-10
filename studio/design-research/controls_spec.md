# Controls design spec: White Hat, Black Tricks

Peyton (design and research), Wed Dec 9, 2026. Design only. Nothing in `godot_slice/` was changed and Godot wasn't run. All current-state facts below come from reading the code (file:line given). Proposed numbers are **suggestions** to tune by feel on the laptop.

Scope, from Gamer Grok's brief (`godot_slice/docs/briefs/2026-12-09_characters_day2_controls.md`, Part 3): third-person walk, sprint and turn feel; spring-arm camera and collision; interact prompts; sword controls on Lampwell Threshold with an input buffer; one InputMap with keyboard, mouse and gamepad, rebind-ready. Bridge runs (`play_day1`, `play_day2`, replay) must still pass.

---

## 1. The current input map, as found

`project.godot` has **no `[input]` section**. Every action is built in code by `Main.setup_input()` (`scripts/main.gd:46-78`), and Day 1 adds two more (`scripts/day_one.gd:79-84`). Deadzone is 0.25 on every action.

| Action | Keyboard | Gamepad | Used for |
|---|---|---|---|
| `move_forward/back/left/right` | W / S / A / D | Left stick | Walk, board steering, menus (choice menu reads W/S) |
| `cam_left/right/up/down` | Arrow keys | Right stick | Camera orbit |
| `run` | Left Shift | RB | Jog (hold); sprint (tap, then hold within 0.32 s); harder skate push |
| `jump` | Space | A | Jump, vault/parkour, ollie, leave a grind, **Dive dodge** is not this (see §4) |
| `interact` | E | X | Talk, use, pick up, menus, **log out of the Dive**, summary card advance |
| `punch` | F | Y | Punch animation in town; also advances some beats (`beats.gd:167`) |
| `board` | Q | B | Board carry/ride/ground; **pulse-tag Dive ADS** (`dive.gd:592`) |
| `drop_board` | G | D-pad left | Drop the carried board |
| `manual` | Left Ctrl | L3 | Skate manual |
| `low_cam` | C | R3 | Low close camera toggle |
| `route_view`, `map` | V, M | D-pad up, down | Debug route view, minimap |
| `skip_hour`, `slower`, `faster` | T, [ , ] | LB (skip hour) | Clock debug |
| `save`, `load`, `new_game` | F5, F9, F8 | Back (save) | Saves; **F8 deletes the save** |
| `quality`, `help` | F2, F1 | Start (help) | Graphics, debug text |
| `planner`, `marker` | J, B | none | Day 1 planner / marker |

**Raw key checks that bypass the InputMap** (so rebinding can't reach them, and most have no gamepad):

| Where | Keys | What |
|---|---|---|
| `dive_melee.gd:560-578` | LMB / F = attack (Shift held = heavy), RMB / C = parry, Space = dodge, R = Rise-Step | Lampwell sword combat. **No gamepad at all.** |
| `gesture_wheel.gd:99-114` | R opens; A/D or arrows pick; 1-9 pick | Gesture wheel |
| `photo_mode.gd:170-192, 241-247` | P, 0-6, B, O, J, R, N/Tab, L, H, F12, Z/X/Q/E | Photo mode |
| `inspect_view.gd:178-187` | Q zoom in, Z zoom out, F open book | Inspect view |
| `choice_menu.gd:87-88` | 1-7 pick | Choice menu |
| `day_summary.gd:137`, `intro.gd:218`, `terminal.gd:145` | E/Enter/Space, Esc | Close / advance |

**Mouse:** town camera turns only while the mouse is captured or right mouse is held (`player.gd:204`). A left click captures the mouse, and Esc / `ui_cancel` releases it (`main.gd:624-628`). Mouse look is 0.005 rad/px yaw (about 0.29°/px) and 0.004 rad/px pitch (`player.gd:205-206`). Dive melee uses 0.004 / 0.003 (`dive_melee.gd:595`).

---

## 2. Problems found (evidence)

1. **Sword combat can't be played on a gamepad.** `dive_melee.gd` reads mouse buttons and raw keys only.
2. **Bindings are defined in code, not in `project.godot`**, and several systems read raw keys. There's no rebinding path.
3. **Key meanings change between modes without warning.** Space = jump in town, dodge in the sword Dive. C = low camera in town, parry in the sword Dive. Q = board in town, ADS in the pulse-tag Dive. R = gesture wheel in town, Rise-Step in the sword Dive.
4. **The heavy attack differs from the design.** `core_loop.md` says "Heavy: hold left click 0.40, release." The code uses Shift held + click (`dive_melee.gd:566`).
5. **Indoor camera clipping.** The bridge's own note says the apartment "is a roofless dollhouse whose walls have no colliders, so the arm can't feel them" (`agent_views.gd:124-125`). The player spring arm (`player.gd:117-123`) has the same limit.
6. **Prompts are hard-coded as `[E]`** (`main.gd` `_update_focus`), so gamepad players see the wrong button. Focus is picked by a fixed order (beats → PC → couch → npcs → town_npcs → extras → board) with plain distance checks (1.6-2.2 m) and **no facing check**, so a thing behind Jules can win.
7. **Sprint needs a double-tap** (`player.gd:286-304`, window 0.32 s). Easy to miss, and hard for players who can't tap quickly.
8. **Turn-in-place locks movement for 0.55 s** when a stick flick of 45° or more happens at rest (`player.gd:344-355`). Indoors that can feel like the controls are stuck.
9. **F8 = new game deletes the save** with one press (`main.gd` `_process`).
10. No toggle options (sprint, crouch/manual), no sensitivity or invert settings, no subtitle settings beyond the bigger subtitle band from the looks pass (`hud_clean.gd:42`).

---

## 3. Proposed layouts

Principle: **one action, one meaning per mode**, and every mode's prompts show the right device icon. Modes: **Town** (streets, campus), **Home** (dorm/apartment, unpacking, PC), **Board** (skating), **Dive sword** (Lampwell Threshold), **Dive pulse-tag** (existing first-person ranges).

### 3.1 Town (on foot)

| Action | Keyboard / mouse | Gamepad (Xbox names) | Notes |
|---|---|---|---|
| Move | W A S D | Left stick | Analog: stick tilt under 50% = walk, full tilt = jog when sprint-assist is on |
| Look | Mouse | Right stick | Sensitivity + invert Y in settings |
| Sprint | Left Shift (hold) **or** toggle | LB (hold or toggle) | Replaces double-tap (see §7) |
| Jump / vault | Space | A | Vault auto-triggers at a vaultable edge |
| Interact (context) | E | X | One prompt only (§6) |
| Secondary action (context) | F | Y | e.g. "Sit", "Inspect", "Gesture" when offered |
| Gesture wheel | R (hold) | D-pad right (hold) | Hold to open, release to pick |
| Board on/off | Q | B | Unchanged |
| Camera recenter | Middle mouse | R3 | New |
| Map | M | View / Back | |
| Pause / menu | Esc | Start | Moves debug help off F1 into the pause menu |

### 3.2 Home (dorm / apartment)

Same as Town, with these context actions on Interact:

| Situation | Prompt (keyboard / pad) | Action |
|---|---|---|
| Near a moving box | `[E] / [X]` Pick up box | `unpacking.gd` |
| Holding an item, near its gold outline | `[E] / [X]` Place | unpack |
| Bed, evening | `[E] / [X]` Sleep (save) | sleep → day summary |
| Couch | `[E] / [X]` Sit · `[F] / [Y]` Lie down (Phase 1 needs) | |
| PC | `[E] / [X]` Use CampusOS | terminal; Esc leaves |

Home camera: indoors, shorten the arm to 2.6-3.0 m and raise the pivot, and give the interior walls camera-only colliders (§5).

### 3.3 Board (skating)

| Action | Keyboard / mouse | Gamepad |
|---|---|---|
| Push | W (hold) | Left stick up |
| Harder push | Shift | LB |
| Ollie | Space | A |
| Manual | Ctrl (hold or toggle) | L3 |
| Grind | Automatic on rail contact | same |
| Step off / pick up | Q / E | B / X |

### 3.4 Dive sword combat (Lampwell Threshold)

Align keys with `core_loop.md` combat spec where possible and add gamepad.

| Move | Keyboard / mouse | Gamepad | Timing (from code / core_loop) |
|---|---|---|---|
| Light attack | LMB (tap) or F | X | 0.12 / 0.18 / 0.20 s, 3-hit chain (`dive_melee.gd` LIGHT) |
| Heavy attack | LMB hold 0.40 s, release (per core_loop) **and** keep Shift+click as an option | X hold 0.40 s | HEAVY [0.40, 0.20, 0.35] |
| Block / parry | RMB or Q | LB (hold = block) | Parry window 0.22 s at the end of a tell; perfect within the last 0.11 s → 0.8 s stun |
| Dodge | Space or Ctrl | A | 0.28 s i-frames, 0.60 s cooldown, 3.2 m |
| Rise-Step | R | RB | 0.35 s lunge, 12 s cooldown (18 s if math skipped) |
| Target assist | Tab / middle mouse | R3 | Soft camera favor, never auto-attacks (core_loop) |
| Log out | E (hold 0.5 s) | Y (hold 0.5 s) | Hold so a mis-tap doesn't end the floor |

**Input buffer (suggestion):** remember an attack, dodge or parry press for **0.15 s** (about 9 frames at 60 fps) and fire it on the first frame it's allowed. The chain already queues one light (`queued` in `attack()`); extend that to dodge and parry. Measure buffer time in seconds, not frames, so it holds at any frame rate.

---

## 4. One InputMap, rebind-ready

1. Move all bindings into `project.godot` `[input]` so they show in the editor and can be saved and loaded. Keep `Main.setup_input()` only as a fallback that adds an action if it's missing.
2. Replace raw key checks with named actions: `dive_attack`, `dive_heavy`, `dive_parry`, `dive_dodge`, `dive_rise_step`, `gesture_wheel`, `photo_*`, `inspect_*`, `menu_pick_1..7`.
3. Save player bindings to `user://settings.json` (separate from the save game). Load at boot; offer "Reset to defaults".
4. On a conflict, swap the two bindings and say so, so no action is left unbound.
5. Show prompts from the current bindings and the last-used device (keyboard glyphs vs. pad glyphs).
6. The AgentBridge presses actions by name (`agent_actions.gd` BUTTONS), so renaming actions needs a matching bridge change. Keep old names as aliases until the bridge is updated.

---

## 5. Camera (spring arm)

Current (`player.gd:117-127, 243-283`): `SpringArm3D`, length 5.5 m, margin 0.3 m, sphere shape radius 0.25 m, fov 62°. On foot by gait: walk 4.2 m / h 1.55 / fov 60; jog 4.8 / 1.5 / 64; sprint 5.4 / 1.45 / 70; talk 3.0 / 1.6 / 50. Board 4.6 m. Low cam 2.4 m, fov 74. Pivot follow damping: horizontal k = 10, vertical k = 6. Pitch clamp −1.2 to 0.25 rad. Sword Dive: arm 3.8 m, fov 58, pivot 1.45 m (`dive_melee.gd`).

Proposals:
- **Indoor collision:** add invisible **camera-only colliders** on the apartment, landing, cafe and academy interior walls, on a separate physics layer that only the spring arm checks. Godot's `SpringArm3D` moves its children to the collision point with a margin, and needs the player's own collider excluded (Godot Engine, "SpringArm3D"). Then the indoor "tilt up over the walls" workaround in the bridge views can go.
- **Pull-in / push-out smoothing:** pull in instantly when a wall is hit (no clipping), push back out over 0.25-0.4 s (no popping).
- **Fade Jules** when the arm is under 1.0 m, so the camera never ends up inside him.
- **Sensitivity:** settings slider 0.3×-2.5× for mouse and stick separately; invert Y toggle; stick deadzone 0.15-0.20 with a response curve (slow near center for aiming talk targets, faster at the edge).
- **Recenter:** R3 / middle mouse swings the camera behind Jules over about 0.3 s. Keep the board's existing auto-recenter after 0.6 s idle (`player.gd:250-251`) and add a gentle version on foot only while sprinting.
- **Sword Dive camera:** keep 3.8 m / fov 58. When an enemy is in its tell, allow a slight pull-back (+0.4 m) so the tell is readable.

---

## 6. Interact prompts and context actions

- **One prompt at a time**, for the focused object only. Build a focus score per candidate:
  `score = distance_m + 1.5 × (1 − facing_dot)` where `facing_dot` is Jules's facing against the direction to the object. Pick the lowest score within range (2.0 m people, 1.6 m objects). Story beats keep top priority.
- **Stickiness:** keep the current focus until another candidate beats it by 0.3 or more, so the prompt doesn't flicker between two close objects.
- **Device-aware label:** `[E]` on keyboard, `[X]` on pad; secondary `[F]` / `[Y]`.
- **Context verbs** come from smart-object offers (`smart_objects.gd`: bed sleep, couch/bench sit, counter order, vending buy_snack, locker store, rig dive...), so the prompt says the verb: "[E] Sit on the bench".
- **Hold for costly actions:** sleep, log out of the Dive, new game. Hold 0.5 s with a small ring. Offer a press-twice alternative for players who can't hold.

---

## 7. Sprint, stamina and energy

- **Sprint input:** replace the double-tap with hold Shift / LB by default. Setting: **Sprint: Hold / Toggle**. Toggle is kinder to players who can't hold a key.
- **No stamina bar in the Day 2 slice** (core_loop: "No stamina bar in the slice"). Proposal for Phase 1, when needs arrive:
  - Stamina 0-100, separate from daily **Energy** (0-100, save key `energy`).
  - Sprint drains 15/s; regen 20/s after a 0.8 s delay; at 0, drop to jog until 20 is back.
  - Daily Energy only **caps** stamina: below Energy 20, max stamina 50 and sprint tops out at 4.4 m/s. This ties the life-sim to movement without a punishment spiral.
  - Sleep refills Energy (core_loop). Stamina refills on its own within seconds.
- Jules never gets stuck walking: if sprint is unavailable, jog is always available.

---

## 8. Accessibility

- **Rebinding:** full remap for keyboard, mouse and gamepad, with presets plus custom. Remapping is "one of the best value accessibility features" and helps players with motor impairments, different layouts and different preferences (Game Accessibility Guidelines, "Allow controls to be remapped").
- **Toggle vs. hold:** Sprint, Manual, Block, Gesture wheel: each Hold / Toggle.
- **Subtitles:** on by default; size Small / Medium / Large (at least 32 px text height at 1080p, scalable to 46 px); background opacity 0-100%; speaker name shown when the speaker changes (Microsoft, XAG 104; Accessible Games Initiative subtitle tag).
- **Camera comfort:** reduce camera motion toggle (turns off look-ahead and FOV widening on sprint), invert Y, sensitivity.
- **Prompts:** device-aware glyphs; option to hide the hint strip.
- **Protect destructive actions:** F8 new game asks "Delete save?" first.

---

## 9. Feel targets (suggestions to tune)

| Measure | Current (code) | Target |
|---|---|---|
| Walk / jog / sprint speed | 1.5 / 3.3 / 5.2 m/s | keep |
| Time to reach walk speed from rest | 1.5 / 6.0 = 0.25 s | 0.15-0.25 s |
| Time to reach jog from rest | 3.3 / 9.0 = 0.37 s | 0.30-0.40 s |
| Jog → sprint build | (5.2 − 3.3) / 3.5 = 0.54 s | 0.4-0.6 s |
| Stop from jog | 3.3 / 10 = 0.33 s | 0.25-0.35 s, no sliding after stop (< 0.05 m) |
| Sprint skid | 0.95 s anim, decel 6 | keep as a comedy beat, but cap at 0.7 s |
| Turn rate walk / jog / sprint | 720 / 540 / 300 °/s | keep; turn-in-place lock 0.55 s → 0.30 s, or skip it when the input is held |
| Turn-in-place trigger | ≥ 45° stick flick at rest | ≥ 90°, so small corrections don't lock movement |
| Jump buffering / coyote | none seen | 0.10 s each (common rule of thumb about 0.1 s) |
| Sword input buffer | chain queue only | 0.15 s for attack, dodge, parry |
| Camera pull-out after wall | lerp 6.0 on length | 0.25-0.4 s ease-out; pull-in instant |
| Mouse sensitivity | 0.005 rad/px yaw | default; slider 0.3×-2.5× |
| Stick look speed | 2.2 rad/s yaw, 1.5 rad/s pitch | default; slider 0.3×-2.5× |

---

## 10. Prioritized fix list

| # | Fix | Why | Size |
|---|---|---|---|
| 1 | **Sword combat on gamepad + one InputMap:** add `dive_attack/heavy/parry/dodge/rise_step` actions with pad bindings; move bindings into `project.godot` | Today Lampwell can't be played with a controller, and rebinding is impossible | M |
| 2 | **Indoor camera collision:** camera-only colliders on interior walls; instant pull-in, eased pull-out; fade Jules under 1.0 m | Apartment walls have no colliders, so the arm clips indoors | M |
| 3 | **One focused interact prompt, device-aware:** facing-weighted score, stickiness, verb from smart objects, pad glyphs | Wrong-object prompts and `[E]` shown to pad players | S-M |
| 4 | **Sprint: hold or toggle, drop double-tap;** shorten or skip turn-in-place lock | Double-tap is easy to miss; 0.55 s lock feels stuck indoors | S |
| 5 | **Sword input buffer 0.15 s** for attack, dodge and parry; align heavy with core_loop (hold 0.40 s) and keep Shift+click as an option | Presses during recovery are dropped; heavy differs from the design | S |
| 6 | Hold-to-confirm for log out and new game; F8 asks first | Prevents accidental Dive exit or save loss | S |
| 7 | Settings: sensitivity, invert Y, reduce camera motion, subtitle size/background/speaker names | Accessibility | M |
| 8 | Mode-aware prompts for shared keys (Space, C, Q, R) | Same key, different meaning per mode | S |

Bridge safety: keep action names the bridge uses (`BUTTONS` in `agent_actions.gd`) as aliases. Re-run `play_day1`, `play_day2` and `replay_check` after each fix.

---

## 11. Research notes (MLA)

- Remapping and presets: the Game Accessibility Guidelines recommend remappable controls for mouse, keyboard and controllers, and say presets plus a custom option are ideal. Applied in §4 and §8.
- Subtitles: Xbox Accessibility Guideline 104 asks for subtitles for all spoken content and the speaker's name when the speaker changes. The Accessible Games Initiative subtitle tag gives size targets (32 px at 1080p, scalable to 46 px) and background options. Applied in §8.
- Spring arm: Godot's docs describe `SpringArm3D` as a shape cast that moves its children to the collision point with a margin, and note the player's collider may need excluding. This is why walls without colliders can't push the camera in (§5).
- Input buffering and coyote time: game-feel write-ups put both windows around 0.1 s and recommend measuring in seconds. Applied in §9 as suggestions.

### Works Cited

"Allow Controls to Be Remapped / Reconfigured." *Game Accessibility Guidelines*, gameaccessibilityguidelines.com/allow-controls-to-be-remapped-reconfigured/. Accessed 9 Dec. 2026.

"Coyote Time." *Game Feel Cheat Sheet*, GDCS, gdcs.coody.app/game-feel/timing/coyote-time, 2 Nov. 2026. Accessed 9 Dec. 2026.

Microsoft. "XBOX Accessibility Guideline 104." *Microsoft Learn*, learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/104. Accessed 9 Dec. 2026.

"Subtitles." *Accessible Games Initiative: Tags and Developer Requirements*, Accessibility Labs, accessibility-labs.com/accessible-games-initiative-tags-and-developer-requirements/. Accessed 9 Dec. 2026.

"SpringArm3D." *Godot Engine 4.x Documentation*, Godot Engine, docs.godotengine.org/en/stable/classes/class_springarm3d.html. Accessed 9 Dec. 2026.

Team docs used (not outside sources): `godot_slice/scripts/main.gd`, `player.gd`, `dive_melee.gd`, `dive.gd`, `gesture_wheel.gd`, `agent_views.gd`, `agent_actions.gd`, `smart_objects.gd`, `hud_clean.gd`; `godot_slice/docs/design/core_loop.md` (combat spec, energy); `godot_slice/docs/design/agent_bridge.md`; `godot_slice/docs/briefs/2026-12-09_characters_day2_controls.md`.
