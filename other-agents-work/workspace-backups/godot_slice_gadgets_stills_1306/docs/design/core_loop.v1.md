# Core loop: White Hat, Black Tricks

**Status:** design plan only. No code, scenes or data were changed when this was written (Sat Dec 5, 2026, afternoon PT). For Peyton to post to Issac, then for the next build after the looks / countryside-speed work.

This is Issac's direction for the whole game, grounded in what `godot_slice` already ships, and scoped into a Day 2 vertical slice.

---

## Standing rules (do not break)

- Tone is fun and Fable-ish, PG, punching up. Jules stays grounded. One quiet beat can sit without a joke on top.
- Use only our own names, characters, art and story. No names, maps, gear, music or plots from Bully, Sword Art Online, or any other game. There is no trapped-in-a-death-game plot. A Dive always has a log-out, and a knockdown is flicker-out (pixel de-res), never death or gore.
- NPCs never follow Jules. The Dive party exists only inside the Dive and vanishes on log-out.
- Exploit content stays fictional and sandboxed. Class scripts that aim for you are cheating, same as the design doc.
- First-years earn full Dives through the license ladder already in `academy.gd`: **TRAINEE** (0) → **CADET** (3 credits) → **FULL DIVER** (6). Day 2 does not lower those thresholds. See [License and the Day 2 Dive](#license-and-the-day-2-dive).
- Look target is **realistic**, in Godot 4.7 Forward+: "like GTA 4 or better." Not toon, not a character outline shader. See [Performance and art](#performance-and-art).

---

## What already exists (the ground this plan stands on)

The daily shape is already half-built. Day 2 should extend it, not replace it.

| Piece | Where it lives now | What it already does |
|---|---|---|
| Clock, quality, lighting | `scripts/day_night.gd` | Fixed clock (`min_per_sec` 2.0; golden hour slows 18:30–21:00). F2 quality: low / medium / high. Already AgX, sky ambient, depth fog, SSAO (medium+). SDFGI, SSIL, SSR and volumetric fog on **full High** (real GPU only). Software Vulkan caps those four even if High is selected. |
| Save | `scripts/game_state.gd` | `user://savegame.json`, **version 2**: clock, day, pos, yaw, `flags`, `money` (starts 20), `essay`, `evidence`, per-NPC `rel` (visits, types, last_shift, boundary, rapport). Tiers: Scripted → Familiar → Adaptive (stub). Qualifying visit: at most one per shift. |
| Day 1 | `scripts/day_one.gd` | Eight beats: unpack, phone + ID, 07:40 bus, Ione's ahead-only tour, first Python class, Training Room taste, free roam (latte, gull, Cedar Ridge), home by the 23:45, sleep saves. Flags: `day1_step`, `day1_done`, `day1_finds`, `has_phone`. Completing Day 1 starts Day 2 at 07:00. |
| Academy | `scripts/academy.gd`, `academy_rooms.gd` | Rooms, doors, credits, license board. Classes (clock-paused, ends on the end time): Intro to Python 08:30–09:20, Code Workshop demo 14:00–14:50, Composition 16:00–16:50. 2 of 3 answers = +1 credit, once per class per day. Also: workshop +1/day, green Python lab +2 once, hearing saved +2 / partial +1. Dive Lab 08:00–23:00. |
| Dives | `scripts/dive.gd` | First-person pulse-tag only. Worlds: Training Room (TRAINEE, 60 s), Pixel Arcade: Neon Joust (CADET), Aethermoor (FULL DIVER, 120 s, Polly, 3-heart HUD), Skyforge Drone Range (CADET, 75 s, ADS, recoil, aim help). Log-out always on [E]. Current time cost is a flat **+15 in-game minutes**, no energy. Arenas sit far from town (`Dive.BASE` at 9000, 0, 9000). Outskirts hide while a Dive runs. |
| Night | `scripts/beats.gd`, `bus_loop.gd` | Last bus dwells 23:42–23:45, gone after. Flags `rode_last_bus`, `missed_last_bus_nights`. Day 1 miss is a warning only (walk home). Sleep at the bed saves and rolls the day. |
| Choices already in flags | `beats.gd`, `hearing.gd` | Couch (`wrestle` / `sit`), latte bet, railing (`punch_up` / `walk_away` / `pile_on`), hearing result, Gus interview. No personality meters yet. |
| People | `npc_roster.gd`, `town_roster.gd`, `addons/agentic_npc/` | Mara, Dot*, Rex*, Theo*, Ione (Day 1), Wren* (first-year; College Hill day), Ines*, Gus*, Bram (Dive Lab), Izack Thorne (lore cameo, not yet a town NPC), campus houses on banners: Hermes, Knights of the Keyboard, Athena, Icarus. Agentic drivers are opt-in (`--agentic-npcs`) for Theo + Ines only, and they are forbidden from following Jules. |
| Movement / gestures | `player.gd`, `hero_model.gd` | Walk 1.5 / jog 3.3 / sprint 5.2, skid, turns, vault, yawn, talk, laugh. `grip_r` / `grip_l` already exist for a bolt and a sword. |
| MATH 98 | `/workspace/college-hacker-game/lessons/math98/game_hooks.md` | Proposal only, not in the slice. Lessons + `clay_train.jsonl`. Guardrail: optional, never a story gate; skip with a small cost. Laurel-leaf practice meter and Recess gag. |

Typical Day 1 path awards **1 credit** (the Python class) and leaves Jules a **TRAINEE**. That is the Day 2 starting point this plan assumes.

---

## Genre

One game, one daily loop, three layers, all our own:

1. **School-town life** in Harbor End / Harbor State (already the spine of Days 1 and the academy).
2. **A choices-shape-you RPG**: two personality meters, small deeds, and people who remember (meters are new; per-NPC `rel` and punching-up already exist and stay).
3. **A full-dive sword world** you log into in the evening, with floors, loot and classmates as a match-scoped party. Pulse-tag worlds stay for practice and arcade nights. Melee is the "real Dive" track.

This is not a grim trapped-in-the-game story. It is a college town where the Dive Lab is a club you earn your way into.

---

## The loop, by time block

The clock already runs the town. The loop is how Jules's day is *aimed*, not a hard lockout. He can skip a block (and miss its reward). Signed-up classes still use the fixed-clock rule: the class ends at its end time, however long the player takes.

| Block | Clock (design target) | What Jules does | What it unlocks or costs |
|---|---|---|---|
| **Morning** | ~07:00–12:00 | Classes are short minigames that teach a **real skill** and unlock a **Dive skill**. Existing Python 08:30 stays. MATH 98 is the new morning class (see below). Optional: Izack's office hours after class. | +1 credit on a pass (2 of 3, same as now). One Dive skill flag for the evening. Small energy cost. |
| **Afternoon** | ~12:00–18:00 | Free roam: friends, errands, cliques and choices. Existing 14:00 workshop and 16:00 composition stay **optional** — useful credits, never required to start the evening Dive. This is where Day 2's student-ID choice lives. | Meters move. Rapport ticks (one per shift). Money, invites, the party flag. |
| **Evening** | ~18:00–22:30 | The Dive, from a Dive Lab rig. Melee floors to climb, loot, a mini-boss per floor. Pulse-tag worlds remain on the same board for practice. Lobby shows a wrist clock with the 23:45. | Time and energy (see below). Going deeper means missing town things and, if you linger, the last bus. |
| **Night** | 22:30–sleep | Last bus at **23:45**, or walk home. Sleep at the bed. **Day summary** (new) plays, then the save rolls to 07:00. | Sleep restores energy. Summary records meter deltas and one tomorrow hook. |

### Time and energy (new, both spendable)

These are the real cost of a long Dive, as Issac asked. They do not game-over you.

- **Time:** replace the flat +15 minutes on melee floors (and, later, on long Dives) with a cost that tracks the floor: **The Saltgate (Floor 1) costs 45 in-game minutes** on log-out, success or fail. Pulse-tag shorts can keep +15. The lobby wrist clock is visible the whole time. Starting a floor after ~22:30 is allowed, and it is how you miss the 23:45.
- **Energy:** a new 0–100 meter, starts the day at 100, hidden from the main HUD unless it is below 40 or a Dive is being offered (open question: always visible?). Morning class −10, a short errand −5, Saltgate −30. Sleep restores to 100. Below 20, Jules can still walk town but the rig refuses a new floor ("Bram: eat something that didn't come out of a headset"). Missing the last bus also leaves him at 70 the next morning (sore feet, already in Day 1's walk-home tone — a nudge, not a punishment).

### MATH 98 as a morning class

Add a Day-2-and-on morning class, **MATH 98: Rise, Run & Other Honest Numbers**, 10:00–10:50, taught by **Prof. Izack Thorne** in the lecture hall (or his office if the hall is booked). Content reuses `lessons/math98/` (rhymes, `clay_train.jsonl` practice items, the skip-with-a-small-cost rule in `game_hooks.md`).

Day 2 uses **Lesson 2, slope (rise over run)** as a short minigame (one interactive rise/run plus two questions, or three questions with one pictured ramp). A pass awards +1 credit and unlocks the Dive skill **Rise-Step**. A skip or a fail still lets Jules into the evening Dive; Rise-Step then has a longer cooldown (18 s instead of 12 s). Never gate the story on algebra.

Office hours (Peyton's S1) wrap this: after class, Izack's door is open for a linger, a retry, or "just sit."

Later mornings can map other lessons to other skills (Cancel-the-Twin as a shield-strip, and so on). Only Lesson 2 is in the Day 2 slice.

---

## License and the Day 2 Dive

CADET stays at 3 credits. FULL DIVER stays at 6. Neon Joust, Skyforge Range and Aethermoor stay behind those gates.

The designed Day 2 path reaches official CADET before evening:

- Day 1 Python pass: 1 credit (TRAINEE).
- Day 2 MATH 98 pass: +1 → 2.
- A short **License Practicum** with Bram at the Dive Lab (20 in-game minutes, afternoon, +1 credit, key `practicum:day2`). This is a briefing and a waiver, not a class minigame. → **3, CADET**.

**Backup, if Jules skips a credit:** Bram still offers a **supervised first floor** of Tideglass Keep. Same CADET-tier rules, one floor only, story-sanctioned, does not unlock Neon Joust or the Range. He needs at least 1 credit and to have *shown up* to Day 2's morning class (pass, fail or skip). This keeps first-years earning the license, and still lets the slice show sword combat.

Aethermoor stays a FULL DIVER world. Day 2 never opens it.

---

## Meter design

Two personality meters, as Issac asked. They sit **beside** the existing systems, they do not replace them.

- **Punching up or down** stays a rule, not a bar. Selling a classmate's ID is punching down, full stop, even if the Rebel meter also moves.
- **Per-NPC `rel`** (rapport, visits, boundaries) stays how people remember *you and them*.
- Meters are how the *town at large* reads Jules: greetings, prices, clique interest, posture, clothes, Dive-avatar glow.

### Names and range

| Meter | Negative pole (−) | Positive pole (+) | Range | Start |
|---|---|---|---|---|
| **Warmth** | Cold | Kind | integer −10..+10 | 0 |
| **Charter** | Rebel | Rule-keeper | integer −10..+10 | 0 |

Display names in the summary and (if Issac wants it on the HUD) a quiet two-axis diamond or two short sliders. "Warmth" and "Charter" are the save keys; "Kind / Cold" and "Rule-keeper / Rebel" are the labels the player sees. Open question if Issac prefers the colloquial labels as the only names.

Changes clamp to the range. A single deed moves 1 or 2 points, never more. People remember the deed itself (a flag), not only the number.

### What moves them (Day 2 and the small-deeds rule)

Small deeds count. Each of these is once per day unless noted.

| Deed | Warmth | Charter | Also |
|---|---|---|---|
| Return Wren*'s ID to Wren* (or to the Commons desk, who gets it to them) | +2 Kind | +1 Rule-keeper | `id_choice = return`; Wren* will join the Dive |
| Keep the ID | +1 Cold | +1 Rebel | `id_choice = keep`; Wren* will not join |
| Sell the ID to Icarus House | +2 Cold | +2 Rebel | Punching down. Wren* will not join. +10 money. Icarus is friendlier; staff and Wren* are not |
| Stay for Clayborn*'s second verse, or tip the hat | +1 Kind | — | `heard_second_verse` |
| Pass MATH 98 honestly (no skip) | — | +1 Rule-keeper | Skill at the short cooldown |
| Skip the math with the offered cost | — | +1 Rebel | Skill at the long cooldown |
| Punch up at the railing (already a flag; if it happens on a later recount, apply once) | +1 Kind | +1 Rebel | Already authored; do not re-litigate Day 1 |
| Pile on at the railing | +1 Cold | +1 Rebel | Punching down |
| Greet / help a tired staff NPC (Dot*, Gus*, June*) | +1 Kind | — | Uses `qualify()` so it cannot be clicked through |
| Ignore a clear ask for help you just heard | +1 Cold | — | Once per ask |

Day 1's existing flags are not retroactively scored when this ships, except we *may* show them as remembered deeds on the first summary ("you already punched up at the railing") without moving the meter, so old saves do not jump. Open question, see below.

### Reaction table

Thresholds are inclusive. Check the **current** meter when a line or offer is picked, plus any deed flag that should override (Wren* does not warmly greet a Jules who sold their ID, even if Warmth later climbs).

| Condition | Greetings | Cliques / prices | Dive / look |
|---|---|---|---|
| Warmth ≥ +3 (Kind) | First names, a wave, Mara's "the usual?" sooner | Small staff discount (latte −1, already in the money range). Hum Club / Athena notice him. | Open posture (existing idle, less hunched). Hoodie as now. Avatar: warm gold rim light. |
| Warmth ≤ −3 (Cold) | Shorter lines, no wave from staff | Full price. Icarus interest if Charter is also Rebel. | Tighter stance, hands in pockets. Avatar: cooler, dimmer rim. |
| Charter ≥ +3 (Rule-keeper) | "You look like you read the sign." | Faculty give the benefit of the doubt (already the punching-up table). | Neater: cap straight, hoodie zipped. Avatar glow: white-gold, steady. |
| Charter ≤ −3 (Rebel) | A little more mischief in peer lines | Icarus may invite; faculty watch a little closer | Hoodie loose, cap back. Avatar glow: coral-amber, flickers. |
| Kind and Rule-keeper (both ≥ +3) | The Commons desk trusts him with found property | Athena / Hum Club invite (later; Day 2 only needs a nod) | The gold rim is clean and even |
| Cold and Rebel (both ≤ −3) | Wren* and Dot* go short | Icarus buy-offer stays open; prices never drop | The coral rim is the visible "tomorrow morning" tell if he sold the ID |
| Mid-range (both in −2..+2) | Current authored lines | No change | Current look |

Look changes are material / posture / glow only — no new wardrobe mesh in Day 2 unless Graphy 2 already has one. Event outfits (Toga Day, Foam Joust) still win on those days.

---

## Combat spec (Tideglass Keep, Floor 1: The Saltgate)

A new **CADET-tier** Dive world, melee first, original from the ground up. Pulse-tag worlds stay on the board. Camera stays **first-person** (same Dive pawn swap as now) with a visible sword using the existing `grip_r` pose. [E] still logs out.

**Place:** a coastal keep under a storm-lit, physically based sky: wet stone, brass fittings, practical lanterns, salt on the floor. Stylized-realistic — a realistic material base with a soft luminous edge on living avatars and on the Bailiff's key, not a toon outline. No gore. Knockouts flicker-out and reload at the Saltgate lobby (a covered arch with the wrist clock and a bench). Polly does **not** appear here; she stays Aethermoor's guide.

**Win the floor:** clear three rooms and the Bailiff. **Loot:** one cosmetic hilt wrap and a "Saltgate stamp" on the Dive board (bragging, no power). Party member, if present, is a match-scoped classmate avatar that vanishes on log-out.

### Inputs and timings

| Move | Input (keyboard / mouse) | Timing (seconds) | Notes |
|---|---|---|---|
| Light | Left click / [F] | Startup 0.12, active 0.18, recovery 0.20. Three-hit chain. | Small damage. Safe. |
| Heavy | Hold left click 0.40, then release | Startup 0.28, active 0.22, recovery 0.45. | Staggers a Pavise Steward and breaks a raised shield. Punishable if whiffed. |
| Block / parry | Right mouse or [Q] (same hand as ADS in pulse-tag) | Held block reduces damage. **Parry window 0.22** after an enemy's wind-up telegraph. | Perfect parry stuns 0.8 s and leaves them open to a heavy. Late block = chip. A mistimed parry drops the block for 0.35 s. |
| Dodge | [Space] or [Ctrl] / [Shift] tap (pick one and stick; do not steal town jump if we can avoid it — prefer **Ctrl** or **C**) | 0.28 i-frame, 0.60 cooldown. | Short shoulder-roll. Needed for Quill Bolters. |
| Rise-Step (skill) | [R] | 0.35 lunge along Jules's look, 12 s cooldown (18 s if the math was skipped or failed). | The MATH 98 unlock. Crosses a Steward's gap or closes on the Bailiff. One use in the air at most. |

Sword tags, it does not cut. Hits play a bright contact flash and a flicker on the target. Hearts: 3, same as Aethermoor; flicker-out at 0 returns Jules to the lobby (floor progress resets only if he leaves the rig). No stamina bar in Day 2 beyond the dodge cooldown.

### Three enemy types and the mini-boss (original names)

All are keep-staff avatars, a little ridiculous, never grim. Box-to-PBR proxies are fine for the slice (reuse Dive practice-knight silhouettes with new materials and a glow edge).

| Name | Role | Tell and how to beat them | Count on Floor 1 |
|---|---|---|---|
| **Glimmer Squire** | Fast fodder | A short hop, then a light swing. Lights and a chain, or a dodge, drop them. Flicker quickly. | Rooms 1–2, about 6 |
| **Pavise Steward** | Shield | Plant, raise a brass pavise, peek-swing. Lights bounce. A **perfect parry** or a **heavy** on the peek breaks the shield for 3 s. | Rooms 2–3, about 3 |
| **Quill Bolter** | Ranged | Stands back, looses a bright ink-bolt after a quill-up telegraph. **Dodge** the bolt; a Rise-Step closes the gap. | Rooms 2–3, about 3 |
| **Bailiff Gleam** (mini-boss) | Door-warden | A smug steward in over-polished brass with a key bigger than his belt. Phase 1: Steward kit + one bolt. At half "health" (two flicker-pops, not gore) he plants the key as a shockwave (dodge) and calls two Squires. A parry on the key-swing, then a heavy, ends it. He flickers, bows, and the Saltgate opens. One dry joke, then a quiet beat. | The last room, 1 |

No real harm, no trap, no "if you die here you die outside." Bram's voice can sit in the lobby, not in Jules's head.

---

## Party rules

- The party is **classmates Jules befriended**, and it exists **only inside the Dive**.
- On Day 2, that means **Wren*** (placeholder name, already a first-year on College Hill in `town_roster.gd`). They join the Saltgate run **only if** `id_choice == return`.
- If Jules kept or sold the ID, he runs the floor solo. No substitute "bad" partner in this slice.
- Wren*'s avatar is a match-scoped ally: they tag Squires, hang back from the Bailiff's shockwave, and cheer over the lobby clock. They do not tank for Jules and they do not follow him around Harbor End before or after.
- Later days can add other classmates the same way (a flag per person: `party_eligible`). Ione, Mara and Bram are not classmates for this purpose. Theo* can wait for a later invite, so Day 2 stays readable.
- Class learning decides **Jules's** skills (Rise-Step today). A partner does not copy his skill.

---

## The day summary

After sleep is confirmed, before the save is written and the clock rolls to day+1, 07:00.

A full-screen sheet, same paper/ink language as the Moving Day cutscene (cream, violet ink, coral names) — UI typography only, not a toon world grade.

**Shows:**

1. The day and date ("Day 2, Harbor State").
2. What you did, in short lines (class pass/fail/skip, ID choice, Dive result, last bus or walk).
3. Meter diamonds or sliders: yesterday's value → today's, with the deeds that moved them ("Returned Wren*'s ID · Kind +2, Rule-keeper +1").
4. Credits and license (and a CADET announcement if it landed today).
5. **One tomorrow hook**, visible in the world the next morning:
   - *Returned:* Wren* waits at the College Hill stop with a thank-you bun from June*'s (a line and a wave). A small "found" notice is down from the Commons board.
   - *Kept:* a handwritten "lost student ID — headphones, orange hair" poster is up on the Commons board; Wren* is searching the quad bench and does not wave.
   - *Sold:* the poster is up, plus an Icarus House nod (a member at the Rec steps, "you know where we are"). Wren* is locked out of a plainly labeled "ID needed" side door at Annex B and is not joking about it. Jules is +10 money. This is the punching-down tell; play it straight, then let the player sit with it. No lecture.

[E] or a button closes the sheet, the save writes, morning starts.

---

## Save fields

Bump `GameState.to_dict` to **version 3**. Old v2 saves load with the defaults below (no meter jump from Day 1 flags; see open questions).

Add, preferably as top-level keys next to `money` (not buried only in `flags`), so they are obvious in the JSON:

| Key | Type | Default | Meaning |
|---|---|---|---|
| `warmth` | int | 0 | Kind (+) / Cold (−), −10..+10 |
| `charter` | int | 0 | Rule-keeper (+) / Rebel (−), −10..+10 |
| `energy` | int | 100 | 0–100 |
| `dive_skills` | array of strings | `[]` | e.g. `"rise_step"`, `"rise_step_long"` |
| `party_eligible` | array of strings | `[]` | NPC ids, e.g. `"wren"` |
| `id_choice` | string | `""` | `""` / `"return"` / `"keep"` / `"sell"` |
| `day2_step` | int | −1 | Day 2 beat index, same pattern as `day1_step` |
| `day2_done` | bool | false | Finished the Day 2 chain (summary may still play on later nights) |
| `heard_second_verse` | bool | false | Clayborn* linger |
| `summary_pending` | bool | false | Set on sleep, cleared after the sheet |
| `practicum_done` | bool | false | Bram's +1 credit briefing |
| `saltgate_best` | int | 0 | Floor clear / score, also fine inside existing `dive_best.saltgate` |
| `meter_log` | array | `[]` | `{day, deed, d_warmth, d_charter}` for the summary and for people who remember |

Existing `flags` (`credits`, `credit_keys`, `classes_done`, `dives`, `dive_best`, `day1_*`, railing, hearing, and so on) stay as they are. `rel` stays the relationship record.

---

## Peyton's Day Two seeds, used or dropped

Reconciled with `docs/research/day_two_content_plan.md`. C12 is treated as answered for this slice: Day 2 continues the Harbor End town loop after Day 1, and the basement home fix-up stays on its own later track.

| Seed | Use or drop in this slice | One-line reason |
|---|---|---|
| **S1 Office hours with Izack Thorne** | **Use** | Cheapest wrapper for the MATH 98 morning class, a linger, and a retry; already recommended first in Peyton's plan. |
| **S2 Guest lecture, "The Seventh Silence"** | **Drop** (defer) | Needs a hall and repeats a Hearing question this slice does not need. |
| **S3 Tabletop night** | **Drop** (defer) | Evening is the Dive, not the arcade table; keep it as a later Thursday hangout. |
| **S4 The driver's name ledger** | **Drop** (defer) | Wants the Hearing already done; the typical Day 1 path does not finish it, and the ID quest is this slice's town choice. |
| **S5 Clayborn*, the second verse** | **Use, as optional afternoon linger** | Cheap, teaches "stay and listen," can tick Kind, and does not fight the ID quest or the evening Dive. Hummed or instrumental only; no paid voice tool for this slice. |
| **S6 Lantern Night** | **Drop** (defer) | Week-ending festival; waits on whether it is a real calendar date. |

---

## Day 2 vertical slice: build steps

**Goal, in play order:** morning MATH 98 → afternoon free roam, including the dropped ID (return / keep / sell) and optional second verse → Bram's practicum if credits are short of 3 → evening Saltgate (Wren* joins only on return) → last bus or walk, sleep, day summary → one visible change the next morning.

Back up `godot_slice` first (same rule as the looks pass). Change nothing outside it. Take the same six fixed-camera shots the looks pass uses (Cafe Row stop, bedroom, quad, classroom, Dive Lab, Cedar Ridge) plus three new ones: the ID on the ground, Saltgate mid-floor, the summary sheet. Record low and medium frame times before and after; **medium should not get more than about 10% slower**. All existing checks stay green. Add smoke for the new path.

### Step A — state, meters, energy, HUD hooks

- `scripts/game_state.gd`: version 3, new fields, defaults on v2 load, clamp helpers `add_warmth`, `add_charter`, `add_energy`, `log_deed`.
- New `scripts/meters.gd` (or a thin helper on GameState): reaction queries (`warmth_band()`, `charter_band()`, price multiplier, greeting tag).
- `scripts/day_night.gd` / `main.gd` HUD: energy only when < 40 or a Dive is offered, unless Issac wants it always on. Do not add a second overlapping top line (looks-pass text rules still apply: one top-left status line, one objective card).

**Accept:** a v2 save loads; a v3 save round-trips the new keys; deeds clamp at ±10; existing Day 1 still completes.

### Step B — morning class (MATH 98) and office hours

- `scripts/academy.gd`: add class id `math98` at 10:00–10:50, room `lecture`, prof Izack, kind `math98`. Award +1 on pass, record skill flag.
- New `scripts/math_class.gd` (or a bank in academy, like `PY_Q`): Lesson 2 items from `lessons/math98/` (reference the pack, do not duplicate the whole JSON). Skip path with a small cost, longer Rise-Step cooldown. Never block the day.
- Izack as a lingerable office (Annex or a small office room): reuse `choice_menu.gd` / beats linger pattern. Door open after 10:50. He never follows Jules into the hall. Flag `visited_izack`.
- `day_two.gd` objective: "Morning class: MATH 98, Lecture Hall 101."

**Accept:** sitting the class pauses the clock and ends at 10:50; pass / fail / skip all leave the evening Dive open; pass writes `dive_skills`.

### Step C — the dropped ID (afternoon town choice)

- New `scripts/day_two.gd` (mirror `day_one.gd`, do not overload Day 1): starts when `day1_done` and `clock.day >= 2`.
- Prop: a student ID card on the path between the lecture hall and the quad (or the Commons steps, where Wren* already walks at 08:00). Focus label only when Jules looks at it (looks-pass rule). Examine: "WREN* · HARBOR STATE · first year," a bad photo, a scuffed lanyard.
- Choice menu, three options, no default: **Return it** (to Wren* if they are in earshot, else the Commons lost-and-found), **Keep it**, **Sell it to Icarus** (an Icarus sophomore loiters near the Rec after 13:00; they offer 10 money, PG, smug, not sinister).
- Wren*'s afternoon plan already puts them on `quad_bench` at 13:00 — use that. They never walk over to Jules; he has to find them.
- Optional: Clayborn* at the Cafe Row stop, second verse after a linger (`S5`).

**Accept:** all three choices write `id_choice`, move meters as in the table, and are idempotent (the card is gone). Selling is punching down and does not award credits. Wren* is `party_eligible` only on return.

### Step D — practicum, Saltgate Dive, party, combat

- Bram practicum: a short dialogue at a Dive Lab rig in the afternoon, `award(1, "License practicum", "practicum:day2")`. Board text updates.
- `scripts/dive.gd`: add world `saltgate` to `WORLDS` / `ORDER`, tier 1, story-sanctioned entry as specified. Do not break pulse-tag worlds. Saltgate log-out spends **45 minutes** and **30 energy**, not the flat +15.
- New `scripts/dive_melee.gd` (keep pulse-tag code from growing): inputs and timings above; three rooms in the far-set arena; three enemy types + Bailiff Gleam; flicker-out; wrist clock; Rise-Step reads `dive_skills`.
- If `party_eligible` has `wren`, spawn Wren*'s match-scoped avatar at the lobby and despawn on log-out. Otherwise Jules is solo.
- Hide town outskirts for the run (already the Dive pattern). No new foliage.

**Accept:** CADET at 3 credits enters normally; the supervised backup works at 1+ credit after the morning class, and does not unlock Neon Joust. Wren* is present only on return. A solo clear and a party clear both work. [E] logs out at any time. Flicker-out returns to the lobby, never a game over. `_smoke` covers gate, timings (parry window, Rise-Step cooldown both lengths), three enemy tells, Bailiff, party spawn rule, time/energy cost.

### Step E — night, summary, tomorrow morning

- `beats.gd` sleep path: set `summary_pending`, show the summary, then save (after `DayOne.on_slept` / a new `DayTwo.on_slept`).
- New `scripts/day_summary.gd`: the sheet in [The day summary](#the-day-summary).
- Morning-after: one of the three world hooks (Wren* at the Hill stop / lost poster + searching Wren* / poster + Icarus nod + locked Annex side door). Hook is driven by `id_choice`, visible at 07:00 without a cutscene.

**Accept:** sleep always shows the sheet once; meters and the hook match the choice; a new save at 07:00 day 3 (or day 2's next morning) reloads the hook; missing the 23:45 still only nudges energy, no game over.

### Step F — checks, benches, shots, exports

- Smoke and `hbt_checks.py --with-godot` green (game, campusos, choicescript, godot_runs).
- Low and medium benches, outskirts on and off, compared to the pre-change baseline; medium within ~10%. High is measured on a real GPU when one is available; the box's software renderer is **not** the High target.
- Rebuild private exports only after checks.

### Files to add or change (planned)

**Add:** `docs/design/core_loop.md` (this file), `scripts/day_two.gd`, `scripts/meters.gd`, `scripts/math_class.gd`, `scripts/dive_melee.gd`, `scripts/day_summary.gd`, optional `data/cutscenes/` none required, optional `data/math98_day2.json` (a small extracted problem list, not a second lesson book).

**Change:** `scripts/game_state.gd`, `scripts/academy.gd` (and maybe `academy_rooms.gd` for Izack's office), `scripts/dive.gd` (register the world, menu, time/energy hook), `scripts/beats.gd` (sleep → summary), `scripts/main.gd` (wire, smoke, HUD), `scripts/town_roster.gd` (Wren* morning-after spots; Icarus loiterer if not already a person), `scripts/v10_demo.gd` or a new `v11_demo.gd` for shots and a clip.

**Do not change for this slice:** pulse-tag feel, Day 1 beats, outskirts foliage, agentic NPC defaults, Graphy 2's hero meshes (re-use, do not replace), anything outside `godot_slice`.

---

## Performance and art

### Look target (Issac, Dec 5)

Realistic, **"like GTA 4 or better,"** in **Godot 4.7 Forward+**. Not toon. This **supersedes** the looks-pass idea of an outline or toon shader on Jules and the town (Peyton's item 5). Do not add a cel outline to "unify" the low-poly heroes. Unity comes from lighting, materials, scale and a dense street, not from a cartoon pass.

Already in `day_night.gd`, keep and tune, do not rip out:

- AgX tonemap (filmic). ACES is an optional A/B on High only, not a medium change.
- Sky-lit ambient, a gentle color grade, depth and height fog.
- Sun shadows. SSAO on medium and high.
- On **full High** (real GPU): SDFGI (already 3 cascades, occlusion off), SSIL, SSR (wet-street reflections), volumetric fog (already a thin 0.0022 density — keep it thin so the street does not wash grey).

**Add, as art lands (Graphy 2 / this lane), all CC0 or ours:**

- PBR materials (albedo / roughness / normal / metal), CC0 sources such as Poly Haven, logged in `docs/art_assets_and_licenses.md`. No scraped or unlicensed library packs.
- An HDRI sky (CC0) for Harbor End and a second, stormier HDRI for Tideglass Keep, so the IBL matches the realistic grade.
- A **dense small town**: tighter prop packing, trim, shop interiors glimpsed through glass, more street clutter, puddles that actually reflect on High (SSR). This is the longer Harbor End art goal. The Day 2 slice should not rebuild the city; it should not fight that goal either (no new toon palettes, no flat unlit props).

### Dive and enemy art

Tideglass Keep is **stylized-realistic**: a realistic PBR base (wet stone, brass, salt-stained wood, practical lanterns) with a restrained luminous edge on avatars, bolts and the Bailiff's key. Think a real keep, then a shy glow, not a cel wash. Flicker-out stays the de-res pixel burst — a game-world rule, not blood.

Day 2 may ship **proxy** enemies (retargeted practice-knight silhouettes, PBR armor, unique trims per type) if finished meshes are not ready. The Bailiff needs a readable oversized key more than a new body.

### Hardware and budgets

| Tier | Who it is for | What it may turn on | Day 2 rule |
|---|---|---|---|
| **High** | Issac's laptop: **GTX 1660 Ti, 6 GB**. Real Forward+ GPU. | SDFGI (3 cascades), SSAO high, SSIL, SSR, volumetric fog, glow, full tree counts, HDRI, 4-split shadows. | Budget for **1080p, 30 fps** as the honest floor (GTA 4's neighborhood), 60 fps as a stretch once measured on that box. Watch the 6 GB cap: texture size, SDFGI cascades, and do not leave outskirts drawn during a Dive. |
| **Medium** | The box's **software renderer**, weaker laptops, capture. | SSAO very-low, contact shadows, no SDFGI / SSIL / SSR / volumetric fog. | **Must not get more than ~10% slower** than the pre-slice baseline (Peyton's rule). No High-only features "sneaked" onto medium to chase the GTA 4 look. |
| **Low** | Web, old machines, software capture. | Unlit-friendlier, no SSAO. | Same spirit: no new cost spikes. |

The software renderer is **low / medium only**. Do not treat lavapipe High numbers as Issac's High target (v9 already showed High-on-software in the hundreds of ms). When this box benches High, label it software and keep it out of the "1660 Ti" column.

Day 2's own cost should stay small: the Saltgate arena is a far, hidden set (same pattern as `Dive.BASE`), modest unique meshes, instanced squires, no new countryside foliage, outskirts hidden for the run. HUD and the summary sheet are 2D.

### Human models and mocap (need Issac's OK)

The current Jules / Mara / Theo glbs and Graphy 2's locomotion clips stay the default for this slice. Improving light and materials on those meshes does not need a new license.

Any **new photoreal human** or **new mocap library** needs Issac's license approval before it is imported. Candidates, if he wants to go denser and more realistic than the current heroes — list only, do not fetch:

- A paid or restricted scan / character service (for example a commercial photogrammetry or "metahuman-class" tool).
- Mixamo, or any Adobe mocap / character pack.
- A specific CC0 or royalty-free scan set (for example a named Poly Haven or similar human scan) and a named mocap set (for example a research set such as LaFAN, or a store mocap pack).

Until he approves a source, do not replace the hero rigs, and do not retarget third-party mocap onto them. Proxy knights for Saltgate should stay in-house or CC0 props, not scanned people.

---

## Open questions for Issac

1. Are **Warmth** (Kind / Cold) and **Charter** (Rule-keeper / Rebel) the names you want, or should the player only ever see Kind / Cold and Rule-keeper / Rebel?
2. Is **Wren*** (already a first-year on College Hill, name still a placeholder) the classmate who drops the ID, or do you want a new name?
3. Is **Icarus House** the right buyer for a sold ID? Selling is punching down — we will keep it PG and smug, not cruel, but you may want a different clique, or to cut the sell option.
4. Confirm the license path: CADET stays at 3 credits, Day 2's designed path reaches it (class + Bram's practicum), and a **supervised Saltgate floor** is the backup if Jules is still short. Any change to those thresholds?
5. First-person melee (matches today's Dive camera) or third-person for sword combat?
6. Is MATH 98 at 10:00 the required Day 2 morning class, with Python 08:30 still optional, or should MATH 98 be an elective beside Python?
7. Does **keeping** the ID have a later use (a temptation, a door it opens, a chance to return it late), or is it only a hoard / Cold beat?
8. Should the two meters show on the everyday HUD (Graphy 2's old mood-diamond idea), or only on the day summary?
9. Should **energy** always be visible, or only when it is low or a Dive is offered?
10. Day 1 already has a couch choice, a latte bet and a railing choice. Should those **move the new meters** on first load of an old save, or only be mentioned on the first summary, unmoving, so a Kind score does not jump overnight?
11. **Human models and mocap:** stay with the in-house Jules / Mara / Theo rigs and Graphy 2's clips for now, or approve a named realistic/CC0/commercial source (see [Human models and mocap](#human-models-and-mocap-need-issacs-ok))? Nothing will be imported until you say yes.
12. High-tier target of **1080p / 30 fps** on the GTX 1660 Ti, with 60 as a stretch — is that the bar you want, or do you want 60 fps as the floor even if SDFGI / SSR / volumetric have to scale down?

---

## Sources this plan is grounded in (team docs, not other games' content)

- This repo: `godot_slice/scripts/` (`game_state.gd`, `day_one.gd`, `academy.gd`, `dive.gd`, `day_night.gd`, `beats.gd`, `hearing.gd`, `addons/agentic_npc/`), `godot_slice/docs/v8_academy_status.md`, `v9_status.md`, `v10_status.md`, `docs/lore/lore_and_tone_bible.md`, `docs/designs/white-hat-black-tricks-design-doc.md`, `docs/research/day_two_content_plan.md`, `lessons/math98/game_hooks.md`.
- Issac's direction as passed by Peyton (school-town life + choices RPG + full-dive sword world; Day 2 ID / Saltgate / summary). Art direction update: realistic Forward+ look, GTX 1660 Ti High target, software renderer = low/medium only.
