# First Playable: Gameplay Research Brief

**Research and planning only.** This file changes nothing in the game. It's for Gamer Grok, who owns `godot_slice/`, and it covers the gameplay phase of Issac's build order: graphics first, then gameplay, then story.

Written by Peyton on 4 December 2026. All web sources were accessed 4 December 2026 (PT). Citations use MLA 9. **Verified** means I opened and read the source, or read the code on this box myself. **Unverified** means I couldn't confirm it, or it's my own design suggestion.

## The tone: fun first, with Fable-style humor

Issac's direction: the goal is **fun**, and the humor should be playful and a little ridiculous, like *Fable*. He loves Greek gods, adventure, sci-fi and knights, so those show up below as jokes and flavor, never as edgy, dark-arts styling.

What *Fable II* actually does (verified): it has a "Chicken Kicker" achievement for kicking a chicken a good distance, plus a "Show-off" achievement for impressing a villager with a perfect expression. Its expression wheel includes silly default gestures like Point & Laugh, Chicken, Dance, Victory Arm Pump and Fart (TrueAchievements, "The Chicken Kicker"; TrueAchievements, "Expressions & Dog Tricks"). Both are community sites, but they agree with each other.

**One cheap system that pays off everywhere (my suggestion):** a small **expression wheel** for Jules with about 6 gestures: Thumbs Up, Point & Laugh, Victory Pose, Heroic Salute (knight-style), Dramatic Bow and Shrug. NPCs react to them using the `qualify()` rapport code that already exists. Every piece below uses it. Size **S** (`PersonModel` already has `gesture()` and `punch()` poses).

## What I read and what's already built

- **Design doc MVP scope** (`docs/designs/white-hat-black-tricks-design-doc.md`, plus `.v5.md`). Both list the same five slice pieces. The newest file only adds one line: Dive mode and the region map wait until after the slice (verified with a diff). **Watch out:** the MVP text still says the slice is "in Unreal Engine 5.8" and names Motion Matching, Control Rig and Chaos. The real slice is Godot 4.7 in `godot_slice/`. Treat those Unreal names as "the feel we want," not as tools to use. I've flagged that for the canon-conflicts list.
- **`docs/research/*.md`:** the look guide, town map, Bullworth map, PANLINE and Mirror's Edge, Sims/Skate 3/Zomboid, the real and VR worlds, Jules's room and the purchase props. This brief reuses their rules: no punching down, townspeople never follow Jules, sandbox-only tools, and fun rather than gloomy.
- **The code already has a rough version of all five pieces** (verified by reading `godot_slice/scripts/`):

| Piece | Already in the code | File |
|---|---|---|
| Moving day | 69-second intro cutscene (`intro.tscn`); couch choice with "Keep wrestling" mash bar vs. "Sit and meet him"; the landing hangout you leave whenever you want; flags `couch_choice`, `latte_bet`, `athletic` | `intro.gd`, `beats.gd` (`start_couch_choice`, `_wrestle_tick`, `_hang_landing_tick`) |
| Python lab | In-world terminal with code editor; `lab` / `submit` / `transit` commands; HTTP bridge to CampusOS on port 8765; `/lab/submit` grader; `TOOL UNLOCKED: harbornet_transit_log_parser` | `terminal.gd`, `campus_bridge.gd`, `campus_os/server.py`, `labs/last_bus_lab.py`, `campus_os/transit.py` |
| Cafe-steps fight | Tanner* vs. Pip*'s bag; 3-heart fight with wind-up, dodge, knockback; three endings that change standing and Mara's rapport | `beats.gd` (`_railing_tick`, `_fight_tick`, `_resolve_railing`) |
| Last-bus essay | Bus loop with six stops; last bus dwells 23:42–23:45; ride; fixed-clock workshop 10:00–11:00 with an essay editor; keyword feedback (`count`, `clipboard`, `sensor`…) | `bus_loop.gd`, `beats.gd` (`_start_ride`, `workshop_start`, `workshop_done`), `terminal.gd` (essay mode) |
| Hanging out | Lunch with Mara at the window table; Theo* on the landing couch; "[E] get up (whenever you want)"; per-NPC `rel` records with one visit counted per shift; `withdrawn()` boundary | `beats.gd` (`_lunch_tick`), `game_state.gd` (`qualify`, `r`) |

**Not built yet (verified missing):** the essay **hearing** (no "hearing" anywhere in the Godot scripts), interviewing the driver as a real interview, revising after the hearing, an expression wheel, unpacking the move, and a hangout menu beyond sitting and listening. So the gameplay phase is mostly **deepening** what's there, not starting over.

---

## 1. Moving day

**What the player does:** Jules hauls boxes and the ugly green couch (stamped PROPERTY OF HARBOR COMMUNITY COLLEGE) into the laundromat building. The couch jams on the landing. You wrestle it up, or sit with Mara and Theo*. Then you unpack a few boxes into Jules's room, and each item you place tells a little about him.

**Reference mechanics:**
- *Unpacking* (Witch Beam): you pull belongings out of boxes and fit them into a new home, with "no timers, meters or scores," and learn the character's story from their items (Witch Beam). **Verified.**
- *Fable II* expressions: a silly gesture gets a reaction from whoever's watching (TrueAchievements, "Expressions & Dog Tricks"). **Verified** (community guide).

**Build it in Godot (pseudocode):**
```
# reuse: beats.gd couch choice + wrestle bar (keep as is), intro.tscn
# new: res://data/move_boxes.json
[{ "box": "desk_box", "items": [
    {"id": "pavilion_laptop", "slot": "desk_top", "flavor": "Still has the dorm sticker."},
    {"id": "greek_mug", "slot": "desk_left", "flavor": "ZEUS. Mug of Thunder. Holds 12 oz of lightning."} ]}]

MoveBox (StaticBody3D + Area3D) -> interact(): open, list its items
Slot (Marker3D with a 'slot_id') -> glows when you're holding an item that fits
on place(item, slot): item.reparent(slot); state.flags["unpacked"] += 1; toast(item.flavor)
when every slot is filled: state.flags["moved_in"] = true
# Jules's room slots line up with docs/research/dorm_purchase_props_spec.md
```
**Done test:** On a new save you can either wrestle or sit (both still set `couch_choice`), place at least 5 items into glowing slots, see each item's joke line, and the room stays the same after you save and reload.

**Effort:** **M** (the couch is done; unpacking is new but simple).

**Where's the funny:** The wrestle bar gets an epic choir sting, and the toast reads "HERCULES' 13th LABOR: THE COUCH." There's a cardboard knight helmet in a box that Jules can wear for the rest of the move, and Theo* salutes it. Theo*'s soda handoff is a slow-motion "offering to the gods" moment.

## 2. The Python lab on Jules's PC (CampusOS)

**What the player does:** At Jules's PC, open "Intro to Python: Does the last bus run empty?", write a short function that counts riders from fictional logs, and submit it. Pass, and you unlock one tool, the HarborNet Transit Log Parser. That tool then turns up clues for the essay.

**Reference mechanics:**
- *Hacknet*: real UNIX-style commands in a terminal, and guidance from in-world emails so beginners can follow without "dumbing down" (Team Fractal Alligator). **Verified.**
- *Uplink*: you earn by finishing contracts and spend it on better software and tools, which loops into tougher jobs (Introversion Software). **Verified.** Here, the "upgrade" is a tool you unlock by learning, not by buying.

**Build it in Godot (pseudocode):**
```
# reuse as is: terminal.gd (lab/submit/transit), campus_bridge.gd, labs/last_bus_lab.py, campus_os/transit.py
# add: a lab-brief "email" and a hint ladder
res://data/labs/last_bus.json
{ "id": "last_bus", "title": "Does the last bus run empty?",
  "brief_from": "Prof. Ada* (CS 101)", "hints": ["Loop over rows.", "Skip SENSOR=DROP rows.", "Compare to the CLIPBOARD count."],
  "unlocks": "harbornet_transit_log_parser" }

terminal: "mail" -> shows the brief; "hint" -> next hint (track hints_used, no penalty)
on bridge.finished("lab", ok, data): if ok -> state.flags["tools"].append(unlock); play the unlock sting
# Keep the grader's real checks in Python; Godot only shows the results.
```
**Done test:** With CampusOS running, a correct solution prints TOOL UNLOCKED and `transit` then works. A wrong one shows which check failed, plus a hint. With CampusOS off, the terminal says "CampusOS offline" instead of freezing. No real network calls (already true in `campus_os/sandbox.py`).

**Effort:** **S** (the core loop already works; this is polish).

**Where's the funny:** The unlock screen is a sci-fi "NEW ARTIFACT ACQUIRED," with a Greek-style name in small print: *"Hermes' Ledger (a.k.a. transit log parser)."* Each hint comes from a different joke "oracle" in the CampusOS help, like "The Oracle of Delphi says: skip the DROP rows." No edgy hacker-skull styling: the terminal stays clean coral and gold.

## 3. The cafe-steps fight

**What the player does:** Tanner*, a senior, hangs first-year Pip*'s bag on the cafe railing. Jules picks one of three: punch up (a short fight), walk away, or pile on. Each choice changes how first-years, seniors and Mara treat him.

**Reference mechanics:**
- *Bully*: lock onto a student and greet them nicely or rudely, block and grapple, and the ever-present danger is getting outnumbered. Gym class also teaches new moves (Gerstmann). **Verified.**
- *Yakuza 0*: grab things around you, like bicycles and sign posts, for big combo moves (Sega). **Verified** (from the store page).

**Build it in Godot (pseudocode):**
```
# reuse: beats.gd _railing_tick/_fight_tick/_resolve_railing (3 hearts, wind-up, knockback)
# add: a taunt step before the fight, one environment move, and a "beg off"
FightState: TAUNT -> BRAWL -> RESOLVE
TAUNT: pick a line from res://data/taunts.json ({"knight": [...], "greek": [...]}); if Jules is athletic, the senior flinches
BRAWL: existing loop + "grab" near a cafe chair or A-frame sign (Area3D 'prop_grab'): next hit = 2 damage, comic prop bounce
       Tanner at 1 heart -> option: "Let him yield" (honorable end = punch_up, +1 Mara rapport)
RESOLVE: existing _resolve_railing(i)
```
**Done test:** All three endings are reachable. Punching up never works on Pip* (no punching down). The grab move deals double damage once per prop. A fight can't soft-lock (he yields, or the fight ends within 60 seconds). Flags save and load.

**Effort:** **M**.

**Where's the funny:** Knightly trash talk on both sides. Jules: "Unhand the satchel, foul knave!" Tanner*: "Did you just call me a KNAVE?" The A-frame menu sign becomes a shield for one hit. When Tanner* yields, he drops to one knee like a defeated knight, and Pip* "knights" Jules with a baguette. Fable-style: once it's over, pigeons on the steps scatter in a cartoon burst, and Point & Laugh at Tanner* gets a red-faced reaction.

## 4. The last-bus essay

**What the player does:** Gather evidence about whether the last bus is "empty." You can ride it at 23:45, interview the driver Gus*, or run the unlocked parser. Write the essay during the fixed-clock workshop. At a short campus hearing, you present the evidence you actually found, then get one chance to revise.

**Reference mechanics:**
- *Phoenix Wright: Ace Attorney*: courtroom cases where you win by presenting evidence (Capcom). **Verified** in general from the store copy; the press-and-present details are common knowledge, **unverified** here.
- *Bully*: classes are short minigames that give real upgrades, like English unlocking ways to talk your way out of trouble (Gerstmann). **Verified.** The essay should unlock something in the same way.

**Build it in Godot (pseudocode):**
```
# reuse: bus_loop.gd + _start_ride/_end_ride, workshop_start/workshop_done, terminal essay mode, transit tool
# new: an evidence notebook + hearing scene
res://data/evidence.json
[{"id":"clipboard_count","source":"ride","label":"Gus*'s clipboard says 6 riders","fact":"count"},
 {"id":"sensor_drop","source":"parser","label":"Sensor dropped to 0 that night","fact":"sensor"},
 {"id":"closers","source":"interview","label":"Cafe closers ride it home","fact":"riders"}]
state.evidence: Array[String]   # added when found (ride end, parser output, Gus* dialogue choice)

Hearing (scene in the student union; Control UI over the 3D view):
  dean_claims = ["Nobody rides the last bus.", "The sensor counts are accurate."]
  for claim: player picks an evidence card -> if card.fact rebuts claim: dean wobbles, score += 1
  result: 2/2 -> bus saved; else -> "Revise" reopens essay_mode once, with missed evidence highlighted
```
**Done test:** Each kind of evidence can be found on its own path (ride, interview, parser). The hearing only offers cards you actually collected. A player with zero evidence gets a gentle "go find some" ending plus a revise chance, not a game over. Revising works exactly once and is saved.

**Effort:** **L** (the hearing and the notebook are new).

**Where's the funny:** The hearing is staged like a Greek tribunal. The dean sits under a cardboard Zeus mural, and a correct card triggers a tiny thunderclap and the dean's toupée lifting. Gus* the driver tells the interview like an epic voyage: "Twenty-eight nights I sailed that loop, like Odysseus…" The sci-fi touch is the evidence cards popping up as holograms.

## 5. Hanging out

**What the player does:** Spend unhurried time with Mara and Theo*: lunch at the cafe window, the landing couch, the late bus. Pick a small activity, like trading stories, trying a gesture or playing a quick cafe game. The game never ends the hangout for you, and the relationship grows a little, once per shift.

**Reference mechanics:**
- *Persona 5 Royal*: you spend free time with "confidants" to raise their rank (up to 10). Each one is found at set places and times, like Sojiro behind the cafe counter at night (Ramsey). **Verified.**
- *Fable II*: perfect expressions impress villagers (TrueAchievements, "Expressions & Dog Tricks"). **Verified** (community guide).

**Build it in Godot (pseudocode):**
```
# reuse: _lunch_tick, _hang_landing_tick, state.qualify(npc, kind, shift_key), state.withdrawn, NPC schedules
res://data/hangouts/mara.json
{"npc":"Mara","tiers":["Scripted","Familiar"],"spots":["cafe_table","landing","last_bus"],
 "activities":[{"id":"stories","lines":[...]},
               {"id":"myth_trivia","q":"Who stole fire from the gods?","a":["Prometheus","Gary from IT"]},
               {"id":"gesture","likes":["Dramatic Bow"],"dislikes":["Point & Laugh"]}],
 "tier_up_at": 3}
HangoutMenu (reuse ChoiceMenu): open while seated; choices = activities + "Just sit"
on pick: play lines; state.qualify(...) (still one visit per shift); at rapport >= tier_up_at -> Familiar scene
"Get up" stays on [E] at all times - never auto-end
```
**Done test:** You can sit with Mara at lunch or on the landing and choose at least 3 activities. Rapport goes up only once per shift. Familiar unlocks after 3 qualifying visits. Nothing ever forces you to stand up. The `withdrawn()` boundary still blocks hangouts after a pile-on.

**Effort:** **M**.

**Where's the funny:** Myth trivia with joke answers ("Prometheus" vs. "Gary from IT"). Theo* claims the landing couch is "Excalibur's sofa" and only the worthy can sit there. Mara rates Jules's gestures like a judge ("Dramatic Bow: 9/10. Fart: Disqualified."). On the late bus, Mara and Jules can name constellations with sci-fi names she makes up.

---

## Suggested build order

1. **Expression wheel** (S). Cheap, and every other piece uses it.
2. **Python lab polish** (S). Mostly done, and it feeds the essay.
3. **Hanging out** (M). Uses the menu and gestures, and it's the heart of the slice.
4. **Cafe-steps fight upgrade** (M). Taunts, prop grab and yield.
5. **Moving day unpacking** (M). Plugs into the room props spec once Graphy 2's art lands.
6. **Last-bus essay hearing** (L). Needs evidence from steps 2–4, so it goes last.

## Fun per effort (best first)

| Rank | Piece | Fun | Effort | Why |
|---|---|---|---|---|
| 1 | Expression wheel | High | S | Instant Fable silliness everywhere |
| 2 | Cafe-steps fight upgrade | High | M | Knight trash talk + sign-shield is the slice's big laugh |
| 3 | Hanging out | High | M | Trivia and gesture-judging make the quiet bits playful |
| 4 | Python lab polish | Medium | S | Already works; oracle hints and "artifact" unlock add charm |
| 5 | Moving day unpacking | Medium | M | Cozy and funny items, but less action |
| 6 | Last-bus essay hearing | High | L | Big payoff, but it's the most new work |

*(The rankings are my judgment, unverified.)*

## Couldn't verify

- *Ace Attorney*'s exact cross-examination controls weren't read from an official source.
- *Yakuza 0*'s "Heat" naming wasn't confirmed; I only cite environmental objects in combos.
- No official Code Lyoko or Bully sequel sources were needed here.

## Works Cited

Capcom. *Phoenix Wright: Ace Attorney Trilogy*. Steam, store.steampowered.com/app/787480/. Accessed 4 Dec. 2026.

Gerstmann, Jeff. "Bully Review." *GameSpot*, 19 Oct. 2006, [www.gamespot.com/reviews/bully-review/1900-6160199/](https://www.gamespot.com/reviews/bully-review/1900-6160199/). Accessed 4 Dec. 2026.

Introversion Software. *Uplink*. Steam, [store.steampowered.com/app/1510/](https://store.steampowered.com/app/1510/). Accessed 4 Dec. 2026.

Ramsey, Robert. "Persona 5 Royal: Confidants Guide - Where to Find All Confidants and How to Rank Up Fast." *Push Square*, 17 Nov. 2022, [www.pushsquare.com/guides/persona-5-royal-confidants-guide-where-to-find-all-confidants-and-how-to-rank-up-fast](https://www.pushsquare.com/guides/persona-5-royal-confidants-guide-where-to-find-all-confidants-and-how-to-rank-up-fast). Accessed 4 Dec. 2026.

Sega. *Yakuza 0*. Steam, [store.steampowered.com/app/638970/](https://store.steampowered.com/app/638970/). Accessed 4 Dec. 2026.

Team Fractal Alligator. *Hacknet*. Fellow Traveller, Steam, [store.steampowered.com/app/365450/Hacknet/](https://store.steampowered.com/app/365450/Hacknet/). Accessed 4 Dec. 2026.

"The Chicken Kicker Achievement in Fable II." *TrueAchievements*, [www.trueachievements.com/a27096/the-chicken-kicker-achievement](https://www.trueachievements.com/a27096/the-chicken-kicker-achievement). Accessed 4 Dec. 2026.

"Fable II Expressions & Dog Tricks." *TrueAchievements*, [www.trueachievements.com/game/Fable-2/walkthrough/5](https://www.trueachievements.com/game/Fable-2/walkthrough/5). Accessed 4 Dec. 2026.

Witch Beam. *Unpacking*. Balor Games, Steam, [store.steampowered.com/app/1135690/Unpacking/](https://store.steampowered.com/app/1135690/Unpacking/). Accessed 4 Dec. 2026.
