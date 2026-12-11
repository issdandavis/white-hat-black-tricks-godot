# Districts, Interiors and Drops: the Godfather map model, adapted for Harbor End

**White Hat, Black Tricks** · Design doc · Fri Dec 11, 2026 (PT) · Peyton · For Gamer Grok (build), Graphy 2 (later art), New Bot 1 (writing), Codet (data and tests), MELON DIABLO (audio)

**Status:** design only. Nothing under `godot_slice/` was touched (read only). Nothing pushed.

**Tone (updated Dec 11 by Issac):** PG-13-ish college humor, a **T**-style feel. Think Bully's mischief on a bigger scale, with some edge and punching up. **Hacking is the core verb**: it replaces the Godfather's rackets and safes. Hacking stays fictional and sandboxed (lore bible); there are no real methods on screen. Jules goes after jerks, scams and bullies, not innocents.

**Priority (Dec 11):** systems first. Pathfinding, AI logic and movement control come before graphics. Jules has no driver's license, and AI traffic already drives the town. So this doc is data shapes, door rules and hooks, not art.

**Tags:** **[V]** primary or developer source (EA's own Q&A and interviews). **[R]** review, guide or wiki. **[O]** our design. The reference game is inspiration only; no names, maps, text or art are copied.

---

## 1. What makes the Godfather's map work (verified)

| # | Finding | Tag | Source |
|---|---|---|---|
| 1 | The map is **five regions**, each a turf: Little Italy, Brooklyn, New Jersey, Hell's Kitchen, Midtown, each run by one of five families. | **[V]** | EA design Q&A (Olsen), PSX Extreme; Wikipedia |
| 2 | It is set in **1940s** New York. EA's designers describe NJ as "circa 1945." *(Issac's "1940s–50s": the 1940s is confirmed; the 1950s is not confirmed by anything I opened.)* | **[V]** | TeamXbox/EA interview; PSX Extreme |
| 3 | **Each district has its own feel.** Brooklyn is a grungy industrial waterfront. NJ is "the only neighborhood" with a different feel: a small-town square with a bank and a church, low brick buildings, detached houses. | **[V]** | PSX Extreme (Smith) |
| 4 | The **whole map is open from the start**, but the game steers you to Little Italy because it is the easiest to take. You win a turf by taking its businesses, then its warehouses and hubs, and destroying its compound. | **[R]** | Wikipedia |
| 5 | **Interiors carry the gameplay.** You walk into businesses and talk to owners. Many businesses are fronts for rackets. The pause map shows who controls each business. | **[R]** | IGN hands-on; Wikipedia; IGN guide |
| 6 | **100 safes**, counted by district: 23 / 15 / 22 / 24 / 16. They sit in hotels, clinics, bars, bakeries, warehouses, hubs and compounds, on named floors and corners, often in basements. A few enterable buildings have none. | **[R]** | StrategyWiki; Gamepressure |
| 7 | **Safehouses** are bought in hotels (find a room with a house icon). Some are free via missions. **Prices climb by district**: $15k–$40k in Little Italy, up to $150k in Midtown. *(Issac's "$15k–$40k" is only the Little Italy hotels.)* | **[R]** | Gamer's Temple guide |
| 8 | **Entering a safehouse ends police pursuit and cuts "heat" a lot.** | **[V]** | EA Q&A, PSX Extreme |
| 9 | Banks and heists exist (a bank is the NJ square's anchor; "Infiltrate the Bank" is a favor job; robbing banks earns respect). Rival **compounds and hubs** (Stracci, Cuneo and others) are the endgame targets. | **[R]** | StrategyWiki; Wikipedia; Fandom |
| 10 | Owners have a **weak point**, and the 360 version added **favors** you can do for owners instead of intimidating them. | **[R]** | Wikipedia |

**Corrections to Issac's pasted text.** Everything above matches it except two things. (a) The fan guides **disagree on the safe numbers**: StrategyWiki orders them Little Italy 1–23, Brooklyn 24–38, Midtown 39–60, Hell's Kitchen 61–84, NJ 85–100 (this is Issac's list), while Gamepressure orders them Little Italy, NJ, Midtown, Hell's Kitchen, Brooklyn. The district sizes agree, so "numbered by district" is true but the exact numbers are not canon. (b) The safehouse price range is wider than quoted (see 7). I could not open the Facebook link and did not rely on it.

**Five lessons we borrow [O]:**
1. **Districts are turf** with a different feel and an owner, not just names on a map.
2. **Interiors are where the game happens**, and the map remembers who you've dealt with.
3. A **numbered layer** (Drops) gives a long, quiet reason to look in every building and corner.
4. **Safehouses** (our crash spots) are save, stash and "lay low" in one place, with a price ladder.
5. **Soft gating**: the map is open, and difficulty and standing steer you, not walls.

---

## 2. Our district map

Rule: districts are built from the **real existing areas** in `TownData.DISTRICTS` (zone keys `caferow`, `downtown`, `college`, `heights`, `yards`, `waterfront`). A gameplay district can group more than one zone. Harbor End is about 0.5 km across, so districts are blocks, not neighborhoods.

| # | District (zone keys) | Godfather role | Vibe | Cliques that lean here | Key enterable spots | Phase |
|---|---|---|---|---|---|---|
| 1 | **Cafe Row** (`caferow`) | Little Italy: home turf, easiest, teaches every system | Warm windows, neon, the last bus | **Long Table** (ally, no HQ). **Cabinet Crew** (friendly rival) | Cafe Row Coffee, Pixel Arcade (+ back booth), noodle bar, Harbor Coin Laundry, apartment 3A | **1** |
| 2 | **Old Mill Square** (`downtown`) | Midtown: dense, busy, venues | Bright, run-down edges, the skate plaza | **Grievance Copies** (rumors, flyers); a Hum Club outpost at the library | Night Owl Diner, Free Library, bakery, SPINS records, Lyric theater, ex-video-store phone shop, a **copy shop** (new [O]: one of the two unlabeled buildings) | **2** exteriors and skate Drops, **3** interiors |
| 3 | **Cedar Spur Yards + Ferry Landing** (`yards`, `waterfront`) | Brooklyn: grungy working waterfront | Gritty but friendly; the best skate lines; neon at night | Rough crews and bootleg rig mods (the Understack's local echo); Grievance Copies' print jobs | Spur Labs, KettleCloud DC-1 (sandbox-only server), salvage yard, Gull & Galley fish bar, depot office, kayak hut, ferry waiting room | **3** |
| 4 | **Larkspur Heights** (`heights`) | The residential edge | Porches, late mail, terraced ledges | The frat above the basement (ally, from the basement spec) | Houses, the basement, Hilltop Park court | **3** |
| 5 | **College Hill** (`college`) | Our addition (the Godfather has no campus) | Shiny sign, community-college bones | **Hum Club** (receipts, labels) | Learning Commons, Annex B lab, Rec Center, Maker Lab, Cedar Hall dorm lobby | Doors exist now; district layer in **4** |
| 6 | **Spirewater** (outside, via rail or ferry, about 45 min) | **New Jersey**: across the water, its own feel, high stakes, visited late | Towers, dashboards, polished and smug | **Crown Row Optimizers** (the punching-up target) | Station hub, one Crown Row tower floor, an Understack hangout | **3** first visit (slice), **4** full |

Notes:
- **Spirewater matches the NJ role, not its look.** NJ [V] is the one district that feels different and sits across the water. Ours is a skyscraper city instead of a small town. Per the existing news → rumor → trip rule, nobody goes there in the first playable.
- **Five cliques map to five families** [O]: Long Table (ours), Cabinet Crew, Hum Club, Grievance Copies, Crown Row. The Long Table is the open-door base, so it has no HQ.
- **No hard walls inside Harbor End.** Cafe Row is the easy start (lesson 4 in section 1) and doors gate by hours and standing.

---

## 3. Interiors tied to gameplay (PG-13)

Every enterable place has a **job** in a loop: **needs** (food, fun, sleep), **gigs** (side jobs for owners), **Booth Talks** (see the Dec 10 doc), **Drops** (hackable secrets), or **crash spots**. A door with no job stays a window card.

### 3.1 Replacement table

| Godfather | Ours [O] |
|---|---|
| Extort a business | A **Gig** for the owner: a favor, side job or cleanup, mostly solved by hacking. Result states: **Friendly**, **Owes you**, **Snubbed**. |
| Racket / front | A **Scam to expose**: a shady app, rigged machine or fake review. Needs receipts (evidence) first, then a Tap. |
| Weak point, meter | The **soft spot** and **Nerve** meter, kept for face-to-face talks. Hacking is the other route in. |
| Safe (numbered, by district) | **Drop**, numbered by district. Each Drop is a **hackable node**: a terminal, Wi-Fi spot, vending machine, door panel, scoreboard or signal box. |
| Safehouse (bought, free by story) | **Crash spot**: earned or rented. Save, stash, sleep, fast travel, lay low. |
| Compound / hub | **Clique HQ**: infiltrated through social engineering and network tricks. |
| Pause map of who owns what | **Sticker map** on the phone: a sticker on each door shows its state. |

### 3.2 The hacking verb: the **Tap** [O]

A Tap is a 20–60 second sandbox puzzle in the CampusOS / HarborNet UI. It is abstract (ports, timing, pattern matching), is fully touch-playable, and teaches no real attack. Node types: **Hotspot** (join or spoof a Wi-Fi network; `FreeCafeWifi_TotallyLegit` is already lore), **Terminal** (POS, kiosk, catalog), **Panel** (badge reader, keypad), **Board** (arcade scoreboard, theater marquee), **Signal** (Front St light box, which hooks the traffic signals), **Box** (a vending machine).

**Punching-up guard (hard rule).** Every Gig and Drop carries a `target` tag: `scammer`, `bully`, `clique_jerk`, `neutral` or `innocent`. `scammer` and `bully` need evidence (`evidence.json`). Tapping an `innocent` is possible but costs Kind (`kind_cold`), district reputation and Hum Club standing, and the Hum Club says so out loud. Hacks never touch money, health or identity of real-feeling people; refunds go back to the victims.

### 3.3 Key interiors

| Place (existing place id) | Loop | Example Gig / hook |
|---|---|---|
| **Cafe Row Coffee** (`cafe_counter`, `cafe_table`) | Hangout, food, Booth Talks, Long Table | Fix the POS that double-charges; pays favors, free coffee, tied to the latte bet |
| **Pixel Arcade** (`arcade`, `arcade_counter`) | Fun need, tournaments, Cabinet Crew | **Rig the high-score board**: catch the cheater who is "winning" (punches up), or take a mischief route for the Crew. Both change standing. |
| **Harbor Coin Laundry** (`laundry_counter`) | Home, Jules's door | Re-flash the coin counter; a quiet Drop in the dryer-room Wi-Fi |
| **Noodle bar** (`noodle_bar`) | Hunger need | Expose a delivery app skimming fees |
| **Copy shop** (new) | Print essays, flyers | Trace who prints the Grievance Copies flyers (print-job log) |
| **Night Owl Diner** (`diner_booth`) | Late-night Booth Talks, Old Mill's meeting spot | Back-booth Talks; the jukebox Drop |
| **Gull & Galley fish bar** (`fish_bar`) | **The bar equivalent.** Trivia night, ferry crowd, rumor trade. Drinks are set dressing only, no drinking mechanic (default; see Q1) | Rig-proof the trivia scoreboard |
| **Free Library** (`library_desk`) | Hum Club outpost, clue hunting | Catalog terminal; "fines amnesty" prank |
| **Basement / dorm** (`home_*`, Cedar Hall lobby) | Crash spot, craft, stash, the fix-up project | Wire the place up; party night mischief |
| **Phone shop** (ex-video store) | Grievance Copies' fence | Warranty scam to expose |

---

## 4. Data and system hooks

All shapes are **additive**. Save stays **v4** (new keys under `flags`, defaults on load, like `arcade` and `npc_memory` did), with no version bump.

### 4.1 `data/districts.json` (new)

```jsonc
{ "schema_version": "1.0",
  "districts": [{
    "id": "cafe_row", "name": "Cafe Row", "order": 1, "phase": 1,
    "areas": ["caferow"],                         // TownData.DISTRICTS zone keys
    "open": "start",                              // start | day:N | flag:<key> | story:<beat>
    "cliques": {"home": ["long_table"], "rival": ["cabinet_crew"]},
    "drop_range": [1, 12],                        // reserved, never renumbered
    "traffic": {"density_mult": 1.0}, "peds": {"density_mult": 1.0},
    "doors": ["cafe_front", "arcade_front", "noodle_front", "laundry_front"],
    "crash_spots": ["apt_3a", "long_table_booth"] }]}
```

Reserved Drop ranges (a total of 100, like the reference, but they are **our** numbers): Cafe Row 001–012, Old Mill 013–030, Yards + Landing 031–052, Larkspur 053–064, College Hill 065–078, Spirewater 079–100. Only built districts show their numbers; unbuilt ranges stay empty.

### 4.2 `data/interiors.json` (new): doors, gigs and Drops

```jsonc
{ "id": "pixel_arcade", "district": "cafe_row", "place_id": "arcade",   // npc_worlds place
  "tier": "shell",                                  // card | shell | inworld (see 4.3)
  "door": {"kind": "hours", "spot": "arcade_door", "hours": ["10:00","23:59"]},
  "gate": {"kind": "none"},                         // none | standing | favor | tap_after_hours
  "owner": "marlow_quince",
  "gigs": ["arcade_board_cheater"], "drops": [3, 4], "booth": true, "crash_spot": null }
```

```jsonc
// gig
{ "id": "arcade_board_cheater", "place": "pixel_arcade", "target": "scammer",
  "requires": {"evidence": ["score_photo"]}, "tap": "board",
  "reward": {"favor": 1, "rep": 2, "standing": {"cabinet_crew": -1}},
  "meters": {"kind_cold": 0, "rule_rebel": 1} }
// Drop (hackable node)
{ "n": 3, "id": "drop_003", "district": "cafe_row", "interior": "pixel_arcade",
  "tap": "box", "floor": 1, "hint": "behind the claw machine",
  "reward": {"type": "lore|cosmetic|cash|tool", "id": "..."} }
```

### 4.3 How interiors load

| Tier | What | Cost | Use for |
|---|---|---|---|
| **card** | Painted window card (`InteriorCards.key_for(label)` already maps about 10 shops). No entry. | Nearly free | Shops with no job |
| **shell** | A small walkable room built far from town, shown only while inside, with a door trigger on the building. This is how `AcademyRooms` works today (rooms at `ROOM_BASE` 5000,0,5000, 80 m apart). | Zero in town | Most doors |
| **inworld** | Cutaway-wall interiors that NPCs route through all day (apartment, cafe, laundromat). | Highest | Only spaces with continuous NPC traffic |

Rule: **a door gets `shell` only if it has a job** (gig, Drop, Booth, crash spot). Door kinds: `open`, `hours`, `buzz` (needs standing or favor), `panel` (a Tap opens it after hours; getting caught costs owner standing and adds Heat), `private` (homes). The existing `AcademyDoor` markers, `door_open(id)`, and place `hours` are the pattern to reuse. Indoors: the board is auto-stashed (the build already refuses skating indoors, `agent_actions.gd`), and it comes back at the door with momentum rules from the skating pass.

### 4.4 Save flags (all under `GameState.flags`, v4, additive)

```jsonc
"districts":  {"seen": ["cafe_row"], "rep": {"cafe_row": 0}},     // rep 0..5 per district
"biz":        {"cafe_coffee": "friendly"},   // door id -> unmet|friendly|owes|snubbed
"gigs":       {"pos_fix": {"day": 3, "result": "clean"}},
"drops":      {"found": [3], "cracked": [3], "seen": [3, 4]},     // by n
"crash":      {"owned": ["apt_3a"], "rent": {"hot_desk": 5}, "last": "apt_3a", "stash": {}},
"heat":       {"tier": 0, "since_day": 0}      // Phase 3 notoriety, reset at a crash spot
```

`district rep` is separate from the clique `standing` dict proposed in the Dec 10 doc and from the existing `standing_first_years` / `standing_seniors`.

### 4.5 Ties to `npc_memory` and favors

- A finished Gig calls `NpcMemory.tag(st, owner, "gig_done")`. New tags fit the `TAGS` table (tags with colons already work): `gig_done`, `scam_exposed`, `caught_after_hours`. Deltas are small (+1 to +3 familiarity).
- The owner pays one favor into the existing **favor ledger** (bank holds 10). Owing a favor can also open a Booth Talk.
- **District rep** rises on Gigs and Drops cracked there and falls on `innocent` Taps. It changes **door gates** (a `buzz` door opens at rep 2) and how crowds greet Jules. It never moves an NPC's schedule, matching the memory module's rule.

### 4.6 Pathfinding, AI and traffic around doors and districts

- **Doors are nodes in the route graph.** A door has an outside **apron node** and an inside **spot** (the existing npc_worlds `indoor` places). The NPC planner treats "enter" as a zero-length edge and **respects `hours`**: a closed door means "wait outside or pick another place," never a teleport.
- **Pedestrians** path to the apron, then switch to the shell/indoor spot. Crosswalk and sidewalk logic (queued with the next systems pass) must treat every apron as a pedestrian-priority zone.
- **Traffic**: no lane may pass through an apron. Reuse the "stop 3 m short" pedestrian rule near doors, and keep the shuttle's curb stops at the district seams (Cafe Row, College Hill). Per-district `density_mult` gives each turf its own street life [R: the 360 version gave each neighborhood its own crowd and cars, per Wikipedia quoting the creative director].
- **Spirewater** is off the traffic net entirely (rail or ferry hub, loaded as its own scene).
- **Determinism**: like traffic, the whole layer is **off in scripted, bridge and headless runs** unless a flag turns it on (`--districts`), so Day 1 and Day 2 `REPLAY_IDENTICAL` stays true.

---

## 5. Crash spots and clique HQs

**Crash spots** [O] (the safehouse equivalent; **price ladder** borrowed from [R] item 7):

| Spot | Unlock | Does |
|---|---|---|
| Apartment 3A (Cafe Row) | Free, story | Bed, save, needs |
| Long Table after-hours booth | Standing | Save, nap, lay low |
| Cedar Hall lounge | Student ID | Sleep, snacks |
| The basement (Larkspur) | Earned via the fix-up | Big stash, craft, party |
| Spur Labs hot-desk (Yards) | Rent, about $8/day | Stash, Wi-Fi, a safe place to Tap |
| Ferry loft (Landing) | Rent, about $12/day | Fast-travel node |
| Spirewater capsule room | Rent, about $25/night | Late-game base |

All prices are starting numbers for tuning. **Functions** (all of these, anywhere): save, sleep, stash, wardrobe, **lay low** (cuts Heat, the verified safehouse effect [V]), and **fast travel only between owned spots by bus or ferry** (the clock keeps running; the 23:45 last bus still applies).

**Clique HQs** [O] (each has satellite hangouts first, then the HQ, like hubs then compounds [R]):

| Clique | HQ | Social engineering route | Network route |
|---|---|---|---|
| Cabinet Crew | Cabinet Room behind Pixel Arcade | Pretext as a repair tech (uses the costume system) | Token ledger terminal |
| Hum Club | Annex B lab and library stacks | **Honest route**: bring receipts and labels | Their wiki |
| Grievance Copies | Back room of the ex-video store and the copy shop | Feed them a flyer that contradicts itself; they shift the goalposts | Print-job log |
| Crown Row Optimizers | A Crown Row tower floor, Spirewater | Badge-and-clipboard bluff | Dashboard network |
| Long Table | None (open table) | none | none |

---

## 6. Phased build order

Fits the board order: Phase 1 life sim, 2 skating, 3 open city/heat/side jobs, 4 school depth. **One district, fully working, before widening.**

**Phase 1: Cafe Row done, every door working (Gamer Grok, Codet).**
1. `districts.json`, `interiors.json` and the flag keys load with defaults (no save break). Existing academy doors are wrapped in the same schema, data only, no behavior change.
2. Cafe Row doors: Cafe Row Coffee, Pixel Arcade (+ back booth), noodle bar, laundromat, apartment 3A.
3. **12 Drops (001–012)** and **3 Gigs** (POS fix, arcade board, noodle app).
4. The **Tap** v1 with three node types (Terminal, Board, Hotspot).
5. Sticker map on the phone; one crash spot (Long Table booth).
6. **Acceptance check (`districts_check.gd`, like `traffic_check.gd`):** every door enters and exits cleanly, obeys hours, the board stashes, the NPC path to the apron holds, no traffic lane crosses an apron, every Drop is reachable and crackable, and save/load round-trips. Replays stay identical.

**Phase 2: skating.** Old Mill Square opens outdoors: plaza, Tideline, Hill Stairs. Drops on skate lines and rooftops (rail, climb), plus the first Old Mill doors (library, diner).

**Phase 3: open city.** Old Mill interiors and the copy shop → Yards + Landing (HarborNet story, DC-1) → Larkspur and the basement → Heat tiers → rent ladder → the first Spirewater slice (arrival hub plus one HQ-lite).

**Phase 4: school depth.** College Hill district layer, all HQs, standing economy, Drops 100/100, the full Spirewater.

Rough sizes: Phase 1 is medium-large (the schema and the Tap are the real cost). Later districts are mostly data plus art once the door tier system exists.

---

## 7. Open questions for Issac

1. **Alcohol and the bar.** The fish bar is the bar equivalent with drinks as set dressing only and no drinking mechanic. Is that the right line for a T-style game, or do you want more?
2. **Tap style.** Touch-friendly sandbox puzzles (my default) or typed commands in the CampusOS terminal for desktop players? Both?
3. **Drop rewards.** What should cracking Drops give: lore, cosmetics, cash, tools, or a mix? Is 100 the right total?
4. **Where is the basement?** I assumed Larkspur Heights with the frat as an ally. Is that right, and should the frat be a sixth clique?
5. **Consequences.** When Jules is caught after hours, is it a campus-security comedy chase, an owner standing hit, or both? Should Heat also affect the AI traffic and crowds?
6. **Spirewater.** At what story beat is the first visit, and is it a full 22-Drop district or a smaller hub first?

---

## Works Cited

"Businesses, Rackets & Safes." *The Godfather Guide*, IGN, 21 Jan. 2013, www.ign.com/wikis/the-godfather/Businesses,_Rackets_%26_Safes. Accessed 11 Dec. 2026.

"Category: Video Game Locations." *The Godfather Wiki*, Fandom, godfather.fandom.com/wiki/Category:Video_game_locations. Accessed 11 Dec. 2026.

"The Godfather (2006 Video Game)." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/The_Godfather_(2006_video_game). Accessed 11 Dec. 2026.

"The Godfather Game Guide." *Gamer's Temple*, Xbox 360 guide, p. 28, section B4 "Safe Houses," www.gamerstemple.com/vg/games16/001886/001886g228.asp. Accessed 11 Dec. 2026.

"The Godfather Hands-On." *IGN*, 22 Feb. 2006, www.ign.com/articles/2006/02/22/the-godfather-hands-on. Accessed 11 Dec. 2026.

"The Godfather: Safe Locations." *Gamepressure.com*, last updated 11 May 2016, www.gamepressure.com/thegodfather/safe-locations/z833b. Accessed 11 Dec. 2026.

"The Godfather: The Game/Safes." *StrategyWiki*, strategywiki.org/wiki/The_Godfather:_The_Game/Safes. Accessed 11 Dec. 2026.

"The Neighborhoods of The Godfather: Brooklyn." *TeamXbox*, 1 Feb. 2006, web.archive.org/web/20060202034730/http:/interviews.teamxbox.com/xbox/1469/The-Neighborhoods-of-The-Godfather-Brooklyn/p1/. Accessed 11 Dec. 2026. (Read as a search excerpt only.)

Thomas, Aaron. "The Godfather Q&A Sessions." *PSX Extreme*, 10 Mar. 2006, psxextreme.com/feature/feature-101/. Accessed 11 Dec. 2026. (Weekly Q&As supplied by EA design staff, including Mike Olsen and Steven Smith.)

Not opened, so not relied on: the Facebook "fb-answers" map link and the Google Knowledge Graph links in Issac's paste.

**Internal references (read only):** `docs/research/CREATIVE_DIRECTION_007_GODFATHER_ORIGINS_DEC10.md`; `docs/research/harbor_end_town_map.md`; `docs/research/basement_home_system_spec.md`; `docs/lore/lore_and_tone_bible.md` (4.5 factions, 4.7 tone); `studio/BOARD.md`; `godot_slice/data/traffic_lanes.json`; `godot_slice/docs/traffic_status.md`; `godot_slice/data/npc_worlds/harbor_end_slice.json`; `godot_slice/scripts/interior_cards.gd`, `academy.gd`, `academy_rooms.gd`, `game_state.gd`, `npc_memory.gd`, `town_data.gd`.

---

## Issac's Decisions (Dec 11, 2026, 1:50 PM PT)

1. **Bars:** Real bars can serve real drinks. This replaces the "set dressing only" idea for the fish bar.
2. **Hacking style:** Start with puzzles for some tasks, then move to real typed coding later, with different hack types for different jobs. The model is Watch Dogs-style hacking, except **time stops** and the player types something. Tap v1 is puzzles; a later Tap v2 freezes time and opens a typed CampusOS command input.
3. **Collectibles (Drops):** Every **10** collected gives a reward, such as a stat bonus or a room upgrade. Collecting **all** of them unlocks a **new skateboard**.
4. **Basement location:** It's NOT in Larkspur Heights. It's in the community college's **second campus**, an old gym in an offshoot building from the campus expansion that's now out of date. The model is **Saints Row 2's hideout**: it starts rundown and gets upgraded over time. The upgrades are the hangout progression ladder.
5. Still open: what happens when Jules gets caught after hours, and when he first visits Spirewater.
6. **Staying out late (replaces "getting caught"):** Jules gets tired around 1-2 AM. By 3-4 AM he says "Ight, I'm going home," the screen fades to black, and he wakes up in bed still tired. He has low fatigue for a while (a debuff) until coffee replaces the fatigue and he gets more sleep. Still open: when he first goes to Spirewater.
7. **Spirewater:** Deferred. Focus on the small town first. Later, Jules catches a bus to the big city. Details get decided when it's built.
