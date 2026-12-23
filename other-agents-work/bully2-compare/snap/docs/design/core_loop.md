# Core loop: White Hat, Black Tricks

**Version 2** (Sat Dec 5, 2026, afternoon PT). Design plan only: no code, scenes or data were changed. `core_loop.v1.md` is the untouched first version.

Grounded in what `godot_slice` already ships, scoped into a Day 2 vertical slice, and extended into four later phases. Art-side names and numbers come from Graphy 2's `art-work/proposed_for_gamer_grok/core_loop_visuals/CORE_LOOP_VISUAL_NOTES.md` and `DAY_SUMMARY_MOCKUP.png`.

## Changelog

- **v2 (Dec 5, 2026):** Issac approved all 12 default answers (now marked resolved at the bottom; Wren drops the ID). Added Graphy 2's visual notes: Dive floor 1 is now **Lampwell Threshold** in Aethermoor (it replaces the earlier Tideglass Keep / The Saltgate and its mini-boss Bailiff Gleam), enemies Wickrunner, Plinth Guard, Banner Kite and the Lampwell Seneschal, third-person camera, new Dive palette and environment, meters on a −3…+3 scale with `kind_cold` and `rule_rebel` keys, and the one-column day summary from the mockup. Added Phases 1 to 4 (life sim, skating, open city, school and Dive depth) and the needs-to-Dive-cost link.
- **v1 (Dec 5, 2026):** first plan. Kept as `core_loop.v1.md`.

---

## Standing rules (do not break)

- Tone is fun and Fable-ish, PG, punching up. Jules stays grounded. One quiet beat can sit without a joke on top.
- Only our own names, characters, art and story. Nothing from Bully, Sword Art Online, Sims, Skate, GTA or any other game beyond the general shape of a genre. No trapped-in-a-death-game plot. A Dive always has a log-out; a knockdown is a flicker-out (de-res), never death or gore.
- NPCs never follow Jules. The Dive party exists only inside the Dive and vanishes on log-out. Needs, heat and security never create a "seek Jules" goal.
- Exploit content stays fictional and sandboxed.
- First-years earn full Dives through the license ladder in `academy.gd`: **TRAINEE** (0) → **CADET** (3 credits) → **FULL DIVER** (6). Day 2's Dive is a story-sanctioned exception, see [License and the Day 2 Dive](#license-and-the-day-2-dive).
- Look target is **realistic** (Godot 4.7 Forward+, "like GTA 4 or better"), not toon. See [Performance and art](#performance-and-art).
- Heat (Phase 3) comes from pranks and trespass. Never violence against civilians.

---

## What already exists (the ground this plan stands on)

| Piece | Where it lives now | What it already does |
|---|---|---|
| Clock, quality, lighting | `scripts/day_night.gd` | Fixed clock (`min_per_sec` 2.0; golden hour slows 18:30–21:00). F2 quality low / medium / high. AgX, sky ambient, depth fog 140–380 m, SSAO (medium+). SDFGI, SSIL, SSR, volumetric fog only on full High (real GPU); software Vulkan caps those. |
| Save | `scripts/game_state.gd` | `user://savegame.json`, **version 2**: clock, day, pos, yaw, `flags`, `money` (starts 20), `essay`, `evidence`, per-NPC `rel` (visits, types, last_shift, boundary, rapport). Tiers Scripted → Familiar → Adaptive (stub). One qualifying visit per shift. |
| Day 1 | `scripts/day_one.gd` | Eight beats ending in sleep and save. Finishing it starts Day 2 at 07:00. Flags `day1_step`, `day1_done`, `day1_finds`, `has_phone`. |
| Academy | `scripts/academy.gd`, `academy_rooms.gd` | Rooms, doors, credits, license board. Classes (clock paused, fixed end): Python 08:30–09:20, Code Workshop 14:00–14:50, Composition 16:00–16:50. 2 of 3 right = +1 credit. Other credits: workshop, Python lab, hearing. Dive Lab 08:00–23:00. |
| Dives | `scripts/dive.gd` | First-person pulse-tag worlds: Training Room (TRAINEE), Pixel Arcade: Neon Joust (CADET), Skyforge Drone Range (CADET), Aethermoor (FULL DIVER, 120 s, Polly, 3 hearts, flicker-out). [E] logs out. Flat **+15 in-game minutes** per Dive, no energy. Arenas hidden at `Dive.BASE` (9000, 0, 9000). |
| Night | `beats.gd`, `bus_loop.gd` | Last bus dwells 23:42–23:45, gone after. `rode_last_bus`, `missed_last_bus_nights`. Sleep at the bed saves. |
| Choices today | `beats.gd`, `hearing.gd` | Couch, latte bet, railing, hearing result, Gus interview. No meters. |
| People | `npc_roster.gd`, `town_roster.gd`, `addons/agentic_npc/` | Mara, Dot*, Rex*, Theo*, Ione, Wren* (first-year, `quad_bench` at 13:00), Ines*, Gus*, Kip* (skater), Moss* (salvage), June* (baker), Bram (Dive Lab). The agentic addon (opt-in) already has `needs` and `drives`, and rejects any follow-the-player goal. |
| Movement | `player.gd`, `hero_model.gd` | Walk 1.5 / jog 3.3 / sprint 5.2, skid, vault. **Board already exists:** carry / ride / ground, ollie, grind, manual, bail, drop with Q. v10 deliberately uses the AnimationPlayer's mixer and no AnimationTree (see `v10_status.md` step 3). |
| MATH 98 | `lessons/math98/game_hooks.md` | Proposal only. Laurel-leaf practice meter, Rule Cards, skip with a small cost, never a story gate. |
| Basement home | `docs/research/basement_home_system_spec.md` | Spec only: 12 zones, Condition, Comfort, Favors, 8 stages, Handiness, inspections. Reconciled in Phase 1. |

A typical Day 1 awards **1 credit** and leaves Jules a TRAINEE. That is the Day 2 starting point.

---

## Genre

One game, one daily loop, four layers, all our own:

1. **School-town life** in Harbor End / Harbor State (the spine; Days 1 and the academy exist).
2. **A choices-shape-you RPG:** two meters that the world reads, plus per-person memory.
3. **A full-dive sword world** you log into in the evening: floors, loot, a mini-boss each, a party of classmates.
4. **Sim, skate and open-city play** (Issac: "like Sims, Skate, GTA, and Bully"): needs, a home you build, a real skate system, vehicles, heat and side jobs. All later phases, all original.

---

## The loop, by time block

The clock already runs the town. The loop aims Jules's day; it never hard-locks it. Signed-up classes keep the fixed-clock rule (they end on their end time).

| Block | Clock (target) | What Jules does | Cost and reward |
|---|---|---|---|
| **Morning** | ~07:00–12:00 | Classes are short minigames that teach a **real skill** and unlock a **Dive skill**. Python 08:30 stays. MATH 98 at 10:00 is the Day 2 objective. Office hours after. | +1 credit on a pass. One Dive skill flag. Energy −10. |
| **Afternoon** | ~12:00–18:00 | Free roam: friends, errands, cliques, choices (Day 2: Wren*'s ID). The 14:00 and 16:00 classes stay optional. | Meters move; rapport ticks once per shift; money, invites, party eligibility. |
| **Evening** | ~18:00–22:30 | The Dive from a Dive Lab rig. Pulse-tag worlds stay for practice; sword floors are the "real Dive". Lobby wrist clock shows the 23:45. | Time and energy (below). Going deep means missing town things, or the last bus. |
| **Night** | 22:30–sleep | Last bus 23:45, or walk home. Sleep, then the **day summary**, then save and 07:00. | Sleep restores energy. The summary shows what changed. |

### Time and energy (Day 2 slice)

- **Time:** a sword floor costs **45 in-game minutes** on log-out, win or lose. Pulse-tag shorts keep +15. The wrist clock is on screen the whole time. A floor started after ~22:30 can cost the 23:45.
- **Energy:** 0–100, starts the day at 100. Morning class −10, an errand −5, a sword floor −30. Sleep restores it. Shown only when below 40 or when a Dive is offered. Under 20 the rig says no: Bram: "eat something that didn't come from a headset". Missing the last bus leaves energy at 70 the next morning (sore feet; a nudge, not a punishment).

### How needs and energy connect to the Dive (full model, from Phase 1)

Energy becomes one of four needs (0–100 each): **Energy, Hunger, Social, Fun**. The Day 2 slice ships Energy only; Phase 1 adds the rest and uses the same cost rules, so nothing is rebuilt.

| Link | Rule (design numbers, to tune) |
|---|---|
| Passive decay (awake, per game hour) | Energy −4, Hunger −7, Social −3, Fun −4. Sleep refills Energy; food refills Hunger; people refill Social; skating, games, music refill Fun. |
| Dive time passes needs | The floor's 45 minutes decays all four like any 45 minutes, on top of the floor's own costs. |
| Dive entry | Energy ≥ 20 required. Hunger below 30 or Social below 20 only warns ("Bram: you look hollow"). |
| Dive spend | Floor: Energy −30, Hunger −15. Clear: Fun +15 (fail: +5). With a party member: Social +10. |
| **Dive Focus** | Average of the four needs at log-in. Below 40: parry window 0.22 → 0.18 s and dodge cooldown +0.10 s. 80 or more: parry window +0.03 s. Never blocks play, never a game over. |
| Sleep quality | Phase 1: morning Energy cap = 100 ± the basement `sleep_score` moodlet (Rough Night −20%, Slept Like a Demigod +20%). |
| Missing the town | While in the Dive, afternoon-only things (a shop's hours, Wren* on the bench, the busker, a job shift) keep going without him. That is the opportunity cost, not a timer. |

### MATH 98 as a morning class

**MATH 98: Rise, Run & Other Honest Numbers**, 10:00–10:50, Prof. Izack Thorne, Lecture Hall 101. Content from `lessons/math98/`. Day 2 uses **Lesson 2, slope** as a short minigame (a pictured ramp and two questions). Pass: +1 credit and the Dive skill **Rise-Step** (12 s cooldown). Skip or fail: still enters the Dive; Rise-Step cooldown 18 s. Never gates the story. Office hours (Peyton's S1) wrap it: after class, Izack's door is open for a retry, a linger, or "just sit."

---

## License and the Day 2 Dive

CADET stays at 3 credits and FULL DIVER at 6. **Aethermoor is a FULL DIVER world.** On Day 2, **Lampwell Threshold (Aethermoor floor 1) is Bram's supervised floor**, a story exception:

- Open to Jules at any tier if he has at least 1 credit and showed up to the Day 2 morning class (pass, fail or skip).
- Story line: Bram clips a visitor tag on him and stays in the lobby ("My rig, my rules, my paperwork").
- **Clearing it does not unlock the rest of Aethermoor.** The old Aethermoor arena, Neon Joust and the Range keep their own gates. Floors 2 and up need FULL DIVER (6 credits).
- Optional afternoon **License Practicum** with Bram (20 minutes, +1 credit, key `practicum:day2`) lets a diligent Jules reach CADET by evening. It is not required for the floor.
- Once Jules is FULL DIVER, Lampwell Threshold is a normal Aethermoor floor with no supervision.

---

## Meter design

Two personality meters, beside the existing systems:

- **Punching up or down** stays a rule, not a bar. Selling a classmate's ID is punching down, even if a Rebel point moves too.
- **Per-NPC `rel`** stays how people remember you one to one.
- The meters are how the town at large reads Jules.

### Names, range and where they show

| Key | − pole | + pole | Range | Start |
|---|---|---|---|---|
| `kind_cold` | Cold | Kind | integer −3…+3 | 0 |
| `rule_rebel` | Rule-keeper | Rebel | integer −3…+3 | 0 |

- **No meter HUD in town.** Names appear **only on the day summary**. Jules shows them through posture, clothes and (in the Dive) avatar glow, so people can see him.
- Step 0 is the authored look; steps 1 to 3 are slight, clear, strong.
- A deed moves 1 point (2 for a big one). A day moves an axis by at most 2, so one bad afternoon can't flip him. No decay: only deeds move meters. Every deed is also logged (`meter_log`) so people remember the deed, not only the number.

### What moves them (Day 2 and the small-deeds rule)

Deltas are written in pole terms ("Kind +1" means one step toward Kind).

| Deed | Moves | Also |
|---|---|---|
| Return Wren*'s ID | Kind +1, Rule-keeper +1 | `id_choice = return`; Wren* joins the Dive |
| Keep it | Cold +1, Rebel +1 | `id_choice = keep` |
| Sell it to Icarus House | Cold +2, Rebel +2 | `id_choice = sell`; +$10; punching down; Wren* will not join |
| Stay for Clayborn*'s second verse or tip the hat | Kind +1 | `heard_second_verse` |
| Pass MATH 98 honestly | Rule-keeper +1 | short Rise-Step cooldown |
| Skip the math (offered cost) | Rebel +1 | long cooldown |
| Help a tired staff NPC (Dot*, Gus*, June*) | Kind +1 | uses `qualify()`, so once per shift |
| Ignore a clear ask for help you just heard | Cold +1 | once per ask |
| Railing: pile on (existing flag) | Cold +1, Rebel +1 | already authored |

Day 1's existing choices are **not** scored on first load of an old save; the first summary mentions them as remembered deeds without moving the meters.

### Reaction table

Check the current steps when a line or offer is picked. A deed flag can override a meter (Wren* does not greet warmly after the ID was sold, whatever Kind says later).

| Condition | Greetings | Cliques and prices | Look |
|---|---|---|---|
| Kind ≥ +1 | Warmer lines; first names at +2 | Latte −$1 at +2 | Open posture, more fidgets, wear steps below |
| Cold ≤ −1 | Shorter lines; staff skip the wave at −2 | Full price at −2 | Closed posture, almost no fidgets |
| Rule-keeper ≤ −1 | "You look like you read the sign." | Faculty give the benefit of the doubt at −2; Commons desk trusts him with found property | Upright, tidy |
| Rebel ≥ +1 | A little mischief in peer lines | Icarus-type invites at +2; security watches closer (Phase 3) | Slouched, loose |
| Both axes at 2 or more | Clique nod (see below) | Invite offered | The glow quadrant in the Dive is fully lit |
| Mid (both under 1) | Authored lines | No change | Current look |

Clique nod (proposal, ties to the five campus houses on the banners): Kind + Rule-keeper → Athena; Kind + Rebel → Hermes; Cold + Rule-keeper → Knights of the Keyboard; Cold + Rebel → Icarus.

### Posture and clothes (town tells, from Graphy 2)

Body is `jules.glb` (55-bone rig). Pose layers apply to `spine_01..03`, `neck_01`, `head`, `clavicle_l/r`.

- **Kind–Cold pose:** Kind opens the clavicles (+8°) and tilts the head a touch; Cold closes them (−6°) and drops the chin. The idle mix is `idle_relaxed` weight `clamp(0.35 + 0.22 * kind_cold, 0, 1)`, rest `idle`. Kind arm-swing 1.15×, Cold 0.80×. Locomotion speeds stay 1.5 / 3.3 / 5.2.
- **Rule–Rebel pose:** Rule-keeper stands upright (`spine_01` +4°); Rebel slouches (`spine_01` −5°, `spine_02` −3°, left clavicle up 4°, head yaw +6°).
- The two layers **add**; clamp so the chest never folds more than about 10°. Step scale is `|step| / 3`.
- **Wear (four steps per axis):** zip height, sleeve push, brim angle, a small gold bead (`bead_strap_l`) for Kind 3; tight versus loose laces (`lace_loose_r`), scuffs, rolled cuff (`cuff_roll_l`), half-open backpack (`pack_half_open`) for Rebel. Shader params `wear_kind` and `wear_rebel` (0–1). No new costumes, no moral pallor or halo in town. Event outfits (Toga Day, Foam Joust) still win those days.

### Dive avatar glow (seams only, one look per quadrant)

In Aethermoor Jules wears a grey-olive coat `#3E433C` over ashlar-and-bronze plate; glow sits on the seam strips (collar, cuffs, hem, sword fuller). Town clothes never glow.

| Quadrant | Glow | Pattern |
|---|---|---|
| Kind + Rule-keeper | Electrum `#E8C86A` | Unbroken collar ring |
| Kind + Rebel | Coral `#FF3D6B` with gold flecks | Irregular current, broken dashes |
| Cold + Rule-keeper | Pale steel `#8FB4C8` | Thin even bands |
| Cold + Rebel | Oxidized copper `#C4844A` | Broken chevrons toward the hem |

Both axes under 1 in magnitude: a faint electrum seam at energy 0.12, no pattern. One axis at 0: use the other axis's colour at 60% energy and a simpler stripe. Never violet, blacklight or crack effects. This coral seam is the only coral allowed in the Dive.

---

## Combat spec: Lampwell Threshold (Aethermoor, floor 1)

A sword floor, melee first, original. Pulse-tag worlds stay on the board for practice and arcade nights. [E] still logs out. Knockouts flicker-out and return to the lobby; hits tag and de-res into motes. No gore.

### Camera

**Third person.** Spring arm **3.8 m**, **fov 58**, pivot height **1.45 m** (town: 5.5 m / fov 62). A soft target assist (Tab or middle click) helps the camera favor the nearest threat; it never auto-attacks. Enter and exit use a short first-person blink only inside the 2.0 s and 1.6 s transitions. This replaces all earlier first-person melee text.

### Inputs and timings

| Move | Input | Timing (s) | Notes |
|---|---|---|---|
| Light | Left click / [F] | Startup 0.12, active 0.18, recovery 0.20. Three-hit chain | Small damage, safe |
| Heavy | Hold left click 0.40, release | Startup 0.28, active 0.22, recovery 0.45 | Staggers a Plinth Guard at its wreath, breaks a lifted shield; punishable if whiffed |
| Block / parry | Right mouse / [Q] (in town Q drops the board; context decides) | Held block cuts damage. **Parry window 0.22** opening at the end of an enemy's tell | Perfect parry stuns 0.8 s and opens a heavy. Late block = chip. Mistimed parry drops the block 0.35 s |
| Dodge | [Ctrl] or [C] | 0.28 i-frame, 0.60 cooldown | Short shoulder-roll; needed for kites and the Seneschal's sweep |
| Rise-Step (skill) | [R] | 0.35 lunge along look, 12 s cooldown (18 s if math was skipped or failed) | The MATH 98 unlock. Closes a gap or crosses the pool's inner lip |

Hearts: 3, as Aethermoor does today; 0 = flicker-out at the lobby. No stamina bar in the slice. The sword uses the existing `grip_r` hand pose. Dive Focus (needs) can nudge the parry window.

### Enemies (all original, tells 0.45–0.60 s, no blood)

Sizes and colours are Graphy 2's. The tell is data (`tell_s`), not code: wind-up state, then the strike.

| Name | Size | Tell | How to beat it |
|---|---|---|---|
| **Wickrunner** (a running oil-lamp on two thin bronze legs, no head, the wick is the face) | 0.65 m tall, 0.35 wide, 0.40 long | **0.45 s:** glass goes clear, wick leans, flame stretches ~12 cm along the coming path; then a 3 m dash-lunge | One light hit, or dodge: a missed lunge tangles its legs (pratfall). Packs of three. De-res into warm sparks |
| **Plinth Guard** (a walking section of column, shield-arm in a bronze clamp, carved wreath for a face) | 2.25 m tall, 1.10 wide at the shield, 0.70 deep | **0.60 s:** joints lock, gold ring lights on the shield rim, 0.2 m lean; then a 2.5 m shove. Stomp variant: both bronze feet light first | Turns slowly (circle it). Wreath inlay is the stagger point: 5 lights or 2 heavies; a perfect parry breaks the stance |
| **Banner Kite** (teal linen delta on a spar, long tail ribbons, bronze spear-beak) | 1.50 m wingspan, 0.35 body, 2.20 tail; flies at 2.5–3.5 m | **0.50 s:** cloth goes taut and a straight celadon ribbon `#3EE0C4` draws the stoop path in the air; then the dive | Dodge the ribbon line. 2 hits, or cut the tail and it flutters down and de-res. Two or three at a time; they can snag on a column |
| **Lampwell Seneschal** (mini-boss: wide bronze bell body, skinny armored legs, too-small helm, herald staff) | 3.20 m to the helm, 1.80 wide at the bell; staff reach 3.40 | **Tell A, 0.50 s (sweep):** bell rings once (visible electrum ring), staff tip draws a gold arc, then a 180° sweep. Safe: tight to the bell or inside the pool's inner lip. **Tell B, lamp-call, 0.55 s** (our proposal; Graphy gave no number): second ring, three Wickrunners spill from the colonnade | A perfect parry on Tell A staggers it: the helm slides over its "eyes" and it wanders ~2 s, opening two heavies. About 12 hits total. De-res into gold motes that refill the lamp-well. Log-out works mid-fight and the floor resets |

Floor flow: West Colonnade (3 Wickrunners), Stepped Channel (2 Plinth Guards, 2 Wickrunners), East Colonnade (2–3 Banner Kites), then the 22 m ring around the pool for the Seneschal. Loot: a cosmetic hilt wrap and a Lampwell stamp on the Dive board (bragging only, no power).

### Look of the floor

An ashlar court around a still lamp-well. It must not read as Harbor End, a purple arena, or anyone else's castle. Realistic PBR on a stylized-realistic palette, not toon.

- **Palette:** ashlar `#E6DFD0` (joints `#B7A990`), bronze `#B8864A`, electrum `#E8D6A0` (lit lips, tell rings, the false sun), celadon tells `#3EE0C4`, pool `#0B2E36`, banner linen `#3A7A74` / `#C9D6B8`. **No town coral** on architecture, no brick, asphalt, signs or window glow.
- **Plan:** 80 × 80 m court, colonnade inset 6 m, columns 8.5 m tall and 1.1 m thick, a **16 m** lamp-well at the centre, a 4 m dry channel east–west, a 5 m by 3.2 m bronze threshold arch, bronze lamp bowls every 8 m, 22 m mini-boss ring.
- **Lighting:** a **separate Dive environment** (do not reuse `ArtDirection.MOODS` or the town LUT). A **fixed false sun** `#F0E2B0`, energy 1.15, azimuth 210°, elevation 28°, `light_angular_distance` 0.35°; sky ambient `#5E7A7C` energy 0.35; exposure ~0.85 of town noon; `SOFT_HIGH` shadows; a new 17³ Dive grade (cool teal-green shadows, electrum highlights, saturation ~0.95).
- **Fog:** depth fog from **18 m to 70 m** (town starts at 140 m), colour `#1A3C40`, density ~0.012; volumetric only on High (0.008).
- **Sky:** a still gradient (zenith `#3A5A62` → mid `#7A8A78` → horizon `#E8D6A0`), no town clouds, a few steady "lamp-stars".
- **Transitions:** enter **2.0 s** (sit, exposure crushes to a cream seam, electrum ring "surface break", false sun blooms, camera eases to the 3.8 m arm); exit **1.6 s**, the same in reverse, back in the seat at the current town time. Never a loading logo.

---

## Party rules

- The party is **classmates Jules befriended**, and it exists **only inside the Dive**.
- Day 2: **Wren*** joins Lampwell Threshold **only if** `id_choice == return`. Kept or sold: Jules runs it solo. No substitute partner.
- Wren*'s avatar is match-scoped: it tags Wickrunners, stays out of the Seneschal's sweep, cheers at the lobby clock. It never tanks for Jules and never follows him in town before or after.
- Later days: one `party_eligible` flag per classmate. Ione, Mara and Bram are not classmates for this. Theo* waits for a later invite.
- Class learning decides **Jules's** skills; a partner never copies his skill.

---

## The day summary

Plays after sleep is confirmed (bed, or the last-bus fade), before the save writes and the clock rolls to 07:00. It is the only regular place the meter names appear. One playful line allowed, no lecture, no grade. Follows `DAY_SUMMARY_MOCKUP.png`: one column, paper cards on a dim night ground.

| Band | Contents |
|---|---|
| Header | Weekday small, **"Day 2"** in serif, "You turned in at 11:52 PM", a small round Jules portrait top right |
| Meter card | "Today's shift": a 2-axis diamond (Kind top, Cold bottom, Rule-keeper left, Rebel right), a ghost mark at this morning's point, a gold arrow to tonight, one italic quiet line (for example "Mara noticed you waited."), then the deltas in pole terms ("Kind +1  Rule-keeper +1") |
| People you saw | One row per person: portrait, name, one short beat ("Cafe counter, then the last bus.") |
| Ledger card | **Money** left (`$16 from $20`, line items such as "Latte debt, paid −$4"). **Time** right: the awake span, one bar split into **Class, Town, Dive, Travel, Open**, a legend with durations, and a short Dive note ("Dive was the Training Room, 12 min.") |
| Action | Full-width **Wake up** button (gold label on `#2B2A33`) |

Style: Plex Serif title, Inter body, Plex Mono for money and times; paper `#F4EFE6`, ink `#1C1B1A`; poles Kind `#C9A227`, Cold `#5A6E80`, Rule `#4A6B62`, Rebel `#C4844A`; gold `#FFCC40` only for the arrow, button label and today mark. **No coral on this screen**, deltas never red-for-bad. Desktop: the same column at 420 dp, dimming the 3D scene behind it. Scroll if a long day adds people.

**One change you can see the next morning** (driven by `id_choice`, at 07:00, no cutscene):
- *Returned:* Wren* waits at the College Hill stop with a thank-you bun from June*'s; the "found" notice is gone from the Commons board.
- *Kept:* a handwritten "lost student ID: headphones, orange hair" poster is up; Wren* searches the quad bench and does not wave.
- *Sold:* the poster is up, an Icarus member nods at the Rec steps ("you know where we are"), and Wren* is stuck at an "ID needed" side door at Annex B, not joking about it. Play it straight; no lecture.

Data the summary needs (all collected during the day, see Save fields): the meter snapshot at wake and at turn-in plus the day's `meter_log` reason; `people_log` rows; `money_log` rows; `time_log` minutes per category; the wake minute and the turn-in minute.

---

## Save fields

Day 2 bumps `GameState.to_dict` to **version 3** (old v2 saves load with defaults; no meter jump from Day 1 flags). Phase 1 adds `home` and `needs` as **version 4** (defaults on load), so the basement spec's own "bump to 3" is satisfied by one shared bump, not two.

| Key | Type | Default | Meaning |
|---|---|---|---|
| `kind_cold` | int | 0 | −3 Cold … +3 Kind |
| `rule_rebel` | int | 0 | −3 Rule-keeper … +3 Rebel |
| `meter_log` | array | `[]` | `{day, deed, d_kind, d_rebel, reason}` for the summary and for people who remember |
| `day_meters` | dict | `{}` | `{wake: [k, r], turn_in: [k, r]}` for today's shift |
| `energy` | int | 100 | 0–100 |
| `dive_skills` | array | `[]` | `"rise_step"`, `"rise_step_long"` |
| `party_eligible` | array | `[]` | NPC ids, for example `"wren"` |
| `id_choice` | string | `""` | `""` / `"return"` / `"keep"` / `"sell"` |
| `day2_step`, `day2_done` | int, bool | −1, false | Day 2 chain, same pattern as Day 1 |
| `heard_second_verse` | bool | false | Clayborn* linger |
| `practicum_done` | bool | false | Bram's +1 credit briefing |
| `bram_floor1_ok` | bool | false | Supervised exception granted (cleared once FULL DIVER) |
| `people_log` | array | `[]` | Today's `{npc, beat}` rows |
| `money_log` | array | `[]` | Today's `{label, delta}` rows |
| `time_log` | dict | `{}` | Today's minutes: `class, town, dive, travel, open` |
| `wake_minute` | float | 420 | When the awake span began |
| `summary_pending` | bool | false | Set on sleep, cleared after the sheet |
| `dive_best.lampwell` | int | 0 | Inside the existing `dive_best` |

Existing `flags` (`credits`, `credit_keys`, `classes_done`, `dives`, Day 1, railing, hearing) and `rel` stay as they are.

---

## Peyton's Day Two seeds, used or dropped

C12 is treated as answered: Day 2 continues the Harbor End town loop; the basement fix-up is Phase 1.

| Seed | Decision | One-line reason |
|---|---|---|
| **S1 Office hours (Izack)** | **Use** | Cheapest wrapper for MATH 98, a retry and a linger; Peyton ranked it first |
| **S2 Guest lecture** | **Drop** (defer) | Needs a hall and repeats a Hearing question this slice doesn't need |
| **S3 Tabletop night** | **Drop** (defer) | The evening is the Dive; keep it as a later Thursday hangout |
| **S4 Driver's name ledger** | **Drop** (defer) | Wants the Hearing done first; the ID quest is this slice's town choice |
| **S5 Clayborn*'s second verse** | **Use, optional afternoon linger** | Cheap, teaches "stay and listen", ticks Kind; hummed or instrumental, no paid voice tool |
| **S6 Lantern Night** | **Drop** (defer) | A week-ending festival; waits on a calendar date |

---

## Day 2 vertical slice: build steps

**Play order:** morning MATH 98 → afternoon free roam including the dropped ID and the optional second verse → optional Bram practicum → evening Lampwell Threshold (Wren* joins only on return) → last bus or walk, sleep, day summary → one visible change next morning.

Rules: back up `godot_slice` first; change nothing outside it. Take the six fixed-camera looks-pass shots (Cafe Row stop, bedroom, quad, classroom, Dive Lab, Cedar Ridge) plus the ID on the ground, Lampwell mid-floor and the summary sheet. Record low and medium frame times before and after; **medium no more than ~10% slower**. All checks stay green; add smoke for the new path.

### Art dependencies from Graphy 2, with greybox stand-ins

Build with the stand-ins; swap when the real asset lands. None of these block the code.

| Art asset (Graphy 2, in `art-work/`) | Needed for | Greybox stand-in until it lands |
|---|---|---|
| Additive pose clips `pose_kind`, `pose_cold`, `pose_rule`, `pose_rebel` on `jules.glb` | Posture tells | Code-driven bone offsets with Graphy's degree table (see Step B) |
| Wear masks and three mesh toggles (`bead_strap_l`, `lace_loose_r`, `cuff_roll_l`) and a 4×4 sheet | Clothes tells | `wear_kind` / `wear_rebel` shader params that darken or lighten the hoodie albedo; toggles as hidden empties |
| Dive avatar coat/plate kit and four 2K quadrant glow masks | Avatar glow | The hero model with a tinted emissive seam strip per quadrant colour |
| Lampwell Threshold floor kit (ashlar, columns, bronze lamps, pool, arch, banners, skydome and 17³ LUT) | The floor | Box columns and a disc pool in the palette colours; plain gradient sky; the fixed false sun |
| Wickrunner, Plinth Guard, Banner Kite, Seneschal meshes, materials, tell and de-res clips | Enemies | Primitive stand-ins at the exact sizes in the table, with a colour pulse as the tell |
| Day-summary Control art (card nine-slices, diamond, icons) | The sheet | Plain `StyleBoxFlat` cards with the mockup's colours and fonts |

### Step A: state, meters, energy, summary data

- `scripts/game_state.gd`: version 3, the new keys, defaults on v2 load, clamp helpers `add_meter(axis, delta, reason)` (daily cap 2 per axis), `add_energy`, `log_money`, `log_person`.
- New `scripts/meters.gd`: step to look parameters (posture scale, wear params), reaction queries (greeting tag, price delta, clique offer), the quadrant from the two steps.
- No meter HUD. Energy label only below 40 or when a Dive is offered. The looks-pass text rules stand (one top-left status line, one objective card).
- New `time_log` accumulator in `main.gd` `_process` (class if `academy.in_class`, dive if `dive.active`, travel if on a bus or the board, town while visiting or working a place, open otherwise).

**Accept:** a v2 save loads; v3 round-trips; deeds clamp at ±3 and ±2 a day; Day 1 still completes; no meter text appears anywhere in town.

### Step B: posture and wear layers (engine side of Graphy 2's look)

- v10 deliberately has no AnimationTree. Do the pose layers as a `SkeletonModifier3D` after the AnimationPlayer: additive rotations on `spine_01..03`, `neck_01`, `head`, `clavicle_l/r`, scaled by `|step| / 3`, summed across both axes, chest-fold clamp ~10°. Use `idle_relaxed` mix and arm-swing scale from the formulas above. Keep locomotion speeds untouched.
- Swap in Graphy's baked `pose_*` clips later if the offsets look stiff.
- Wear: a shader param pair on the hoodie, jeans, shoes and cap materials plus the toggle empties.

**Accept:** at steps ±3 both axes visibly change idle, walk and talk; the two layers add and clamp; locomotion foot-slide checks (v10 MOVE checks) still pass; event outfits override.

### Step C: morning class (MATH 98) and office hours

- `scripts/academy.gd`: class `math98` (10:00–10:50, room `lecture`, Izack, kind `math98`), +1 credit on a pass, writes `dive_skills`.
- New `scripts/math_class.gd`: Lesson 2 items drawn from `lessons/math98/` (reference, no second copy); skip-with-a-small-cost path; laurel-leaf mistakes, no game over.
- Izack's lingerable office after 10:50 (`choice_menu.gd` linger pattern); `visited_izack`.
- Day 2 objective: "Morning class: MATH 98, Lecture Hall 101."

**Accept:** the class pauses the clock and ends at 10:50; pass, fail and skip all leave the evening open; pass writes `rise_step`, fail or skip writes `rise_step_long`.

### Step D: the dropped ID (afternoon town choice)

- New `scripts/day_two.gd` (mirror `day_one.gd`): starts when `day1_done` and `clock.day >= 2`.
- Prop: Wren*'s ID on the path between Lecture Hall 101 and the quad (focus label only when Jules looks at it). Three options, no default: **Return it** (to Wren* on the bench, else the Commons lost-and-found), **Keep it**, **Sell it to Icarus House** (a smug sophomore near the Rec after 13:00, $10).
- Wren* stays on her own schedule; Jules has to find her.
- Optional: Clayborn*'s second verse at the Cafe Row stop.

**Accept:** all three paths write `id_choice`, move meters per the table, are idempotent (the card is gone), and only `return` sets `party_eligible: wren`. Selling awards nothing but $10.

### Step E: Lampwell Threshold (Dive environment, combat, tells, party)

- `scripts/dive.gd`: register a Dive world `lampwell` (Aethermoor floor 1), gated by the supervised-floor rule above. Rig menu line: "Aethermoor · Floor 1: Lampwell Threshold (Bram's supervised floor)". Pulse-tag worlds untouched. Log-out spends **45 minutes and 30 energy**.
- New `scenes/dive_lampwell.tscn` + `scripts/dive_env_lampwell.gd`: **its own WorldEnvironment and fixed false sun**, the 18–70 m fog, still sky, and the 2.0 s enter and 1.6 s exit transition. Built far away like the other arenas; outskirts hidden for the run.
- New `scripts/dive_melee.gd`: third-person camera (spring arm 3.8 m, fov 58, pivot 1.45), the move table, parry window, Rise-Step, hearts, flicker-out, wrist clock, Dive Focus.
- New `scripts/dive_enemies.gd` with `data/dive_enemies.json`: per enemy `{size, tell_s, strike, hp}`; one shared telegraph state machine (idle → tell for `tell_s` → strike → recover), so timing is data. Seneschal has two tell entries.
- Party: if `party_eligible` has `wren`, spawn her match-scoped avatar at the lobby; despawn on log-out.
- Avatar glow: `meters.gd` quadrant → seam colour, pulse and pattern on the stand-in strip.

**Accept:** the supervised floor opens at 1 or more credits after the class and does not unlock Neon Joust, the Range or the old Aethermoor arena. Each tell is between 0.45 and 0.60 s (a test reads `dive_enemies.json`). Parry window 0.22 s, dodge i-frame 0.28 s, both Rise-Step cooldowns (12 / 18 s) tested. Wren* present only on return. Solo and party clears both work. Log-out at any time; flicker-out never ends the run; the 23:45 can be missed only by playing late.

### Step F: night, summary, tomorrow morning

- `beats.gd` sleep path: set `summary_pending`, show the summary, then save.
- New `scripts/day_summary.gd`: builds the one-column sheet from `day_meters`, `meter_log` (strongest deed's reason), `people_log`, `money_log`, `time_log`, wake and turn-in minutes. The time bar's slices sum to the awake span (wrap long text, never overflow). Wake up → save → next day's spawn at 07:00.
- Morning hook by `id_choice` (see The day summary).
- Weekday helper: `weekday = (day - 1) % 7` with Day 1 = Monday (so Day 2 reads "Tuesday", as in the mockup).

**Accept:** sleep always shows the sheet once; the meter diamond and quiet line match the day's deeds; the bar sums to the span; the morning hook matches the choice and survives a reload.

### Step G: checks, benches, shots, exports

`hbt_checks.py --with-godot` green; low and medium benches (outskirts on and off) against the pre-change baseline; High measured only on a real GPU. Rebuild private exports after checks.

### Files to add or change

**Add:** `scripts/day_two.gd`, `scripts/meters.gd`, `scripts/math_class.gd`, `scripts/dive_melee.gd`, `scripts/dive_enemies.gd`, `scripts/dive_env_lampwell.gd`, `scripts/day_summary.gd`, `scenes/dive_lampwell.tscn`, `data/dive_enemies.json`, optional `data/math98_day2.json`.
**Change:** `scripts/game_state.gd`, `scripts/academy.gd`, `scripts/dive.gd`, `scripts/beats.gd`, `scripts/main.gd`, `scripts/hero_model.gd` (pose modifier hook), `scripts/town_roster.gd` (Wren* morning-after spots, an Icarus loiterer), a new `v11_demo.gd` for shots.
**Do not change:** pulse-tag feel, Day 1 beats, outskirts foliage, agentic NPC defaults, Graphy 2's hero meshes.

---

## Later phases (after the Day 2 slice)

Issac's direction: "like Sims, Skate, GTA, and Bully", on top of the choices that shape you and the full-dive sword world, all as our own features. Order is chosen so each phase supplies a system the next one spends: needs and energy first, because every later phase costs energy.

### Phase 1: Life sim and the basement home

- **Goals:** Jules has needs that pull at him (Energy, Hunger, Social, Fun), people with real memory, and a basement he cleans, builds and decorates piece by piece.
- **Systems:**
  - `needs.gd`: the four needs, decay, moodlets, Dive Focus and the Dive cost rules above. Objects advertise what they restore (fridge, bed, bench, arcade); a placeholder Sims-style scoring picks among places already on an NPC's own schedule; Jules has no auto-pilot.
  - Relationships with memory: extend `rel` with a few remembered facts per person (`pinned_firsts`, last favor, last slight); the agentic addon (opt-in) can read them; schedules are never edited.
  - **Basement home** (`docs/research/basement_home_system_spec.md`): 12 zones, Condition and Comfort, Favors, 8 stages, Handiness, friendly inspections. Build Stage 1 (Muck Out) first as that spec says, then 2 and 3. Sleep score → morning Energy cap. Furniture comes from `data/dorm_items.json`; GLoot (see the shortlist) can hold materials.
- **Reconciling with the spec:**
  - Save: the spec's `home` section ships in version 4 with `needs`; defaults on load; spec's "bump to 3" is already covered.
  - Calendar: the spec needs a weekday for Thu–Sat party nights; reuse the Step F helper.
  - Where he sleeps: Jules's bed over the laundromat remains his home until Stage 1 passes; then the basement bed becomes a save point and the sleep source. (Open question: which story gate opens the basement.)
  - People: the spec's Ski, Amari and Holland (and RA Dana, Pell, Trey placeholders) are not in the town yet; Theo* can stand in as Stage 1's inspector until they are added.
  - Currency: Favors are a third currency beside $ and credits; keep them on the phone's Home page only.
  - Naming: the spec's `Comfort` is a room score; the needs list has no Comfort need.
  - Tone: spec jokes are first drafts; keep them PG, grounded, Fable-ish.
- **Depends on:** Day 2 slice (energy, summary data); Graphy 2's room dressing, stage props; the `needs`/`drives` model already in `addons/agentic_npc`.
- **Rough scope:** **L**. About 8 to 10 build steps: needs (2), memory (1), basement Stages 1 to 3 (4 to 5), phone Home page (1), checks and benches (1).

### Phase 2: Skating

- **Goals:** the board Jules drops with Q becomes a real system: tricks on the right stick or mouse flicks, grinds, manuals, ragdoll bails, named spots, and filming a line for a clip.
- **Systems (extend `player.gd`; ollie, grind, manual, bail, carry/drop already exist):**
  - **Flick input:** right stick or a mouse flick (direction + speed) picks the trick (ollie variants, flip, shove-it); a held modifier adds a grab. A skate-specific camera comes from Phantom Camera (see shortlist).
  - **Scoring and lines:** points per trick, combo multiplier, and a "line" = three or more tricks, grinds or manuals without a bail.
  - **Spots:** `SkateSpot` markers with a name and a target line: Cafe Row ledges, Hill Stairs, Ferry Landing rail, Mill Square planters, the quad bench. Kip* skates the plaza on his own schedule and never follows Jules.
  - **Ragdoll bail:** Godot's built-in `PhysicalBoneSimulator3D` on the MakeHuman rig, with a get-up; no gore.
  - **Filming:** a Film button starts a 10 to 30 s ring buffer of the player's transform and animation; stopping it replays the line through a camera cut and saves a clip. Rewards: Fun, money, respect with skaters.
  - **Needs link:** skating adds Fun, costs Energy; trespass spots feed Phase 3 heat.
- **Depends on:** Phase 1 needs (Fun, Energy); the shortlist's Phantom Camera; Graphy 2's trick and bail animation clips.
- **Rough scope:** **M**. About 6 build steps.

### Phase 3: Open city, heat and side jobs

- **Goals:** a bike, the bus (exists), a scooter, and later a beat-up car (Moss*'s salvage yard). A **heat level** when he breaks rules, with campus security and town police that cool off over time, plus side jobs.
- **Systems:**
  - **Transport:** bike and scooter as variants of the board controller (speed, no tricks); the bus stays as is; a beat-up car on Godot's `VehicleBody3D` or the shortlist's Easy Vehicle Physics, on roads from Road Generator. Traffic on lanes. Travel costs a little Energy or Fun, never a game over.
  - **Heat (original, PG):** four levels, **Calm, Noticed, Watched, Pursued**. Heat rises from **pranks and trespass** (after-hours rooftops, locked quads, banner swaps, chalk gags) and never from violence. Security (campus) and constables (town) are NPCs with schedules; they warn, follow a **patrol** (never Jules himself outside a witnessed incident), then escort him home. Being caught costs a small fine ($), 30 minutes and a Rule-keeper nudge. No jail, no weapons, no injuries. Heat cools by 1 level per 20 in-game minutes out of sight, faster at home.
  - **Pranks:** the source of heat and of clique standing (Hermes House loves them). Each prank is a short minigame with a witness check; punching up (a smug donor banner) is fine, punching down costs Kind.
  - **Side jobs:** courier on board or bike, flyer runs for the cafe, Dot*'s laundromat shifts, Gus*'s ridership clipboard. Each pays $, costs Energy, may raise Social or Fun, and runs on a shift window so it competes with the evening Dive.
- **Depends on:** Phases 1 and 2; Road Generator, a vehicle addon or `VehicleBody3D`, LimboAI or Beehave for patrols; Graphy 2's vehicle, security and prop art.
- **Rough scope:** **L**. About 9 to 12 build steps.

### Phase 4: School depth, cliques and Dive floors

- **Goals:** the school loop (schedule, cliques, pranks already in) gets depth, and the Dive grows past floor 1.
- **Systems:**
  - Cliques: the four campus houses on the banners (Hermes, Knights of the Keyboard, Athena, Icarus) with invitations driven by the meter quadrants and the heat/prank record; perks are small (a discount, a seat, an invite), never power.
  - More classes mapped to Dive skills (MATH 98 lessons beyond slope; Python and Workshop machines as gadgets).
  - Aethermoor floors 2 and 3 (FULL DIVER), a party of two, more loot and mini-bosses, each original.
  - Optional: Hearing v2 (evidence cards).
- **Depends on:** Phases 1 to 3; the license ladder; Graphy 2's floor kits.
- **Rough scope:** **L**, ongoing, in slices.

---

## Performance and art

### Look target

Realistic, "like GTA 4 or better", Godot 4.7 Forward+. This **supersedes** the looks-pass idea of a toon or outline shader. Unity comes from lighting, materials, scale and a dense street. Keep what `day_night.gd` already has (AgX, sky ambient, depth and height fog, SSAO; on full High: SDFGI at 3 cascades, SSIL, SSR, thin volumetric fog). Add as art lands: PBR CC0 materials and HDRIs (Poly Haven and ambientCG, see `docs/research/open_source_addon_shortlist.md`), and a denser town. The Day 2 slice should not fight that goal.

### Dive look

Lampwell Threshold is stylized-realistic: PBR ashlar and bronze on a fixed false sun, with glow only on seams, tell rings and the key ribbon. Materials: ashlar roughness 0.72–0.88, bronze 0.28–0.45, pool 0.06–0.12 with a 4 s, 8 mm breath, celadon veins emission 0.20. Its own environment scene keeps the town LUT and moods out. The fixed sun lets the court's lighting be baked on High if real-time is too heavy.

### Hardware and budgets

| Tier | Who it is for | Rule |
|---|---|---|
| **High** | Issac's laptop, **GTX 1660 Ti, 6 GB** | Target 1080p at 30 fps as the floor, 60 as a stretch once measured on that machine. Watch the 6 GB cap (texture size, SDFGI). Hide the outskirts during a Dive. |
| **Medium** | The box's software renderer, weaker laptops, capture | **No more than ~10% slower** than the pre-change baseline. No High-only effects sneaked in. |
| **Low** | Web, old machines | No new cost spikes. |

The software renderer is **low and medium only**; lavapipe High numbers must never be quoted as the 1660 Ti figure. The Dive floor's 18–70 m fog keeps its draw distance short; enemies are few and instanced; the summary sheet is 2D.

### Human models, animation and mocap

Jules, Mara and Theo (MakeHuman rig) and Graphy 2's clips stay the default. **Any new realistic human, animation library or mocap source needs Issac's license approval before it is imported.** Candidates (verified or flagged in `docs/research/open_source_addon_shortlist.md`): Quaternius's CC0 Universal Animation Library (sword combos, parkour), characters authored in MPFB2 with only its bundled CC0 assets (the GPL add-on never ships), and Mixamo (not an allowed license, needs Issac's decision). Nothing is imported until he says yes.

---

## Open questions for Issac

### Resolved (Issac approved all 12 defaults, Dec 5, 2026)

| # | Question | Resolved answer |
|---|---|---|
| 1 | Meter names | Internal keys `kind_cold` and `rule_rebel` (Graphy 2's art-side names). The player only ever sees Kind / Cold and Rule-keeper / Rebel, and only on the day summary. |
| 2 | Who drops the ID | **Wren*** (placeholder name stays). |
| 3 | Buyer for a sold ID | Icarus House. Selling is punching down; keep it PG and smug, not cruel. |
| 4 | License path | CADET stays 3 credits and FULL DIVER 6. Day 2's floor is Bram's supervised exception (≥ 1 credit and the class attended); the optional practicum reaches CADET; clearing it unlocks nothing else. |
| 5 | Melee camera | **Third person** (arm 3.8 m, fov 58). First-person only in the transition blink. |
| 6 | MATH 98 | The Day 2 morning objective at 10:00; Python 08:30 stays optional; never gates the story. |
| 7 | Keeping the ID | A Cold beat only in the slice (no later use built). A late return can be a later hook. |
| 8 | Meters on the HUD | **No.** Day summary only; in town they show through posture, clothes and the Dive glow. Range −3…+3. |
| 9 | Energy visibility | Only when below 40 or when a Dive is offered. |
| 10 | Day 1 choices and the new meters | Mentioned on the first summary as remembered deeds, **not** scored. |
| 11 | Human models and mocap | Stay with the in-house rigs and Graphy 2's clips; nothing new imported without his license approval. |
| 12 | High target | 1080p / 30 fps on the GTX 1660 Ti, 60 as a stretch. |

### New questions raised by this version

1. **Phase order:** life sim, then skating, then open city and heat, then school depth. Is that the order you want?
2. **Basement gate:** which story moment opens the basement (the spec says "after Section 11"), and may Theo* stand in as the first inspector until Ski and the frat house exist?
3. **Heat names and consequences:** are Calm / Noticed / Watched / Pursued, with a fine, lost time and an escort home (no jail, no violence), the right level of consequence?
4. **License approvals** (from `open_source_addon_shortlist.md`): Quaternius's CC0 animation library, MPFB2-authored characters with CC0 assets only, Mixamo (not allowed by default), and crediting CC-BY items.
5. **The "Open" slice on the summary bar:** this plan reads it as unscheduled roaming time (Town = visits, errands and jobs). Confirm with Graphy 2.
6. **Clique mapping:** Kind + Rule → Athena, Kind + Rebel → Hermes, Cold + Rule → Knights of the Keyboard, Cold + Rebel → Icarus. Keep or change?

---

## Sources this plan is grounded in (team docs, not other games' content)

`godot_slice/scripts/` (`game_state.gd`, `day_one.gd`, `academy.gd`, `dive.gd`, `day_night.gd`, `beats.gd`, `player.gd`, `hero_model.gd`, `addons/agentic_npc/`), `godot_slice/docs/v8_academy_status.md`, `v9_status.md`, `v10_status.md`, `docs/lore/lore_and_tone_bible.md`, `docs/designs/white-hat-black-tricks-design-doc.md`, `docs/research/day_two_content_plan.md`, `docs/research/basement_home_system_spec.md`, `docs/research/sims_skate3_zomboid.md`, `lessons/math98/game_hooks.md`, `art-work/proposed_for_gamer_grok/core_loop_visuals/CORE_LOOP_VISUAL_NOTES.md` and `DAY_SUMMARY_MOCKUP.png`, and `godot_slice/docs/research/open_source_addon_shortlist.md`.
