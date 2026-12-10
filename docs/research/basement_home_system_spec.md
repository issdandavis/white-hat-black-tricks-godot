# Basement Home Fix-Up System — build spec

**Condition, Comfort, Favors** · White Hat, Black Tricks · Godot 4.7 Forward Plus
Written by Peyton, Sat Dec 5, 2026 (America/Los_Angeles). Design only. Nothing under `godot_slice/` (or any other off-limits folder) was touched. Gamer Grok owns the build.

Issac's direction: "keep the game progressing." This turns the home fix-up idea from `frat_basement_dorm_reference.md` (the 8 stages) and `floor_plans_and_home_building_reference.md` (Condition, Comfort, Favors) into something that can be coded. Short handoff: `handoff_basement_home_system.md`.

**How to read the numbers.** Every price, decay rate and threshold is a **starting design number** for tuning, not a verified fact. Prices are made-up game prices, not shop quotes. Anything I had to assume is listed in section 12, so Gamer Grok and Issac can overrule it.

---

## 1. The idea in plain words

Jules inherits a wrecked basement under a frat house. Fixing it up is the game's first long project, and it works like three simple meters:

- **Condition** (0–100 per room): how fixed-up a room is. It slowly wears down. It wears down faster after frat party nights, because the party is right upstairs.
- **Comfort** (0–100 per room): how nice the room feels. It comes from cleanliness, light, furniture and quiet. The bedroom's comfort decides how well Jules sleeps.
- **Favors:** Jules is broke, so friends help him in exchange for favors, and later the frat "pays rent" in favors instead of cash.

The big project is split into **8 stages**. Each stage has tasks to do, things to buy or scrounge, a favor to spend, and a **friendly inspection** at the end. The inspector is a friend or the RA. The inspection is the joke of the stage, and it is also the gate to the next one. Nobody ever loses the game on an inspection. A fail is a short to-do list and a free retry.

**Tone rules (from the darkness guide and Issac's notes).** Warm, goofy, Fable-style jokes. Greek gods, knights, adventure and sci-fi are fair game. No occult styling, no skulls, no "edgy" anything. Jules stays grounded and dry. He is the straight man, and the world is the silly part. The darkness in this game comes from consequences, not costumes, so this system stays light.

---

## 2. Rooms

Zone sizes and corners come straight from the zone table in `Chapters/01_Arrival/06_Gym_Basement_Dorm.md` (13.5 m east–west × 10.5 m north–south; ceiling 2.13 m, beam 1.93 m over the main hall). Section 06 has no id column, so the ids below are **proposed**. Gamer Grok should use these as the Marker3D / node names so docs and code match. The `#` is only for reading order.

| # | `zone_id` | Section 06 name | Size (m) | Origin SW corner (m) |
|---|---|---|---|---|
| 1 | `out_stair` | Stairwell / side-yard entrance | 1.1 × 3.0 | (0.0, 7.5) |
| 2 | `in_stair` | Inside stair (to the frat) | 1.1 × 1.4 | (0.0, 6.1) |
| 3 | `west_hall` | West hall | 1.1 × 3.6 | (0.0, 2.5) |
| 4 | `utility` | Utility / water / breaker | 3.0 × 3.0 | (1.1, 7.5) |
| 5 | `bath` | Bathroom / shower | 2.4 × 2.0 | (4.1, 8.5) |
| 6 | `kitchenette` | Kitchenette | 3.0 × 2.0 | (6.5, 8.5) |
| 7 | `north_hall` | North hall | 5.4 × 1.0 | (4.1, 7.5) |
| 8 | `chapter_room` | Former chapter room | 4.0 × 4.0 | (9.5, 6.5) |
| 9 | `main_hall` | Main hall / common (the dump, the ring) | 8.4 × 5.0 | (1.1, 2.5) |
| 10 | `bedroom` | Sleeping alcove / bedroom | 4.0 × 2.5 | (0.0, 0.0) |
| 11 | `rig_storage` | Rig corner / storage | 5.5 × 2.5 | (4.0, 0.0) |
| 12 | `workshop` | Gym corner / workshop | 4.0 × 6.5 | (9.5, 0.0) |

**Two outdoor extras, no condition meter** (from the coal chute addendum in Section 06): `side_yard` (about 12 × 8 m pad) and `coal_chute` (1.2 × 1.2 m door into `chapter_room`). The chute gate (Stage 6) counts as part of `chapter_room`.

**Pass-through rooms** are the stairs and the two halls (`out_stair`, `in_stair`, `west_hall`, `north_hall`). They have a condition meter so a "Repair All" button can fix everything, but they add very little to comfort.

### 2.1 Per-room data

All values are per room. Columns:

- **Start:** condition on day 1 before Jules has touched anything.
- **Decay:** condition lost per game day on a quiet day, **once the room is "claimed."** A room is claimed the first time a stage task touches it. Unclaimed ruins just sit there, so Jules can't fall behind on rooms he hasn't started.
- **Party extra:** extra condition lost on each **party night** (Thu, Fri and Sat nights; see 3.2). It is added to the quiet-day decay.
- **Comfort max:** the most points the room can ever get from each of Clean / Light / Furniture / Quiet. For a normal room these add up to 100. For a pass-through room they add up to 40.
- **Weight:** how much the room counts in the home's average comfort (used for sleep, section 4).

| `zone_id` | Start | Decay / day | Party extra | Clean | Light | Furn. | Quiet | Weight |
|---|---|---|---|---|---|---|---|---|
| `out_stair` | 40 | 0.5 | +0.5 | 10 | 10 | 0 | 20 | 0.05 |
| `in_stair` | 30 | 0.5 | +2.0 | 5 | 5 | 0 | 30 | 0.00 |
| `west_hall` | 20 | 0.5 | +1.0 | 10 | 10 | 0 | 20 | 0.05 |
| `utility` | 15 | 1.0 | +1.0 | 20 | 25 | 25 | 30 | 0.05 |
| `bath` | 5 | 1.0 | +1.5 | 35 | 20 | 20 | 25 | 0.10 |
| `kitchenette` | 10 | 1.5 | +3.0 | 30 | 20 | 25 | 25 | 0.10 |
| `north_hall` | 20 | 0.5 | +1.0 | 10 | 10 | 0 | 20 | 0.05 |
| `chapter_room` | 0 | 1.0 | +2.5 | 25 | 20 | 35 | 20 | 0.20 |
| `main_hall` | 5 | 1.5 | +3.5 | 30 | 25 | 25 | 20 | 0.25 |
| `bedroom` | 5 | 1.0 | +2.0 | 25 | 20 | 35 | 20 | 0.00* |
| `rig_storage` | 10 | 0.5 | +0.5 | 20 | 25 | 35 | 20 | 0.10 |
| `workshop` | 10 | 0.5 | +1.0 | 20 | 25 | 35 | 20 | 0.05 |

\* The bedroom has weight 0 here because it gets its own bigger share of the sleep formula (section 4).

Weights add up to 1.00 across the other 11 rooms (0.05 + 0.00 + 0.05 + 0.05 + 0.10 + 0.10 + 0.05 + 0.20 + 0.25 + 0.10 + 0.05 = 1.00). `in_stair` is 0.00 because it is locked from Jules's side.

**Why the party extras differ:** rooms right under the frat's party floor (`main_hall`, `kitchenette`, `chapter_room`) take the most wear. The kitchenette also has the leak from the frat bathroom above. Rooms far from the stairs (`rig_storage`, `out_stair`) take almost none.

### 2.2 Condition bands and flags

| Condition | Flag on the phone map | What it means |
|---|---|---|
| 0–24 | Red (**Ruin**) | Comfort is capped at 25. No favors come from this room. |
| 25–49 | Yellow (**Rough**) | Normal comfort. |
| 50–74 | Blue (**Fine**) | Normal comfort. |
| 75–100 | Gold (**Shiny**) | +5 comfort bonus in this room. |

Fable 3 uses a blue flag above 50% and yellow below it. We add red for the very bottom and gold for the top, because gold is already the team's accent color (`#FFCC40`).

**Special rule, from Fable 3:** if `chapter_room` (the future clubhouse) sits at **0**, the frat stops "paying" its weekly favors until Jules fixes it up (section 5).

---

## 3. Condition: how it moves

### 3.1 Going up
- **Stage tasks** raise condition by a set amount (listed per stage).
- **Quick Fix** (after Stage 1, at the workshop bench or in any room): costs about 20 minutes of game time and $1 of supplies. Gives **+15** condition to that room (+25 once Jules has Handiness level 3).
- **Repair All** (unlocked at Handiness level 5): one button at the workshop bench. Spends $1 per room that is below 50, and gives +15 to each. Named after the Fable 3 button of the same name.

### 3.2 Going down
- Once a day, at the day rollover: for every claimed room, `condition -= decay_per_day`.
- On a party night, also `condition -= party_extra`.
- **Party nights are Thursday, Friday and Saturday**, about 9 PM to 2 AM. The reference doc says "Thu–Sat thumps." The game clock only has a day counter (`DayNight.day`), so Gamer Grok picks which day number is a Thursday.
- Condition never drops below 0. Nothing ever *breaks* in a way that blocks story progress.
- Fixes that "stay fixed" (the Plumber perk, section 7) cut decay in a room by half for the matching fix.

**A calm decay budget:** a fully fixed basement loses roughly 1–1.5 points per room per day, plus 2–3 on a party night. A weekly Quick Fix round on the 3–4 rooms that matter keeps it in the blue. The goal is "a little upkeep chore," never a grind.

---

## 4. Comfort and sleep

**Room comfort** is built from four parts:

- **Clean:** goes up as trash is bagged, floors are mopped and walls are wiped. Most of it is earned by Stage 1.
- **Light:** goes up with working bulbs and lamps (Stage 2).
- **Furniture:** goes up by quality tier of the furniture in the room: **Broken** (0), **Scrappy** (30%), **Decent** (60%), **Nice** (85%), **Luxury** (100%) of the room's furniture maximum. The Dorm Room Simulator props from `dorm_purchase_props_spec.md` feed this part. The real PC parts appear in `rig_storage` and set that room's tier.
- **Quiet:** goes up with soundproofing (Stage 5). On a party night the room loses points from the **Party Thump** (below).

```
room_comfort = (clean + light + furniture + quiet) * (0.5 + 0.5 * condition / 100)
               + 5 if condition >= 75        (gold bonus)
               capped at 25 if condition < 25  (red ruin)
```

A room at 100% condition gets all of its points. A room at 0% condition gets half.

**Starting comfort** (so the first slice has a clear baseline): Clean starts at 0 and rises as a room's cleanup tasks get done (a room's Clean points = its Clean max × the share of that room's cleanup tasks finished). Light starts at 0 until Stage 2. Furniture starts at Broken (0) everywhere; the bedroom becomes Scrappy once the mattress is fixed. Quiet starts at its max on a quiet night and drops by the Party Thump on a party night.

**Party Thump:** each room has a thump value. On a party night, that room's Quiet points drop by the thump. At the start of the game the thump is **15** in `bedroom`, `main_hall`, `chapter_room` and `kitchenette`, and 8 elsewhere. Stage 5 (foam, rug, quiet-hours deal) cuts it to **3** in the rooms it covers.

### 4.1 Sleep

```
sleep_score = 0.6 * bedroom_comfort + 0.4 * sum(room_comfort * weight, all other rooms)
```

Jules sleeps at the bed in `bedroom` (after Stage 1, the bed is a save point). In the morning:

| Sleep score | Moodlet | Effect until noon |
|---|---|---|
| 0–29 | **Rough Night** | Stamina cap −20%. A yawn animation. |
| 30–59 | **Okay** | No change. |
| 60–79 | **Rested** | Stamina cap +10%. |
| 80–100 | **Slept Like a Demigod** | Stamina cap +20%, and a small study bonus (the exact bonus is Gamer Grok's call in the existing study system). |

If Jules sleeps on a party night, the Party Thump applies to the score. This is the "why you need Stage 5" nudge, and it needs no extra text.

---

## 5. Favors

A **favor** is one "I owe you one" from a person. It's not money. Favors pay for the helpers on each stage, and later the frat "pays rent" in favors.

**The ledger** keeps one line per favor: who owes whom, where it came from, and when. Favors Jules **owes** to others can go negative later, but the first slice only needs favors owed **to Jules**. The bank holds **10 at most**, so Jules can't hoard.

### 5.1 Favor sources

| Source | How it works | Favors |
|---|---|---|
| **Hat Debt** | Ski stole Jules's hat in Section 05 and has felt bad since. This is Jules's free starting favor from Ski. | 1 (once) |
| **Errand board** | Small side jobs on the phone: carry something, a food run, print an essay, hold a ladder. Each pays one favor from the person who asked. | 1 each, up to 3 per day |
| **Sandbox help** | Jules fixes a brother's laptop or untangles his wifi, on the in-game fictional sandbox only (no real methods, as the design doc already requires). | 1 |
| **Tutoring** | Short math or study help for a frat brother. | 1 |
| **Weekly house favors** (the rent) | Once the frat exists (after Stage 4), each Sunday every member pays Jules favors based on the clubhouse's condition: `chapter_room` ≥ 75 → 2 each, ≥ 50 → 1 each, below 50 → 0 each. If `chapter_room` is at 0, no one pays. | 0–2 per member |
| **Gold Star** | A stage that passes inspection with every room it touched at 70+ condition. | +1 |

### 5.2 What a favor can buy

- **Stage helpers.** Each stage lists the favor it needs (a person and a count).
- **Everyday asks:** a ride across town, a free meal from the frat kitchen, a borrowed tool. These cost 1 favor and save real money, which is the point for a student budget.

---

## 6. The 8 stages

Rules that apply to every stage:

- **Stage order.** Stages are in order. Stages 1–4 match the cleanup list in Section 06 (beat 06.4); Stages 5–6 and 7–8 come later.
- **When it opens.** The whole system starts **after Section 11**, the chief reveal (that's when 06.4 says cleanup begins). Tasks can be interrupted and resumed in free roam.
- **Two ways to get materials.** The **Buy** price is cash from Jules's money. The **Scrounge** route is free but costs game time and a bit of effort. The cheapest path is always open. Jules starts with **$20** (`GameState.money`), so Stage 1 and the first fuse are affordable but not much else. How he earns more is owned by the economy design (see section 12).
- **Handiness XP:** 1 XP for each real repair (listed per stage). Cleaning gives none.
- **Inspection:** the helper (or the RA) walks the work after the last task and says Pass, Pass with a Note, or Not Yet. See section 8.
- **Humor note:** lines below are first drafts for New Bot 1 to polish. Jules lines are dry and grounded.

### Stage 1 — Muck Out

**Goal:** turn the dump back into a floor. Unlock the bed save point.
**Rooms touched:** `main_hall`, `bedroom`, `rig_storage`, `out_stair` (for hauling).
**Opens:** right after Section 11.
**Real remodel step it copies:** demolition and site prep (no inspection in real life, but Ski gives one anyway).

**Required tasks**

| Task id | What Jules does | Needs | Condition gain |
|---|---|---|---|
| `s1_bag_trash` | Bag **6 piles** of junk: 3 in `main_hall` (pizza boxes, cups, old banners), 2 in `bedroom`, 1 in `rig_storage`. | 6 trash bags | +4 each pile in that room |
| `s1_haul_furniture` | Carry out **3 busted items** (stained sofa, broken chair, milk crates) to the side-yard dumpster. The sofa is a two-person lift. | 1 favor (Ski) | `main_hall` +5 each |
| `s1_mop_floor` | Mop the sticky floor. A 12-patch scrub minigame (patches glow under the flashlight). | A mop | `main_hall` +10 |
| `s1_fix_bed` | Flip the mattress, tighten the wobbly bed frame with Ski's multitool, sweep the alcove. Unlocks the bed. | Nothing | `bedroom` +10 |

**Order:** `s1_bag_trash` first. `s1_mop_floor` needs the floor cleared. `s1_haul_furniture` needs the favor. `s1_fix_bed` can happen any time.
**Handiness XP:** +1 (`s1_fix_bed`, a real repair).

**Materials and cost (made-up game prices)**

| Item | Buy | Scrounge (free) |
|---|---|---|
| Trash bags (box of 10; Jules needs 6) | $4 | Use grocery sacks from the kitchenette. They're smaller, so the 6 piles need 12 sacks, which is more trips. |
| Mop | $6 | Old mop and bucket hidden under a banner in `workshop`. Costs about 30 minutes of searching. |
| Work gloves (optional, +25% faster bagging) | $3 | Ski lends a pair. |
| **Stage total** | **$10** (or $13 with gloves) | **$0** |

That leaves **$10** of the starting $20 for Stage 2's fuse.

**Favor sources:** Hat Debt from Ski (1). If Jules wants a second favor for Stage 2 early, one errand on the board gets it.
**Helper:** Ski.

**Inspection (Ski, with a clipboard that is clearly a pizza-box lid)**

*Pass requires all of:*
- 6 piles bagged and 3 furniture items out.
- At least 90% of the floor patches mopped.
- Mattress flipped and frame fixed (`s1_fix_bed` done).
- `main_hall` condition ≥ 20 and `bedroom` condition ≥ 20.
- No full bags left sitting inside the basement.

*Pass with a Note:* everything but a room between 15 and 19. Ski says what to touch up, and the stage still opens the next one.
*Not Yet:* any task left. Ski points at what's missing. Free retry.

**Unlocks:** the bed save point and sleeping alcove. Handiness becomes visible in the phone. Quick Fix opens.

**Inspector lines**
- Ski (on the 2009 pizza box, found during the sweep): "Carbon-date it. Could be a relic."
- Ski (pass): "Floor: not sticky! Heroes have died in less sticky mazes. I'd give it a B-minus and a handshake from Hephaestus."
- Jules (dry): "It's a floor. It's just a floor again."
- Ski (Not Yet): "Sir, there is still a sofa shaped like a bad decision. Please remove the sofa."

### Stage 2 — Let There Be Light

**Goal:** get power back and light up the rooms Jules uses.
**Rooms touched:** `utility` (breaker), `main_hall`, `bedroom`, `rig_storage`.
**Real remodel step:** electrical. Nothing gets covered up until the rough inspection passes.

**Required tasks**

| Task id | What Jules does | Needs | Condition gain | Type |
|---|---|---|---|---|
| `s2_fuse` | Find the breaker panel and replace the dead main fuse. | 1 fuse | `utility` +15 | electrical |
| `s2_bulbs` | Replace bulbs in `main_hall`, `bedroom` and `utility`. | 3 bulbs | +10 in each | electrical ×3 |
| `s2_cord` | Run an extension cord to `rig_storage` so the PC corner has power. | 1 cord | `rig_storage` +15 | electrical |
| `s2_cover_plate` | Put the cover plate back on the open wire box (the "don't cover it until it's checked" rule: this one has to be done *after* Amari looks at it). | 1 cover plate (free from the workshop) | `utility` +10 | electrical |

That is **6 electrical repairs** in this stage, enough to earn the Sparky perk (5) by the end.

**Materials and cost**

| Item | Buy | Scrounge |
|---|---|---|
| Fuse | $3 | None. Must be bought. |
| 3 LED bulbs | $6 | Pull 3 from the frat's "bulb graveyard" shelf (1 extra favor, or skip a bulb room). |
| Extension cord | $9 | Cord in `workshop`, frayed. Free, but Amari makes you re-end it first (counts as the repair). |
| **Stage total** | **$18** | **$3** |

**Favor:** 1 from **Amari** (she's the placeholder "ex-electrician's kid," per the reference doc; her backstory is for New Bot 1 to confirm).
**Handiness XP:** +6.
**Shocks:** Before the Sparky perk, each electrical repair has a **40%** chance to zap Jules, as a harmless gag (section 7). Amari holding the flashlight cuts this to 20%.
**Gag:** the first time Jules flips the breaker, the frat's karaoke machine upstairs starts up. Every time he flips it. It never stops being funny to Amari.

**Inspection (Amari)**

*Pass requires all of:*
- Fuse in, 3 bulbs working, cord running, cover plate on.
- `utility`, `main_hall`, `bedroom` and `rig_storage` all ≥ 25 condition.
- Light points are nonzero in at least 3 rooms.
- **No covered mistakes:** if Jules put the cover plate on *before* Amari looked, the inspection fails and the plate comes off (she calls it out).

*Not Yet:* a list of what to redo. Free retry.

**Unlocks:** working lights and the PC rig corner (the props spec rig slot opens).

**Inspector lines**
- Amari (pass): "Lights on. Zeus will take the credit, as usual."
- Amari (the covered-wire fail): "Did you cover that wire? You wired that like a Greek tragedy. Everyone ends up in the dark. Open it back up."
- Jules: "I'd like it noted that I was only a little shocked."
- Amari (when the karaoke starts again): "That's the frat's way of saying the lights work. Don't thank them."

### Stage 3 — Tame the Waters

**Goal:** stop the leak, empty the bucket, get water to the shower.
**Rooms touched:** `utility` (sump), `kitchenette` (leak), `bath` (shower and tap).
**Real remodel step:** plumbing rough-in.

**Required tasks**

| Task id | What Jules does | Needs | Condition gain | Type |
|---|---|---|---|---|
| `s3_valve` | Find and open the main shutoff valve in `utility`. | A pipe wrench | `utility` +10 | plumbing |
| `s3_sump` | Replace the float part in the sump pump so it stops guessing. | Sump float part | `utility` +15 | plumbing |
| `s3_leak` | Patch the kitchenette ceiling leak, then remove the leak bucket. | Plumber's tape | `kitchenette` +25 | plumbing |
| `s3_tap` | Fix the bathroom tap. | Plumber's tape | `bath` +20 | plumbing |
| `s3_shower` | Clear the shower head. Triggers **the water cutscene** ("Wait, why's the water off, let me just…"). | Nothing | `bath` +25 | plumbing |

That is **5 plumbing repairs**, enough to earn the Plumber perk (5) at the end.

**Materials and cost**

| Item | Buy | Scrounge |
|---|---|---|
| Pipe wrench | $8 | Borrow Holland's (costs the stage's favor; see below). |
| Sump float part | $14 | None. Must be bought. |
| Plumber's tape (2 rolls) | $2 | None. |
| **Stage total** | **$24** (or **$16** with Holland's wrench) | **$16** |

**Favor:** 1 from **Holland**. He is the old fight-club leader, proud but not a villain. He holds the wrench and, quietly, knows the pipes better than he admits.
**Handiness XP:** +5.

**Inspection (Holland)**

*Pass requires all of:*
- All 5 tasks done. Water runs in `bath`. Bucket is gone from `kitchenette`.
- `utility`, `kitchenette` and `bath` all ≥ 30.
- **Drip test:** Holland waits 60 seconds in the kitchenette. No drip allowed. The old "oracle" drip is silent.

*Not Yet:* he points at the drip. Retry once the plug is fixed.

**Unlocks:** the shower, the water cutscene, `kitchenette` leak gone.

**Inspector lines**
- Jules (the drip, before the fix): "It only says 'plink.' Delphi had better customer service."
- Holland (pass): "The Oracle said 'plink' for nine years. Now she says nothing. That's the best prophecy this house ever gave."
- Holland (Not Yet): "I heard a plink. The plink is the sound of a hero's 20 dollars leaving."

### Stage 4 — The Chapter Room

**Goal:** open the old chapter room and make Jules's club official (this is the "start a frat to keep it" hook in Section 06, beat 06.3).
**Rooms touched:** `chapter_room`, `main_hall`.
**Real remodel step:** framing and opening up a room.

**Required tasks**

| Task id | What Jules does | Needs | Condition gain |
|---|---|---|---|
| `s4_pry_door` | Pry open the chapter-room door. | Crowbar | `chapter_room` +15 |
| `s4_clear_room` | Clear the chapter room: sweep and bag the junk. | 4 bags (more from the box) | `chapter_room` +20 |
| `s4_charter` | Find the old charter, filed under the dusty plaster Zeus bust. | Nothing | n/a |
| `s4_recruits` | Recruit **3 members**: Amari, Holland and Ski. Each is a short scene, and each needs Jules's earlier stages done for them. | 0 favors | n/a |
| `s4_mascot` | Set the Zeus bust in a traffic cone as the house mascot. | A traffic cone (free, from the side yard) | `chapter_room` +10 |

**Materials and cost**

| Item | Buy | Scrounge |
|---|---|---|
| Crowbar | $7 | Rusty crowbar in `workshop`. Free. Counts as 1 extra searching task. |
| Trash bags | $2 (the rest of the box) | Grocery sacks. |
| **Stage total** | **$9** | **$0** |

**Favor:** none spent (the three recruits are the "help"). But the three recruits are only willing if Jules has already finished Stages 1 to 3 for them.
**Handiness XP:** +1 (the door).
**Helper and inspector:** **RA Dana** (placeholder name, a housing RA who arrives with the Section 06.3 notice, CS_01_FratNotice).

**Inspection (RA Dana)**

*Pass requires all of:*
- Door open, room cleared, charter found, 3 members, mascot placed.
- `chapter_room` ≥ 40.
- The charter's form is signed (Dana signs it in the scene).

*Not Yet:* a missing member or the room still full of junk.

**Unlocks:** the frat exists, the clubhouse opens, and the **map table / quest board** appears in `chapter_room`. Weekly house favors begin.

**Inspector lines**
- Dana: "A chapter needs a charter, three members and a mascot, by the handbook. Yours is a plaster Zeus in a traffic cone."
- Dana (second beat): "Honestly, it's the most Greek thing this house has ever done, and this is a Greek house."
- Jules: "Nobody remembers voting for the cone."
- Dana (stamp): "Welcome to the chapter. Please don't use the word 'Olympus' on any official form."

### Stage 5 — Hush the Revelers

**Goal:** make the basement sleepable on a party night.
**Rooms touched:** `bedroom`, `main_hall`.
**Real remodel step:** insulation and drywall.

**Required tasks**

| Task id | What Jules does | Needs | Effect |
|---|---|---|---|
| `s5_foam` | Hang egg-crate foam under the joists in `bedroom` and over the beam in `main_hall`. | 6 foam sheets | Party Thump 15 → 8 in those rooms |
| `s5_rug` | Lay a thrift rug in `bedroom`. | 1 rug | Furniture tier +1 in `bedroom` |
| `s5_quiet_hours` | Get the **frat president** to agree to "quiet hours." A short scene and one favor. | 1 favor | Party Thump 8 → 3 in the covered rooms |
| `s5_test` | Run the **Thump Test** (see inspection). | Nothing | n/a |

**Materials and cost**

| Item | Buy | Scrounge |
|---|---|---|
| Egg-crate foam (6 sheets) | $12 | Take 3 sheets from the old band-room pile (free) and buy 3 ($6). |
| Rug | $10 (thrift) | A rug from the frat's lost-and-found, costs the stage favor. |
| **Stage total** | **$22** | **$6** |

**Favor:** 1 from **the frat president** (a new NPC; placeholder name "Trey"). Favor sources: sandbox help (fix his laptop), tutoring, or an errand.
**Handiness XP:** +2 (foam is a real install).

**Inspection (the frat president, with a stopwatch app)**

*Pass requires all of:*
- Foam hung, rug laid, quiet-hours deal made.
- **Thump Test:** a bass thump is played upstairs. The bedroom's party-night Quiet points must be at least **15 of 20**, meaning a thump of 5 or less after the fixes.
- The bedroom's `sleep_score` on a simulated party night is at least **45**.

*Not Yet:* the test result with "your bed is still in the splash zone." Retry after adding foam or the rug.

**Unlocks:** better sleep on party nights, and a morning study bonus on Rested nights.

**Inspector lines**
- The president: "Quiet hours are from 4:00 to 4:05 a.m. That's legally a quiet hour. In Sparta."
- Jules: "Four minutes and some change. Great."
- The president (pass): "The Thump Test says you can sleep through a chariot race. Impressive."
- The president (Not Yet): "The sound of my house is at the level of a small, friendly volcano. Add foam."

### Stage 6 — The Coal Chute Gate

**Goal:** turn the old coal chute into Jules's own secret entrance, with no curfew trouble.
**Rooms touched:** `chapter_room` and the `side_yard`/`coal_chute` extras.
**Real remodel step:** doors and hardware (finish carpentry).

**Required tasks**

| Task id | What Jules does | Needs | Condition gain | Type |
|---|---|---|---|---|
| `s6_scrape_rust` | Scrape the rust off the chute door frame. | Nothing (a scraper from `workshop`) | `chapter_room` +5 | carpentry |
| `s6_hinges` | Hang the gate on new hinges. | 2 hinges | `chapter_room` +10 | carpentry |
| `s6_paint` | Paint the gate. Pick a color (gold is the default, since gold is the team accent). | 1 can of paint | `chapter_room` +5 | upgrade |
| `s6_lock` | Fit a lock that opens from the inside. | 1 lock | `chapter_room` +5 | carpentry |

**Materials and cost**

| Item | Buy | Scrounge |
|---|---|---|
| 2 hinges | $5 | Old gym-locker hinges, free from `workshop`. |
| Paint | $4 | Leftover frat paint, free but only in a bad color (Jules gets to pick one of three bad colors). |
| Lock | $6 | None. Must be bought. |
| **Stage total** | **$15** | **$6** |

**Favor:** 1 from **Ski**.
**Handiness XP:** +4. The paint counts as Jules's first **unique upgrade**.
**Gag:** on the first test climb Jules gets stuck halfway in the chute. "This is a tactical pause."

**Inspection (RA Dana, checking the fire-exit rule)**

*Pass requires all of:*
- All 4 tasks done.
- The gate **opens from the inside** (Jules tests it from the chapter room).
- `chapter_room` ≥ 50.

*Not Yet:* Dana says the door must open from the inside. Retry.

**Unlocks:** a secret entrance to the basement with **no curfew trouble** (Bully-style after-curfew entry). A shortcut from the side yard straight into `chapter_room`.

**Inspector lines**
- Ski (Jules is stuck): "This is a tactical pause."
- Dana (pass): "Every legend of a labyrinth starts with a door that only opens one way. Yours opens both ways. Boring. Approved."
- Jules: "Boring is the goal."

### Stage 7 — The Armory (act 2, outline)

**This stage is an outline.** Numbers are provisional, and the building itself is not in Section 06. It needs Issac or the writing team to confirm the building (see section 12). The reference doc suggests an old armory or knights' drill hall. A shut-down planetarium is the backup, and also fits Issac's sci-fi taste.

**Goal:** convert a shut-down building in town into the club's big clubhouse, and let students design their own classes.
**Rooms (placeholder):** `drill_hall`, `tack_room`, `loft`. They use the same Condition / Comfort / Favors rules. Fable-style "Repair All" is what keeps them up.
**Real remodel step:** converting an old building.

**Required tasks (provisional)**

| Task id | What Jules does | Needs |
|---|---|---|
| `s7_lease` | Get the building lease signed. Paperwork by Mara. | Club treasury deposit (about $40, funded by the weekly house favors converted to dues; **not** Jules's cash) |
| `s7_site` | Build the club website in the CampusOS lab. | Lab time |
| `s7_clear` | Clear the drill hall. Whole crew helps. | 5 favors (any helpers) |
| `s7_classes` | Open signups for student-designed classes. | The website |

**Favor sources:** 5 favors, taken from the whole crew. Mara is the paperwork helper (note: Mara's personality is the open C17 decision; this spec only uses her as a helper).
**Inspection:** a **fire marshal** (placeholder, "Marshal Pell") with RA Dana.
**Pass (provisional):** lease signed, site live, hall cleared, `drill_hall` ≥ 50.
**Unlocks:** a clubhouse in town, and classes that students design themselves.

**Inspector lines**
- Marshal Pell: "'Jousting (with mops).' It fills in four minutes. Is that a real sport?"
- Dana: "It is now."
- Jules: "It was supposed to be a joke."
- Marshal Pell: "The best sports are."

### Stage 8 — The Hearing

**Goal:** earn the basement and the armory a **probation approval** so the club can stay. It reuses the evidence-notebook structure from the last-bus essay hearing (`first_playable_gameplay_brief.md`, section 4).
**Real remodel step:** final inspection (the certificate of occupancy).

**Evidence cards** come from the earlier stages, so the player collects them on the way:

| Card | Earned in | Shows |
|---|---|---|
| **Quiet Hours Log** | Stage 5 | The Thump Test result |
| **The Water Receipt** | Stage 3 | The Plumber's work order |
| **The Exit Photo** | Stage 6 | A photo of the chute gate opening from inside |
| **The Before-and-After Photo** | Stage 1 | The clean floor, side by side with the dump |

**The scene:** a small housing panel asks three questions: *Is it clean? Is it quiet? Can everyone get out?* Jules presents **only the cards he actually collected**, like the last-bus hearing. Presenting a card that answers the question wins that question. Winning 2 of 3 passes.

*Pass requires all of:*
- Stages 1–7 passed.
- Home average comfort ≥ 60 and `sleep_score` ≥ 60.
- At least 2 of 3 questions won with cards.

*Not Yet:* gentle. The panel gives one week to improve and a second try. **Never a game over**, matching how `godot_slice/scripts/hearing.gd` handles the last-bus hearing. Because that script already has `class_name Hearing`, name this one differently (section 10).

**Unlocks:** probation status, then the armory opens for good. The Home project closes out.

**Inspector lines**
- Panel chair: "Please show us your fire plan."
- Jules (points at the bedroom egress window): "Up and out. Like Icarus, minus the ending."
- Panel chair: "...That was, technically, a plan."
- Optional cameo: the **dean with the toupee** from the last-bus hearing chairs the panel. Whether he is the same dean is a story call for New Bot 1.

---

## 7. Handiness

Handiness is Jules's repair skill. It is borrowed from The Sims (Handiness, with perks for electrical and plumbing repairs). It grows by **doing repairs**, not by cleaning.

**XP sources:** 1 XP per real repair (the stage tables above). Total repair XP in the first four stages is about **13**.

### 7.1 Levels

| Level | XP needed | Level perk |
|---|---|---|
| 1 | 0 | Handyman Beginner: repairs are possible. Zaps can happen. |
| 2 | 5 | **Steady Hands:** cleaning tasks go 25% faster. |
| 3 | 12 | **Quick Fix Pro:** Quick Fix gives +25 instead of +15. |
| 4 | 22 | **Scrounger's Eye:** the Scrounge route turns up an extra free item per stage. |
| 5 | 35 | **Hephaestus Hands:** unlocks Repair All at the workshop bench. |

### 7.2 Counter perks (Sims-style)

Each counts one kind of repair. When the counter hits its goal, Jules gets a permanent perk and a small cutscene joke.

| Perk | Needs | What it does | Joke |
|---|---|---|---|
| **Sparky** | **5 electrical repairs** (the Sims uses 10, but our game is shorter) | Jules is **never zapped again.** | The first time: a little arc of light jumps to the lamp. "Zeus sends his regards." |
| **Plumber** | **5 plumbing repairs** | Plumbing fixes **stay fixed.** Decay in those rooms from leaks is halved. | The sump gurgles approvingly. |
| **Tinkerer** | **5 unique upgrades** (paint a gate, hang a shelf, upgrade the PC, and so on) | Material **Buy** prices are 20% off (rounded up). | A tiny tool belt appears on Jules's hip. |

### 7.3 Shocks

- Before Sparky, each electrical repair has a **40%** chance to zap (20% with a helper holding the flashlight).
- A zap is **harmless**: Jules's hair stands up, a blue spark flickers, he drops the item he's holding and loses about 10 game minutes. No health bar damage, no lasting effect.
- A stat on the phone, **Times Zapped**, counts them. Its entry reads "Times Zapped: 3. Personal best."
- After Sparky, the stat stays at its final number as a trophy.

---

## 8. Inspections

Each stage ends with a short inspection scene. The rules are the same every time:

1. When the last required task is done, the stage becomes **Ready for Inspection.** The phone shows a checkmark and the helper's name.
2. Jules walks to the helper (or the helper arrives). They walk the work.
3. The game checks the stage's pass list (each stage lists its own). The result is **Pass**, **Pass with a Note**, or **Not Yet**.
4. **Pass:** the stage is closed, unlocks happen, Handiness XP lands, and the inspector delivers their line. If every room the stage touched is at 70+ condition, add a **Gold Star** (+1 favor).
5. **Pass with a Note:** same as Pass, but the inspector names one room to touch up, and the next stage can start.
6. **Not Yet:** the inspector gives 1–3 items. **Retry is free** and can happen right away.
7. **Covering rule** (from real remodel inspections): any task flagged "hidden" (the wire cover plate, the leak patch) must not be finished before the inspector looks. If it is, the inspector fails the stage and the task reopens. This is the "Did you cover that wire?" gag. It happens at most once per task, so the joke stays fresh.
8. **Never a game over.** Never a lasting penalty. The worst outcome is a short list and a free retry.

---

## 9. Save data

Add one new section named `home` to the existing JSON save (`GameState.to_dict`, currently `version: 2`). Bump the version to **3** and, when `home` is missing, load defaults so old saves still work.

```
"home": {
  "version": 1,
  "rooms": {
    "<zone_id>": {
      "condition": 0.0,          // 0-100, float
      "claimed": false,
      "clean_points": 0,         // earned, capped at the room's max
      "light_points": 0,
      "quiet_points": 0,
      "furniture_tier": 0,       // 0 Broken .. 4 Luxury
      "last_quickfix_day": 0
    }
  },
  "stages": {
    "<stage_id>": {              // stage_1_muck_out ... stage_8_hearing
      "status": "locked",        // locked | available | in_progress | ready_for_inspection | passed
      "tasks_done": [],          // task ids
      "inspection_tries": 0,
      "result": "",              // "" | pass | pass_with_note | not_yet
      "gold_star": false,
      "inspected_day": 0
    }
  },
  "materials": { "trash_bag": 0, "mop": 0, "fuse": 0, "...": 0 },
  "favors": [                    // one entry per favor
    { "npc": "ski", "kind": "hat_debt", "count": 1, "earned_day": 0, "spent": false }
  ],
  "favor_bank_cap": 10,
  "handiness": {
    "xp": 0,
    "level": 1,
    "counts": { "electrical": 0, "plumbing": 0, "carpentry": 0, "unique_upgrades": [] },
    "perks": [],                 // "sparky", "plumber", "tinkerer", ...
    "times_zapped": 0
  },
  "party": { "last_decay_day": 0 },
  "flags": {
    "bed_unlocked": false, "water_cutscene_seen": false, "gate_unlocked": false,
    "frat_founded": false, "quest_board_open": false, "probation": false
  },
  "inspection_log": [            // for the Hearing and for "story so far"
    { "stage": "stage_1_muck_out", "day": 0, "result": "pass", "inspector": "ski" }
  ],
  "evidence_cards": []           // ids for the Stage 8 hearing
}
```

**Not saved (rebuilt on load):** comfort scores, sleep score and flag colors. They're derived.
**Money** stays in `GameState.money`. Don't duplicate it.
**Pending decay on load:** on load, apply decay for the days that have passed since `last_decay_day`, capped at 7 days so a long break doesn't ruin everything.

---

## 10. Suggested Godot 4.7 structure (suggestions only)

These are plain suggestions. Gamer Grok owns `godot_slice/` and makes the real call. I didn't edit it, so nothing here is guaranteed to fit the existing code.

**What I saw in the slice (read only):** there are no autoloads. State lives in `GameState` (a `class_name` script, with a save to `user://savegame.json`), and features such as `Hearing` get a `state: GameState` plus a `main` node. The simplest fit is to follow the same pattern, and use an autoload only if the team already wants one. Several names are already taken (`Hearing`, `GameState`, `DayNight`, `Beats`, `Academy`), so the names below are chosen to avoid them.

**Resource classes** (data you can edit in the inspector, or load from JSON in `data/home/` like the existing `data/evidence.json`):
- `RoomData`: zone id, display name, size, start condition, decay, party extra, the four comfort maxes, weight.
- `StageData`: id, title, goal, list of `TaskData`, materials list, favor cost, helper id, inspection rules, unlocks, humor lines.
- `TaskData`: id, label, needs, condition gains, repair type, "hidden" flag.
- `MaterialData`: id, name, buy price, scrounge route.
- `PerkData`: id, name, trigger counter and number, effect.
- `FavorEntry`: npc, kind, count, earned day.

**Runtime scripts** (a node under the basement scene, or one autoload named `Home`, as a front door for the rest):
- `HomeCondition` — holds each room's condition, applies the daily decay, handles Quick Fix.
- `HomeComfort` — computes room comfort and sleep score.
- `HomeFavors` — the ledger.
- `HomeStages` — runs tasks, checks inspections, hands out unlocks.
- `HomeHandiness` — XP, levels, counters, perks, zaps.
- `HomeInspection` — the Pass / Pass with a Note / Not Yet logic and the dialog hooks.
- `InspectionHearing` — the Stage 8 scene (named this way because `Hearing` already exists).

**Signals** (suggested names):
- `condition_changed(zone_id, old, new)`
- `comfort_changed(zone_id, score)` and `sleep_score_changed(score)`
- `party_night_started()` / `party_night_ended()`
- `task_completed(stage_id, task_id)`
- `stage_ready_for_inspection(stage_id)`
- `inspection_finished(stage_id, result, notes)`
- `stage_unlocked(stage_id)`
- `favor_gained(npc, kind)` / `favor_spent(npc)`
- `handiness_xp_gained(amount)` / `perk_unlocked(perk_id)`
- `shocked()`

**Hooks into things that already exist:**
- `DayNight.day`: run the decay on the day rollover.
- `GameState.money`: pay for materials.
- `GameState.flags`: story flags such as "after Section 11."
- `GameState.to_dict()` / `load_save()`: add the `home` section.
- The Dorm Room Simulator props (`data/dorm_items.json`, `data/rig_slots.json`): feed the furniture tier of `rig_storage`.

**Scene nodes:** one `Marker3D` per zone, named by `zone_id` (for example `main_hall`), at the origins in section 2. Tasks attach to named interactables (for example `s1_pile_hall_1`).

**Phone UI:** a "Home" page with the 12 rooms as colored tiles (the flags from 2.2), the stage checklist, the favor bank, and the Handiness card.

---

## 11. First slice: Stage 1 only (Muck Out)

**Build only this.** Everything else in this spec is data and design for later.

**In the slice:**
- Rooms: the 12 `zone_id`s exist as markers. Only `main_hall`, `bedroom`, `rig_storage` and `out_stair` are interactive.
- Condition for `main_hall`, `bedroom`, `rig_storage`: start values, claimed on the first task, daily decay, party-night extra.
- Comfort: Clean points only, plus the bedroom sleep score (with the Furniture/Light/Quiet parts at their start values).
- Stage 1 tasks, materials (Buy and Scrounge routes), the Hat Debt favor, Ski's inspection with all three results.
- Handiness XP +1, level display.
- Bed save point unlock.
- Save and load of the `home` section.

**Not in the slice:** Stages 2–8, Repair All, favor income, perks, quiet-hours scene, the hearing, all other rooms' comfort and furniture.

### Acceptance tests

1. **Rooms exist.** All 12 `zone_id` markers exist with the sizes and origins in section 2.1 (within 0.1 m).
2. **Start values.** On a new game after Section 11, `main_hall` = 5, `bedroom` = 5, `rig_storage` = 10. No room is claimed.
3. **Claiming.** Bagging one pile in `main_hall` marks only `main_hall` as claimed. Waiting one in-game day lowers it by 1.5 (quiet day). Other rooms do not move.
4. **Party night.** On a Thursday, Friday or Saturday night, `main_hall` also loses 3.5. On a Monday it doesn't.
5. **Bags.** With no bags, piles can't be bagged and the phone says what's missing. Buying the box ($4) takes `GameState.money` from 20 to 16 and gives 10 bags. The sacks route works with 12 sacks.
6. **Mop.** Buying the mop ($6) or finding it in `workshop` both enable `s1_mop_floor`. The mop can't be used until the piles in `main_hall` are bagged.
7. **Favor.** The ledger starts with exactly 1 Hat Debt favor from Ski. `s1_haul_furniture` spends it, and can't run again without another favor.
8. **Cheapest path.** A new game with $20 can finish Stage 1 on the Buy route and still have $10 left.
9. **Tasks any order.** `s1_fix_bed` can be done before, between or after the other tasks.
10. **Inspection.** With everything done and `main_hall` ≥ 20 and `bedroom` ≥ 20, Ski says Pass and Stage 2 becomes available. With the floor 60% mopped, Ski says Not Yet and lists the floor. Retry is instant.
11. **Pass with a Note.** If one room is between 15 and 19, Ski passes it with a note, and Stage 2 still opens.
12. **Handiness.** Finishing `s1_fix_bed` gives exactly 1 XP. Cleaning tasks give 0.
13. **Bed.** The bed is not a save point before `s1_fix_bed`, and is after it.
14. **Save and load.** Quit mid-Stage-1 (3 piles bagged, favor spent) and reload. Condition values, claimed flags, tasks done, favor ledger, XP and bed unlock all match. A pre-spec save loads with default `home` data and no error.
15. **Interrupt and resume.** Leaving the basement mid-stage and returning keeps the checklist state (06.4 says tasks can be interrupted and resumed).
16. **Sleep score.** With all of Stage 1 done and no other fixes, sleeping in the bed on a quiet night gives a sleep score between **20 and 40** (my hand math gives about 29, which is a "Rough Night" or "Okay": there's no light and almost no furniture yet). On a party night the score is lower, by roughly 5–10 points.
17. **No hard locks.** Failing the inspection never blocks story progress or loses items.
18. **Tone check.** Ski's lines show up in the right moments, none of them dark or edgy.

---

## 12. Open questions and assumptions

These are things I had to assume. Gamer Grok or Issac can change any of them.

1. **Door after Section 11.** Hauling furniture assumes Jules can get out of the official side-yard door from the inside once he's the owner. Section 06 says the door is locked "for Jules" before the reveal, and the Charter uses it as an insult in Section 11. If the door stays locked, Stage 1 hauls items out through the coal chute side instead (reverse the chute, or a "carry up the stair" cutscene).
2. **Money and income.** The only number the slice has is `money = 20`. Buying everything costs about $10, $18, $24, $9, $22 and $15 for Stages 1 to 6, roughly **$98** in all. Scrounging everything possible costs about **$31** (with a lot more legwork). How Jules earns money (side jobs) is owned by the economy design, not by this spec. If income is too slow, lower the prices or lean on the Scrounge routes.
3. **Names.** Amari, Holland and Ski are canon. **RA Dana**, **Marshal Pell** and the frat president **Trey** are placeholders for New Bot 1 to rename or reshape. Amari as an electrician's kid is a placeholder from the reference doc.
4. **Rig corner location.** `dorm_purchase_props_spec.md` puts the rig corner in the former chapter room (9.0 × 6.0 m). That predates the 13.5 × 10.5 m plan. Section 06 now has the rig corner as `rig_storage` (5.5 × 2.5 m at (4.0, 0.0)), and this spec follows Section 06. The props spec's size and location should be updated when the props are placed. I haven't edited it, to keep this task small.
5. **Weekday calendar.** The game has `DayNight.day` but no weekday. Gamer Grok picks which day is Thursday.
6. **Stage 7's building.** The old armory is the reference doc's suggestion. A shut-down planetarium is the alternative. Neither is approved by Issac yet.
7. **Level resize.** `L_GymBasement` still needs to be resized to 13.5 × 10.5 m and renamed (waiting on C01, in `safe_fixes_for_gamer_grok.md`). This spec uses the new size and the `zone_id`s from this doc.
8. **Handiness numbers.** The Sims uses 10 repairs for its perks. I used 5 so the perks show up inside Stage 2 and Stage 3. Raise it to 10 if the stages feel too short.
9. **C17.** Mara appears here only as a paperwork helper in Stage 7. Her personality is the open C17 decision, and this spec doesn't depend on it.

---

## Sources and where each idea came from

All inside this project. No new web research was done for this spec.

- Stages, jokes and the rehab system: `docs/research/frat_basement_dorm_reference.md` (Section C, "From Wreckage to Olympus").
- Condition, Comfort, Favors, Handiness perks and inspection gates: `docs/research/floor_plans_and_home_building_reference.md` (5a to 5d). That file cites the Fable 3 condition meter, Sims Handiness and real remodel inspection sequences with MLA entries. Read them there.
- Zones, sizes, ceiling heights, cleanup list: `Chapters/01_Arrival/06_Gym_Basement_Dorm.md` and `docs/research/look_refs/frat_basement_plan_v2.svg`.
- Furniture props and rig corner: `docs/research/dorm_purchase_props_spec.md`.
- Tone: `docs/research/darkness_tone_guide.md` and `docs/TEAM_BOARD.md` (the Tone section).
- Save and hearing patterns: `godot_slice/scripts/game_state.gd` and `hearing.gd`, read only.
