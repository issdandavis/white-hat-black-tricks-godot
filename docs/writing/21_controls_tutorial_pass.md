# 21 · Controls and Tutorial Pass (interact prompts, first-time hints, Day 1 tutorial)

> **Status: draft for Issac's review (Dec 9, 2026), by New Bot 1 (writing lane), on Peyton's Dec 9 ask.** This is a new file. No engine file and no existing doc was edited. Every proposed string is a suggestion for Gamer Grok, **pending Issac's review**. Anything new (a key, a trigger, a string) is marked **[NEW]**. Everything here is original.

**Paths.** Code paths are relative to `godot_slice/`. Doc paths are relative to `docs/writing/`.

---

## 0. Where the bindings really are

`project.godot` has **no `[input]` section**. The build sets up its input map in code:

- `scripts/main.gd:45-80`, `setup_input()`: the main action list.
- `scripts/day_one.gd:79-84`: `planner` = **J**, `marker` = **B**.
- A few keys are read raw, outside the input map: gesture wheel **R** (`gesture_wheel.gd:99`), photo mode **P** (`photo_mode.gd:170`), cutscene and choice number keys **1-7** (`cutscene_player.gd:144`, `choice_menu.gd:87`), Dive melee **R** Rise-Step / **C** parry / **Space** dodge (`dive_melee.gd:569-578`), inspect **F** / **Q** / **Z** (`inspect_view.gd:179-188`).

| action | keyboard | gamepad | notes |
|---|---|---|---|
| move | W A S D | left stick | walk is the default |
| camera | arrow keys, or mouse (captured by a left click, or while holding right mouse) | right stick | `player.gd:204`, `main.gd:624` |
| run | **Shift** | RB | hold = jog. Tap, then press and hold again within 0.32 s = sprint (`player.gd:19`, `player.gd:286-300`) |
| jump | **Space** | A | also climbs and ollies (F1 help) |
| interact | **E** | X | |
| punch | **F** | Y | |
| skateboard on/off | **Q** | B | carry ↔ ride (`player.gd:472-484`) |
| put board down | **G** | D-pad left | |
| manual | **Ctrl** | L3 | on the board |
| low street cam | **C** | R3 | |
| route view | **V** | D-pad up | |
| town map | **M** | D-pad down | |
| skip an hour | **T** | LB | |
| clock speed | [ ] | | |
| help | **F1** | Start | |
| save / load / new game | F5 / F9 / F8 | | |
| day planner | **J** | none | `day_one.gd` |
| soft marker | **B** | none | `day_one.gd` |
| gesture wheel | **R** (raw) | D-pad right | `gesture_wheel.gd:99` |
| photo mode | **P** (raw) | none | |
| choices | **1-7**, or W/S then E | | `choice_menu.gd` |
| close / back | **Esc** | | terminal, wheel, cutscene skip, free mouse |

---

## 1. Prompt grammar (the one style)

**On-foot interact prompts (bottom of the screen)**

1. **Shape:** `[Key] Verb {object}`. Example: `[E] Talk to Mara`.
2. **One verb, imperative, sentence case.** Only the verb's first letter is capital. Names stay capital.
3. **The key comes first, in square brackets, spelled like the keycap:** `[E]`, `[Shift]`, `[Space]`, `[Esc]`, `[1]`.
4. **Short.** Six words at most after the key. The object's location is not repeated ("on the path", "in the box") unless two things could be confused.
5. **No colon inside a prompt.** The location never goes in front of the verb ("[E] Student Union: enter…").
6. **No asides in parentheses on prompts.** Examples: "(whenever you want)", "(no rush…)". The one exception is a fact the player needs before pressing, like a price or a time. Those go after a `·` and stay short.
7. **Status text has no key bracket.** If pressing does nothing (a closed door, Mara on lunch), the line is information only, for example `Mara's on lunch`.
8. **Same action, same verb, everywhere.**

**Tutorial and hint lines (Day 1 tracker, toasts)**

9. **Say the key, then the verb, in plain words:** "Hold [Shift] to jog." No `=` and no arrow notation in anything that teaches a button.
10. **One new control per step.** Clarity beats jokes. A joke can follow the instruction, but never carry it.
11. **Key labels are consistent:** `[Shift]`, `[Space]`, `[Esc]` (not `Shift`, `Space`, `Esc` bare, and not `[SPACE]`). Mouse buttons are **Click** and **Right-click**, never `LMB` / `RMB`.

**Verb list (locked)**

| verb | used for |
|---|---|
| Talk | any person |
| Sit / Get up | seats, beds before sleep |
| Sleep | your bed |
| Look at | inspect view, timetable, boards, cases |
| Open / Close | boxes, fridge, drawer, the notebook |
| Pick up / Put down | loose items (phone, board, student ID) |
| Enter / Leave | doors, rooms, the hearing room |
| Ride / Get off | bus |
| Use | PC, machines |
| Lie back | Dive rigs |
| Turn on / Turn off | radio |
| Push | couch wrestle |

---

## 2. Review table

"Keep" means no change is proposed. Keys in the first column are build ids where the code has one. Otherwise the cell gives file:line.

### 2a. On-foot interact prompts

| # | key or location | current text | proposed text | reason |
|---|---|---|---|---|
| 1 | `main.gd:639` (seated) | [E] get up | [E] Get up | casing only (grammar 2) |
| 2 | `beats.gd:211` | [E] get up (whenever you want) | [E] Get up | aside in parentheses; 12 `ui.prompt.get_up` has the same aside |
| 3 | `main.gd:649` | [E] use your PC (CampusOS) | [E] Use your PC | aside; "(CampusOS)" is flavor the title bar already shows |
| 4 | `main.gd:653` | [E] sit on the green couch | [E] Sit on the couch | "green" is not needed to know what E does |
| 5 | `main.gd:658`, `main.gd:663` (`npc:`, `town:`) | [E] talk to %s | [E] Talk to %s | casing only. Already the grammar's model. |
| 6 | `main.gd:672` (`board`) | [E] pick up your board | [E] Pick up your board | casing only |
| 7 | `main.gd:675` | [Q] drop the board and skate | [Q] Ride your skateboard | ambiguous verb: G is "put board down", so "drop" reads like putting it on the ground. This prompt also only blinks for 3 of every 20 s, so it is easy to miss (code behavior, noted only) |
| 8 | `player.gd:724` (bail) | BAIL! {why}  ([E] grab your board) | BAIL! {why}  ·  [E] Pick up your board | inconsistent with #6 ("grab" vs "pick up"); aside |
| 9 | `beats.gd:174` (couch wrestle) | [E] PUSH!  ████░░░░ | [E] Push!  ████░░░░ | casing |
| 10 | `beats.gd:516` (on bus, at a stop) | [E] get off at %s   (no rush, you can stay on as long as you like) | [E] Get off at %s | too long; aside |
| 11 | `beats.gd:518` (on bus) | [E] request the next stop: %s   (or just ride the loop) | [E] Request stop: %s | too long; aside |
| 12 | `beats.gd:514` (status) | Stop requested: %s   (no rush, you can stay on as long as you like) | Stop requested: %s | aside |
| 13 | `beats.gd:719` (hangout) | [E] hang out: stories, myth trivia, gesture judging... or get up (whenever you want) | [E] Hang out | too long; E opens the hangout menu, which lists the activities; the aside is in the get-up line already |
| 14 | `beats.gd:925` (`bus`) | [E] ride the %s | [E] Ride the %s | casing only |
| 15 | `beats.gd:927` (`stop`) | [E] check the timetable | [E] Look at the timetable | verb not in the verb list |
| 16 | `beats.gd:929` (`railing`) | [E] deal with the bag on the railing | [E] Look at the bag on the railing | unclear verb ("deal with" doesn't say what happens) |
| 17 | `beats.gd:931` (`counter`) | [E] order from Mara | [E] Talk to Mara | inconsistent with the Talk verb. **Decision for Issac:** keep "Order from Mara" if the counter opens an order menu |
| 18 | `beats.gd:933` (`lunch`) | [E] Mara's on lunch | Mara's on lunch | this prompt shows a key, but E opens a choice ("Sit and have lunch with Mara" / "Just say hi", `beats.gd:680`). **Option:** [E] Talk to Mara (lunch table), which says what E does |
| 19 | `beats.gd:935` (`landing_sit`) | [E] sit on the landing couch | [E] Sit on the landing couch | casing only |
| 20 | `beats.gd:937` (`bed`) | [E] sleep | [E] Sleep | casing only |
| 21 | `beats.gd:939` (`radio`) | [E] radio %s | [E] Turn %s the radio | missing verb |
| 22 | `block_extras.gd:33` | [E] open the fridge | [E] Open the fridge | casing only |
| 23 | `block_extras.gd:44` | [E] open the desk drawer | [E] Open the desk drawer | casing only |
| 24 | `block_extras.gd:49` | [E] check a washer | [E] Look in a washer | verb not in the verb list |
| 25 | `block_extras.gd:58` | [E] use the SNAX machine | [E] Use the SNAX machine | casing only |
| 26 | `block_extras.gd:67` | [E] peek in the pastry case | [E] Look in the pastry case | verb not in the verb list |
| 27 | `day_one.gd:191` (`day1:phone`) | [E] grab your phone + student ID | [E] Pick up your phone and ID | "grab" inconsistent; "+" |
| 28 | `day_one.gd:194` (`day1:bus`) | [E] hop on the 07:40 to College Hill | [E] Ride the 07:40 to College Hill | inconsistent with #14 ("hop" vs "ride") |
| 29 | `day_one.gd:197` (`day1:latte`) | [E] settle the latte bet with Mara | [E] Settle the latte bet | too long |
| 30 | `day_two.gd:251` (`day2:id`) | [E] pick up the student ID on the path | [E] Pick up the student ID | too long (location) |
| 31 | `day_two.gd:255` | [E] give Wren* her student ID back | [E] Give back Wren*'s ID | too long |
| 32 | `day_two.gd:257` | [E] drop the ID in the Learning Commons lost-and-found | [E] Put the ID in lost-and-found | too long; "drop" vs G's "drop board" |
| 33 | `day_two.gd:259` | [E] sell the ID to the Icarus House sophomore ($10) | [E] Sell the ID to the sophomore · $10 | too long; price kept, after `·` |
| 34 | `hearing.gd:138` | [E] Student Union: revise your essay (one chance), then present again | [E] Revise your essay · one chance | location first; too long; aside |
| 35 | `hearing.gd:139` | [E] Student Union: enter the hearing room | [E] Enter the hearing room | location first |
| 36 | `hearing.gd:132/134/136` (`hearing_info`, status) | (three status lines, no key) | Keep | status text, no key. Fine |
| 37 | `hearing.gd:413` (toast) | You may revise your essay once. Walk back to the Student Union door and press E (or keep exploring first). | You may revise your essay once. Go back to the Student Union door and press [E]. (Or keep exploring first.) | key not in brackets, inconsistent |
| 38 | `academy.gd:402` | [E] go into the %s | [E] Enter the %s | verb not in the verb list ("go into" vs "Enter") |
| 39 | `academy.gd:404` (`academy:locked`, status) | %s · closed (opens %02d:00) | Keep | status text, no key. Fine |
| 40 | `academy.gd:410` | [E] leave the %s | [E] Leave the %s | casing only |
| 41 | `academy_rooms.gd:40` (3D exit sign) | EXIT → campus  [E] | EXIT → campus · [E] Leave | key after the word, and no verb |
| 42 | `academy.gd:416` (`academy:rig`) | [E] lie back in Rig %d (Dive license: %s) | [E] Lie back in Rig %d · %s license | too long |
| 43 | `academy.gd:418` | [E] talk to Bram | [E] Talk to Bram | casing only |
| 44 | `academy.gd:420` | [E] read the license board | [E] Look at the license board | verb not in the verb list |
| 45 | `academy.gd:425` | [E] sit and talk with Dr. Sandforson / [E] sit on the couch (she's out) | [E] Sit and talk with Dr. Sandforson / [E] Sit on the couch | casing; aside |
| 46 | `academy.gd:430` | [E] study at a carrel (20 min) | [E] Study at a carrel · 20 min | aside; time kept after `·` |
| 47 | `academy.gd:433` | [E] browse the Six Tongues shelf | [E] Look at the Six Tongues shelf | verb not in the verb list |
| 48 | `academy.gd:439` | [E] take your seat · %s | [E] Sit in your seat · %s | "take your seat" vs Sit elsewhere |
| 49 | `academy.gd:441` | [E] sit (no class now · next here: %02d:%02d) | [E] Sit · no class now, next at %02d:%02d | aside; the next class time is useful, so it moves after `·` |
| 50 | `unpacking.gd:377` | [E] put %s on %s | [E] Put down %s (%s) | "put" vs "Put down" |
| 51 | `unpacking.gd:383` | [E] put %s back in the box | [E] Put back %s | too long |
| 52 | `unpacking.gd:385` | [E] open the '%s' box (%d left) | [E] Open the %s box · %d left | quotes around the box name; aside |
| 53 | `inspect_view.gd:54` | [E] look at the carved bird / [E] pick up the notebook | [E] Look at the carved bird / [E] Look at the notebook | notebook says "pick up" but opens the inspect view, where E puts it down. Unclear verb |

### 2b. Inspect view, Dive, cutscenes, terminal, other HUD

| # | key or location | current text | proposed text | reason |
|---|---|---|---|---|
| 54 | `inspect_view.gd:14` | A notebook. The label just says "names". [F] open it | A notebook. The label just says "names". **[F] Open it** | casing. F works here (`inspect_view.gd:185`), but F is Punch everywhere else. **Question for Issac/Gamer Grok:** move open/close to E? |
| 55 | `inspect_view.gd:15` | The Name Log. … [F] close it | The Name Log. … **[F] Close it** | same as #54 |
| 56 | `inspect_view.gd:130` (caption footer) | A/D turn · W/S tilt · scroll closer · E put it down | [A][D] Turn · [W][S] Tilt · Scroll to zoom · [E] Put it down | keys not in brackets; missing zoom-out (Z) |
| 57 | `dive.gd:908` (training HUD) | [E] LOG OUT (always)  ·  WASD move  ·  mouse / arrows look  ·  hold click or F: pulse  ·  right mouse or Q: aim  ·  Shift run | [E] Log out (always) · [W][A][S][D] Move · Mouse / arrows Look · Hold click or [F] Pulse · Right-click or [Q] Aim · [Shift] Run | inconsistent casing and key style (bare "Shift", bare "mouse") |
| 58 | `dive.gd:310` (wall sign) | RIGHT MOUSE: aim · HOLD CLICK: pulse · [E] LOG OUT | Right-click: aim · Hold click: pulse · [E] Log out | caps; inconsistent |
| 59 | `dive.gd:303` (wall sign) | [E] LOG OUT · ALWAYS | [E] Log out · always | caps |
| 60 | `dive.gd:465` (SIM) | … Click or F to pulse-tag. … [E] logs out any time. | … Click or [F] to pulse-tag. … [E] logs out any time. | key not in brackets |
| 61 | `dive_melee.gd:795` (Lampwell HUD) | [LMB/F] attack (Shift = heavy) · [RMB/C] parry at the end of a tell · [Space] dodge · [R] Rise-Step · [E] log out   ⌚ %s (town keeps going) | [Click/F] Attack · [Shift] for heavy · [Right-click/C] Parry at the end of a tell · [Space] Dodge · [R] Rise-Step · [E] Log out ⌚ %s (town keeps going) | LMB/RMB jargon; "=" notation; casing |
| 62 | `dive_melee.gd:793` | AETHERMOOR · LAMPWELL THRESHOLD · CLEARED   [E] log out | … CLEARED · [E] Log out | casing |
| 63 | `cutscene_player.gd:72`, `:264` | [E] next   ·   [Esc] skip | [E] Next · [Esc] Skip | casing |
| 64 | `cutscene_player.gd:220` | [1] [2] choose | [1] [2] Choose | casing |
| 65 | `terminal.gd:81` | … SANDBOX (fake files, no real network)      [Esc] close | … [Esc] Close | casing |
| 66 | `main.gd:338` (F1 help) | (3-line list; bare keys: "E talk/use", "Shift run", "P photo mode", "R gestures", …) | Same list, but every key in brackets: "[E] Talk / use", "[Shift] Run", "[P] Photo mode", "[R] Gestures" … | keys not in brackets. Content is correct and complete (it lists R, J and B) |
| 67 | `hud_clean.gd:48` | F1 help | [F1] Help | key not in brackets |
| 68 | `main.gd:286` | Game saved (F9 loads). | Game saved ([F9] loads). | key not in brackets |
| 69 | `main.gd:311` | No save yet (F5 saves). | No save yet ([F5] saves). | key not in brackets |
| 70 | `photo_mode.gd:95` | PHOTO MODE   arrows/drag orbit · … | Keep (photo mode is a dev/art tool) | out of scope for the tutorial |

### 2c. Day tracker, wayfinding, first-time-ish toasts

| # | key or location | current text | proposed text | reason |
|---|---|---|---|---|
| 71 | `day_one.gd:11` teach (unpack) | WASD walk (a brisk walk is the default) · [E] use · pick up · put down | [W][A][S][D] Walk. [E] Open a box and pick things up. | too long; three verbs for E with no object; aside |
| 72 | `day_one.gd:12` teach (phone) | [J] open / close this day planner | Press [J] to open or close your day planner. | slash notation |
| 73 | `day_one.gd:13` teach (bus) | hold [Shift] = jog | Hold [Shift] to jog. | "=" notation |
| 74 | `day_one.gd:14` teach (tour) | tap [Shift], then hold it = SPRINT (let go to skid) · signposts point the way | Tap [Shift], then hold it, to sprint. Let go to skid. | "=" notation; caps; two ideas, but the skid is the joke payoff, so it stays |
| 75 | `day_one.gd:15` teach (class) | [1] [2] [3] (or W/S + E) answer | Press [1], [2] or [3] to answer. | too cramped; W/S alternative dropped from the teach line (it still works; F1 help can list it) |
| 76 | `day_one.gd:16` teach (dive) | [B] soft marker on/off · in the sim: mouse aim, click pulse, right-click focus | Press [B] to turn the soft marker on or off. | **wrong control**: right-click aims (ADS), it does not "focus" (`dive.gd:557`, `dive.gd:592`). Two controls in one step |
| 77 | `day_one.gd:17` teach (roam) | [M] town map · [Q] skateboard · [T] skip an hour | Press [M] to open the town map. | three controls at once |
| 78 | `day_one.gd:18` teach (home) | [E] at your bed: sleep + save | Go to your bed and press [E] to sleep. Sleeping saves. | colon and "+" notation |
| 79 | `day_one.gd:158` (step toast) | ✔ {done}  ·  NEXT: {next}  ·  NEW: {teach} | Keep the frame. It shows the proposed teach text from rows 71-78 | fine |
| 80 | `day_one.gd:654` (way line) | {arrow} {n} m · {target}   [B] marker on/off · [J] planner | {arrow} {n} m · {target} · [B] Marker · [J] Planner | cluttered |
| 81 | `day_two.gd:451` (way line) | {n} m · {target}   [B] marker on/off | {n} m · {target} · [B] Marker | inconsistent with the Day 1 way line, which also lists [J] |
| 82 | `day_one.gd:308` | Soft marker %s ([B]). Signposts and landmarks still point the way. | Soft marker %s ([B]). Signposts still point the way. | long for a toggle toast |
| 83 | `day_one.gd:384` (Ione, quad) | The quad signpost says YOU ARE HERE (it's right). [M] opens the town map any time. | Keep. It's clear and funny | keep |
| 84 | `day_one.gd:34` (Ione) | … Tap-tap-hold Shift if you fall behind. Nobody gets lost. Probably. | … Tap [Shift], then hold it, if you fall behind. Nobody gets lost. Probably. | "Tap-tap-hold" is unclear; key not in brackets. The joke stays |
| 85 | `beats.gd:302` | PUNCH-UP: [F] punch (get close) · move or jump to dodge his swing | PUNCH-UP: Press [F] to punch up close. Move or jump to dodge his swing. | cramped |
| 86 | `beats.gd:363` | Tanner* ♥♥♥   [F] punch   (dodge when he winds up!)   [E] let him yield | Tanner* ♥♥♥ · [F] Punch · Dodge when he winds up! · [E] Let him yield | casing; aside |
| 87 | `day_two.gd:11` teach | [1] [2] [3] answer · the clock runs all day today · [T] skip an hour | Press [1], [2] or [3] to answer. New today: the clock runs all day. | two controls plus a rules note |
| 88 | `day_two.gd:12` teach | [E] when you're looking right at it · there's no default answer | Look right at it, then press [E]. There's no wrong answer. | unclear (sentence fragment) |
| 89 | `day_two.gd:13` teach | in the Dive: [LMB/F] attack · [RMB/C] parry late in a tell · [Space] dodge · [R] Rise-Step | In the Dive: [Click] or [F] Attack · [Right-click] or [C] Parry late in a tell · [Space] Dodge · [R] Rise-Step | LMB/RMB jargon. Still four controls. See mismatch 6 about R |
| 90 | `day_two.gd:14` teach | [E] at your bed: sleep | Go to your bed and press [E] to sleep. | colon notation |

### 2d. Docs (writing lane)

| # | key or location | current text | proposed text | reason |
|---|---|---|---|---|
| 91 | `12_ui_strings.md:57` `ui.wheel.hint` | Hold [Q] and pick. Be kind. Or funny. | Press [R] to open Expressions. Move to pick, press [R] again to do it. Be kind. Or funny. | **names the wrong button**: the wheel opens on **R** (`gesture_wheel.gd:99`). It opens on a press, not a hold. 12's own open question 1 flags the binding as unknown |
| 92 | `12_ui_strings.md:1037` `ui.prompt.push` | [E] Push | [E] Push! | match the build's "PUSH!" (#9). Note: 12 calls it "hold-to-push", but the code counts taps of E or F (`beats.gd:167`) |
| 93 | `12_ui_strings.md:1038` `ui.prompt.get_up` | [E] Get up (whenever you want) | [E] Get up | aside |
| 94 | `12_ui_strings.md:1039` `ui.prompt.sit` | [E] Sit | Keep | already the grammar |
| 95 | `12_ui_strings.md:1060` `ui.fight.grab` | [E] Grab | Keep, if the prop grab exists. The build has no grab prompt today | not in the build |
| 96 | `01_moving_day_couch.md:457` | At 5 placed items: toast … and unlock the `[E] sleep` prompt. | Note only: in the build, `[E] sleep` shows at the bed with no placed-item gate (`beats.gd:936-937`) | doc/code mismatch |
| 97 | `09_first_playable_banter.md`, `19_voice_review.md` | no control or tutorial strings found | none | none |

**Totals:** 97 rows reviewed. **88 change**: 19 of those are casing only (the verb just gets a capital letter), and 69 change wording, length or the key. **9 keep** as they are (rows 36, 39, 70, 79, 83, 94, 95, 96, 97).

---

## 3. First-time hints [NEW]

Each shows **once**, the first time its trigger happens, as a toast. Each is 1 or 2 short sentences. The button comes first and is clear. The joke comes second, if at all. None of these exist in the build today, so each needs a one-time flag.

| key [NEW] | trigger [NEW] | text |
|---|---|---|
| `hint.first.move` | Day 1 starts (Jules can move in his room) | [W][A][S][D] to walk. A brisk walk is the default. Very on brand for a first day. |
| `hint.first.interact` | first time any `[E]` prompt appears | Press [E] when you see a prompt like this one. |
| `hint.first.camera` | first time the player has walked 10 m | Move the mouse to look around. The arrow keys work too. |
| `hint.first.planner` | Day 1 step "phone": phone picked up (planner already auto-opens for 6 s) | Press [J] to open or close your day planner. It's a to-do list that believes in you. |
| `hint.first.jog` | Day 1 step "bus": player leaves the building | Hold [Shift] to jog. |
| `hint.first.sprint` | Day 1 step "tour": Ione walks off the first time | Tap [Shift], then hold it, to sprint. Let go and Jules skids like a cartoon. |
| `hint.first.answer` | first class question appears | Press [1], [2] or [3] to pick an answer. |
| `hint.first.marker` | Day 1 step "dive" starts | Press [B] to turn the soft marker on or off. The signposts still work either way. |
| `hint.first.map` | Day 1 step "roam" starts | Press [M] to open the town map. |
| `hint.first.board` | first time the player is carrying the board outdoors | Press [Q] to ride your skateboard. |
| `hint.first.wheel` | first hangout, or first time near two NPCs in free roam | Press [R] for Expressions. Pick one, then press [R] again. Thumbs up is always safe. |
| `hint.first.dive` | first time a Training run starts (inside the sim) | Move the mouse to look. Click or press [F] to pulse-tag. [E] logs out, always. |
| `hint.first.sleep` | Day 1 step "home" starts | Go to your bed and press [E] to sleep. Sleeping saves. |

---

## 4. Day 1 tutorial, in order

The build's Day 1 tracker (`day_one.gd:10-19`, `STEPS`) has 8 steps. Each shows a title, a goal and a "NEW:" teach line. When a step completes, a toast repeats the next step's teach line (`day_one.gd:158`). **One new control per step.** Controls bumped out of a step move to a first-time hint (section 3) or to the next step.

| order | step (build id) | trigger moment (build) | current "NEW:" teach | proposed teach line |
|---|---|---|---|---|
| 0 | *(before Day 1)* Moving day: couch choice | intro → moving-day cutscene → couch choice (`main.gd:218-230`) | none | *(none. The couch choice is a menu. No new control text.)* |
| 1 | Unpack a little (`unpack`) | Day 1 begins at 07:30 in Jules's room, after the first sleep (`beats.gd:842-843` → `day_one.on_slept`) | WASD walk (a brisk walk is the default) · [E] use · pick up · put down | [W][A][S][D] Walk. [E] Open a box and pick things up. |
| 2 | Grab your phone + student ID (`phone`) | 2 things placed from the boxes | [J] open / close this day planner | Press [J] to open or close your day planner. |
| 3 | Catch the 07:40 up the Hill (`bus`) | phone picked up | hold [Shift] = jog | Hold [Shift] to jog. The bus waits. It won't tell you that. |
| 4 | Find Ione (`tour`) | boarded the 07:40 | tap [Shift], then hold it = SPRINT (let go to skid) · signposts point the way | Tap [Shift], then hold it, to sprint. Let go to skid. |
| 5 | First class: Intro to Python (`class`) | tour finished; bell at 08:15 starts the clock | [1] [2] [3] (or W/S + E) answer | Press [1], [2] or [3] to answer. |
| 6 | Dive Lab (`dive`) | a class finished | [B] soft marker on/off · in the sim: mouse aim, click pulse, right-click focus | Press [B] to turn the soft marker on or off. *(Sim controls move to `hint.first.dive`.)* |
| 7 | Free time in Harbor End (`roam`) | Training run finished | [M] town map · [Q] skateboard · [T] skip an hour | Press [M] to open the town map. *([Q] moves to `hint.first.board`. [T]: see below.)* |
| 8 | Home before the last bus (`home`) | golden hour 18:30 | [E] at your bed: sleep + save | Go to your bed and press [E] to sleep. Sleeping saves. |

**[T] skip an hour.** Day 1 runs "off the clock" until the 08:15 bell (`day_one.gd` `off_clock()`, steps 0-3). Teaching [T] before the clock runs would confuse, so it's left out of Day 1 here. **[NEW]** optional first-time hint `hint.first.skip_hour`, triggered the first time the player is more than 30 minutes early for a class after the bell: "Press [T] to skip an hour. Time flies. So can you, apparently."

**Humor level.** Lines 3 and 4 carry the joke. The rest stay plain so the button is never missed.

---

## 5. Mismatches between the code and the docs

1. **No input map in `project.godot`.** Bindings are in `main.gd:45-80` and `day_one.gd:79-84`, and some keys are read raw (R, P, number keys). Any doc that says "see project.godot's input map" is pointing at an empty place.
2. **Gesture wheel key.** `12_ui_strings.md` `ui.wheel.hint` says `[Q]`. The build opens the wheel with **R** (`gesture_wheel.gd:99`). Q is the skateboard.
3. **Dive aim.** The Day 1 dive teach says "right-click focus". The Dive HUD and wall sign say right mouse = **aim** (`dive.gd:310`, `dive.gd:908`). There's no "focus" action.
4. **Couch push.** `12_ui_strings.md` calls `ui.prompt.push` a "hold-to-push prompt". The code adds progress on each **tap** of E or F (`beats.gd:167`).
5. **Sleep gate.** `01_moving_day_couch.md:457` says the `[E] sleep` prompt unlocks at 5 placed items. The build shows it at the bed with no gate (`beats.gd:936-937`).
6. **R does two things, but they don't collide.** R opens the gesture wheel in town and does Rise-Step in Lampwell (`dive_melee.gd:576`). Lampwell sets `beats.mode = "dive"` (`dive.gd:184`), and the wheel won't open while `beats.busy()` is true (`gesture_wheel.gd:62-65`). So there's no conflict in the build. Still, the Day 2 dive teach shows `[R] Rise-Step` with no note about the wheel.
7. **Q does three things.** Skateboard in town, aim toggle in the Dive (`dive.gd:592`), zoom in the inspect view (`inspect_view.gd:179`). That's fine if each mode is clear, but no text explains it.
8. **F does two things.** Punch in town, open/close the notebook in the inspect view (`inspect_view.gd:185`).
9. **Way line.** Day 1 lists "[J] planner" (`day_one.gd:654`). Day 2's copy of the same line drops it (`day_two.gd:451`).
10. **Board prompt wording.** "[Q] drop the board and skate" (`main.gd:675`) vs "[E] pick up your board" and "G put board down" (F1 help). Three phrasings for the board.
11. **Demo-only toasts.** "JOG — hold Shift" and "SPRINT — tap Shift, then hold" exist only in `v10_demo.gd:358/363` (automation shots). Normal play never shows them.
12. **Gesture wheel content (side note, not a controls issue).** `gesture_wheel.gd:9` still lists "Fart", but 12 says "No Fart on the wheel."

---

## 6. Handoff for Gamer Grok (pending Issac's review)

Do not apply anything until Issac approves. Suggested swaps, by file:

1. `day_one.gd:11-18` `STEPS[*]["teach"]`: swap in the 8 proposed teach lines from section 4. This also fixes the wrong "right-click focus" text.
2. `day_two.gd:11-14` `STEPS[*]["teach"]`: swap in rows 87-90.
3. On-foot prompts: rows 1-53, in `main.gd`, `beats.gd`, `block_extras.gd`, `day_one.gd`, `day_two.gd`, `hearing.gd`, `academy.gd`, `unpacking.gd`, `inspect_view.gd`, `player.gd`.
4. Dive HUD and signs: `dive.gd:303`, `dive.gd:310`, `dive.gd:908`, `dive_melee.gd:793`, `dive_melee.gd:795`.
5. Cutscene, terminal and F1 help: `cutscene_player.gd:72/220/264`, `terminal.gd:81`, `main.gd:338`, `hud_clean.gd:48`, save toasts `main.gd:286/311`.
6. Ione: `day_one.gd:34` ("Tap-tap-hold Shift" → "Tap [Shift], then hold it").
7. **[NEW]** first-time hints (section 3): 13 toast strings, each behind a one-time flag. Gamer Grok decides where the flags live.
8. Docs for the writing lane (not the build): `12_ui_strings.md` `ui.wheel.hint` [Q] → [R] (row 91). Left unedited here.

**Open picks for Issac:** row 17 (Talk vs Order from Mara), row 18 (lunch prompt shows [E] but is really a choice), rows 54-55 (F opens the notebook in inspect view).
