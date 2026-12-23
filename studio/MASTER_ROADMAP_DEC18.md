# White Hat, Black Tricks: Master Roadmap (Dec 18, 2026 update)

**Asset-driven, Rockstar-inspired update by Peyton** for Issac Davis, Chief of Staff, and the whole team (Gamer Grok, Graphy 2, MELON DIABLO, Codet).
**Supersedes:** `studio/MASTER_ROADMAP_DEC11.md` (kept intact for history; its north star still holds).
**Grounded in:** `/workspace/gta-roadmap-research/SUMMARY.md` (Dec 18, 2026). Issac approved this direction and said to "use the assets as goals."

**North star: "The Sims plus GTA 6."** Open-world town freedom + skateboarding traversal + college schooling and daily routines + coding/hacking. Tone stays fun, engaging, college PG-13; Jules is a hacker who only punches up.

---

## 0. Why this update (from the Rockstar research)

The research reconstructs Rockstar's common blueprint (`SUMMARY.md` §4) and compares it with our Dec 11 roadmap (`SUMMARY.md` §5). We already match on systems-first, the skatepark test gym, palettes tested in a demo room, and one small finished town. It found four gaps, and this update closes each one:

| Rockstar lesson (`SUMMARY.md`) | What we change here |
|---|---|
| VI was built from **assets and systems** first, then content was "roughed in across all areas" (Nelson, via GameSpot; §3) | **Milestones are named after concrete, playable asset goals** (Harbor End Skatepark, articulated Stiff/Soft boards, Cafe Row block and interiors, 8 articulated NPCs, audio pack), not abstract phases. |
| VI ran **eight-week milestones** where pieces were compiled, evaluated, changed from feedback, then the next milestone began, "course-correcting as we go"; studios collaborated because "many game mechanics work in tandem" (Fowler, §2–3). Our Dec 11 roadmap had "no scheduled integration milestone." | **A recurring cross-system integration gate** at the end of every milestone, scored on Peyton's 6-pillar scorecard, checking skate + on-foot movement + traffic + pedestrians + interiors + daily routines **together** (§6). |
| Rockstar made NPCs a core workload (a whole LA studio for GTA VI's NPCs, §3). The Sims half of our vision depends on routines. | **Skate spots are tied to class times and NPC schedules early** (M1), so skating around town feeds campus life *before* we widen the map. |
| Every GTA had a **long polish tail**, often with a delay: IV slipped about 6 months, V slipped from spring to September 2013, VI slipped twice (§4) | **A dedicated play-tuned polish tail (M4)** is planned from the start instead of squeezed in at the end. |
| "The street-level town integration gap": bring the board onto the streets as the bridge | **M1 takes the board out of the park** onto Front St / Cafe Row curbs, ledges and rails before any new district opens. |

Everything below was checked on disk on Dec 18, 2026 (about 3:45 AM PT). Status tags:

- **[BUILT & WIRED]**: in `godot_slice/` and live in the build.
- **[STAGED]**: delivered in `studio/handoff/` but not yet in `godot_slice/`.
- **[PARTIAL]**: exists, but only partly covers the goal.
- **[TO BUILD]**: does not exist yet.

---

## 1. Where things stand (verified Dec 18, 2026)

- **Current local HEAD:** `2081e26` `feat(skate): add moldable trick animation system on 23-bone hero rig with ML v2`, committed Dec 17, 2026 at 9:42 PM PT. `main` is **13 ahead of `origin/main`**; push is still held (Issac's call).
- **The M0 scorecard baseline** is the previous commit `f81b1b9` (Dec 17, 9:15 PM PT): **29.2 / 37.5**, demo-ready bar met (`docs/playtest/SKATEPARK_PLAYTEST_REPORT_DEC17.md`).
- **Correction to the Dec 17 gap list:** that report's #1 gap was that the live player still used the procedural `PersonModel`. **`2081e26` fixed that for park riding.** `godot_slice/docs/skatepark_status.md` ("Moldable Trick Animation System & 23-Bone Hero Rig Integration") and `scripts/player.gd` (loads `res://assets/skatepark/harbor_skater_hero.glb` onto `HeroSkaterPivot`) show the live 23-bone `harbor_skater_hero.glb` on the skatepark player in `park_mode`, driven by Codet's v2 `SkateparkBlendBridge.apply_to_skeleton_with_additive_lean()` + `ml_path_bend_policy_skatepark.json` + `MoldableTrickAnim`. `PersonModel` is kept off-board and in town. `2081e26` also wired Codet's v2 NPC `tick_ambient()` peer banter and `session_reputation()` into `skatepark_npc_cast.gd`, and added `tools/moldable_tricks_check.gd` (**PASS 36/36**). **`2081e26` has not been rescored on the 6-pillar scorecard yet.** M1 starts with that rescore.
- **Not yet verified by me:** whether the off-board / on-foot hero also uses the PBR rig. The status doc says `PersonModel` stays "off-board/in town", so treat the on-foot hero as still `PersonModel` until Gamer Grok confirms.

### Status tags used in milestone checklists
See §0.

---

## 2. Milestone overview

| Milestone | Asset goal (playable) | Gate | Status |
|---|---|---|---|
| **M0** | **A Day at the Skatepark**: Harbor End Skatepark test gym | `>= 28.0 / 37.5`, no pillar `< 3.0` | **CLEARED Dec 17, 29.2 / 37.5** (`f81b1b9`) |
| **M1** | **Park-to-Cafe-Row Living Town**: skate out of the park onto Front St / Cafe Row, enter interiors, skate spots tied to class times and NPC schedules | `>= 31.5 / 37.5`, no pillar `< 3.5` | Next |
| **M2** | **Campus Quad, Dorm & First Hacking Loop**: Cafe Row → dorm / Campus Quad / lab interior, CampusOS/HarborNet terminal, first punching-up reputation contract, full school-day routine loop | `>= 33.0 / 37.5`, no pillar `< 3.8` | Planned |
| **M3** | **Harbor Town Vertical Slice: Full Sims + GTA 6 Micro-Loop**: multi-district skate traversal, shops/side-jobs/economy, dynamic multi-tag town reputation | `>= 34.5 / 37.5`, no pillar `< 4.0` | Planned |
| **M4** | **Dedicated Play-Tuned Polish Tail**: feature-locked, tuned only by playtest passes | `>= 35.5 / 37.5`, no pillar `< 4.3` (proposed release bar) | Planned |

Gates rise gradually from the M0 bar (`>= 28.0`, no pillar `< 3.0`). M1's gate is the one fixed by this brief; M2–M4 thresholds are Peyton proposals for the team to confirm at each gate.

---

## 3. M0: Baseline, "A Day at the Skatepark" (CLEARED Dec 17, 29.2 / 37.5)

**Asset goals, all [BUILT & WIRED]:**
- Harbor End Skatepark: flat lot, kicker, funbox, flat rail, quarter pipe, half-pipe, bowl, stair set + down rail. Separately loaded area on the Interiors system, entered by the door at the east end of **Front St** (`x 40`) (`godot_slice/scripts/skatepark/skatepark.gd`).
- HUSKY-inspired physics + Graphy 2 articulated PBR boards `assets/skatepark/husky_skate/harbor_board_stiff.glb` / `harbor_board_soft.glb` (`[U]` truck preset).
- 8/8 articulated 23-bone PBR crowd NPCs (`assets/skatepark/npcs/`: `npc_skater_flannel.glb`, `npc_skater_hoodie.glb`, `npc_spectator_beanie.glb`, `npc_spectator_rainjacket.glb` + `harbor_skater_hero.glb`), 0 capsule fallbacks.
- MELON DIABLO v2 audio: 31 clips in `assets/audio/skatepark/` + all 6 wiring fixes.
- Morning / golden-hour / dusk lighting via `SkateparkTimeController`, Harbor Skate Shack (`assets/skatepark/props/harbor_skate_shack.glb`, exterior prop), festoon lights.

**Scorecard at `f81b1b9`:** P1 4.0 (×1.5) · P2 4.2 (×1.5) · P3 3.5 (×1.0) · P4 4.2 (×1.0) · P5 3.2 (×1.0) · P6 4.0 (×1.5) = **29.2 / 37.5**.
**Checks:** `husky_skate_check` 31/31, `skatepark_check` 60/60, `skatepark_playtest` exit 0, `loop_check -- --loop` 71/71.
**Stills:** `godot_slice/renders/skatepark/day_01_morning.png`, `day_02_golden_hour.png`, `day_03_dusk_lights.png` (mirrored in `builds/day_at_the_skatepark_dec17/shots/`).
**Added after the score in `2081e26`:** live hero rig in `park_mode`, Codet v2 ML/NPC drops, moldable tricks (36/36). Rescore pending.

---

## 4. M1: "Park-to-Cafe-Row Living Town"

**Goal in one sentence:** Jules can skate out of the Harbor End Skatepark onto Front St and the Cafe Row block without a loading seam, step into at least two interiors, and see the skate spots and the crowd change with class times and NPC schedules.

### 4.1 Asset checklist

| # | Asset goal | Verified source / path | Status | Owner |
|---|---|---|---|---|
| M1.1 | Live player on `harbor_skater_hero.glb` (23-bone) while riding in the park | `godot_slice/assets/skatepark/harbor_skater_hero.glb`, `scripts/player.gd` (`HeroSkaterPivot`) | **[BUILT & WIRED]** in `2081e26`; needs rescore + stills | Gamer Grok |
| M1.2 | Codet v2 `SkateparkBlendBridge` additive carve-lean + `MLPathBender` skatepark policy on the hero | `scripts/skatepark/skatepark_blend_bridge.gd` (`apply_to_skeleton_with_additive_lean`), `data/skatepark/ml_path_bend_policy_skatepark.json`; source `studio/handoff/gamer-grok/skatepark_ml/` | **[BUILT & WIRED]** in `2081e26` | Gamer Grok + Codet |
| M1.3 | Moldable trick animation on the hero (8 tricks, 4 presets, `[Y]`) | `scripts/skatepark/moldable_trick_anim.gd`, `data/skatepark/trick_molds.json` | **[BUILT & WIRED]** in `2081e26` (`moldable_tricks_check` 36/36) | Gamer Grok |
| M1.4 | On-foot / off-board Jules on the same PBR hero rig (no visible swap pop when stepping off the board) | `PersonModel` still used off-board per `skatepark_status.md` | **[TO BUILD]** (or confirm already done) | Gamer Grok + Graphy 2 |
| M1.5 | Codet v2 NPC memory / session reputation + peer banter | `scripts/skatepark/skatepark_npc_director.gd`, `data/skatepark/skatepark_roster_and_reactions.json`; source `studio/handoff/gamer-grok/skatepark_npcs/` (bark repeats 56.9% → 28.4% per Codet's audit) | **[BUILT & WIRED]** in `2081e26` | Codet + Gamer Grok |
| M1.6 | 8 articulated PBR NPCs that **cruise lines** (not only hang out) | 8/8 rigs built; cruising not built (Dec 17 gap #2) | **[PARTIAL]** | Gamer Grok + Codet |
| M1.7 | **Seamless** skateable route Harbor End Skatepark ↔ Front St / Cafe Row (no separate-load door seam, board kept) | Today the park is a separately loaded area on the Interiors system, door at east end of Front St `x 40` (`skatepark.gd`); `tools/skatepark_door_check.gd` covers the door enter/exit | **[PARTIAL]**: door works, seamless street connection to build | Gamer Grok |
| M1.8 | Street skate spots on Front St / Cafe Row: curbs, ledges, rails, stairs as grind/manual lines | Street props exist (`assets/skatepark/props/`: `park_bench_cedar.glb`, `grind_rail_flat.glb`, `grind_rail_kinked.glb`, `bike_rack_coastal.glb`); street lines not verified | **[TO BUILD]** | Gamer Grok + Graphy 2 |
| M1.9 | Interior 1: **Cafe Row Coffee** (separate interior, open 06:00–23:00, Mara's menu) | `godot_slice/scenes/interiors/cafe_row_coffee.tscn`, `scripts/interiors/cafe_interior.gd`, `assets/props/cafe/` | **[BUILT & WIRED]** in the free-play loop (`godot_slice/docs/loop_status.md`); must be reachable from the M1 skate route | Gamer Grok |
| M1.10 | Interior 2: **Harbor pawn** (Vic*, used laptop $30) | `godot_slice/scenes/interiors/harbor_pawn.tscn`, `scripts/interiors/pawn_interior.gd` | **[BUILT & WIRED]** in the loop; same reachability requirement | Gamer Grok |
| M1.11 | Optional interior 3: **Harbor Skate Shack** interior | `harbor_skate_shack.glb` is an exterior prop with glowing windows | **[TO BUILD]** | Graphy 2 + Gamer Grok |
| M1.12 | Optional interior 4: **Saltwater Decks** skate shop (Freya Lindqvist) | `studio/handoff/gamer-grok/skate_shop/` (`skate_shop.tscn`, building + 5 props); note places it on Shore Drive | **[STAGED]** | Graphy 2 → Gamer Grok |
| M1.13 | Ambient street traffic on Front St / Cafe Row (cars, van, campus shuttle, bus) | `scripts/traffic/`, `data/traffic_lanes.json`, `tools/traffic_check.gd` | **[BUILT & WIRED]** in town (`traffic_status.md`); must run while skating the M1 route | Gamer Grok |
| M1.14 | Pedestrians on sidewalks/crosswalks along the route | `scripts/traffic/ped_net.gd`, `tools/pedestrian_check.gd` | **[BUILT & WIRED]** in town (`pedestrians_status.md`, peds 15/15 in Dec 12 suite); must react to a skating player | Gamer Grok |
| M1.15 | **Class-time & NPC-schedule coupling** (see §4.2) | NPC director has 4 day phases (morning, midday, golden_hour, dusk) with crowd 4/8/7/6; no class-bell schedule verified on disk | **[PARTIAL]** | Codet + Gamer Grok |
| M1.16 | 3D spatialized NPC wheel / voice emitters + seawall surf | Audio is 2D today (Dec 17 gap #2) | **[TO BUILD]** | MELON DIABLO + Gamer Grok |
| M1.17 | Voiced / comic 3D barks (Fable Silverbrook comic villagers as tone ref) | HUD text barks today | **[TO BUILD]** | MELON DIABLO + Codet |
| M1.18 | Readable time-of-day / schedule HUD cues (clock, phase, "class in 10 min", next crowd shift) | Skate HUD exists (trick style, trucks); schedule cue not verified | **[TO BUILD]** | Gamer Grok + Peyton (copy) |
| M1.19 | Cross-system integration check for M1 | Does not exist | **[TO BUILD]**: proposed `tools/m1_living_town_check.gd` | Gamer Grok |

### 4.2 Skate spots tied to class times and NPC schedules

Before widening the map, each time of day makes a different skate spot the place to be, because of class and NPC schedules. Clock times below are **design targets**, not values read from the build; Codet and Gamer Grok map them onto the existing day phases and the town clock.

| Slot (target) | Day phase | Skate spot | Campus-life link | Crowd / NPC behaviour |
|---|---|---|---|---|
| **Morning pre-class session** (~07:30) | morning | Harbor End Skatepark (flat lot warm-up) | Jules wakes in 3A, skates to class; Cafe Row Coffee opens 06:00 | Small early crowd (director: 4 present, energy .35) |
| **Midday class-bell rush** (~12:00) | midday | Front St / Cafe Row curbs and ledges between the park and the cafe | Students pour out between classes and walk/skate to Cafe Row; traffic and peds at peak | Full crowd (8 present, energy .65); near-miss sidesteps with pedestrians |
| **Afternoon Cafe Row hangout** (~15:30–17:30) | golden_hour | Cafe Row block: benches, rails, curb outside Cafe Row Coffee | After class; Rook*'s gig and Mara's counter are open | Crowd 7, energy .85; Priya filming |
| **Dusk string-light session** (~19:00) | dusk | Harbor End Skatepark under the festoon lights / Skate Shack corner | Evening free time before dorm/late-night routine | Crowd 6, energy .45; crew drifts to boombox curb and ledges |

**Done when:** advancing the clock through all four slots visibly changes where NPCs gather and which spot is busy, and the schedule HUD cue (§M1.18) tells the player why.

### 4.3 M1 6-Pillar Scorecard Gate

Weights from `docs/playtest/SKATEPARK_PLAYTEST_REPORT_DEC17.md`: **P1 ×1.5, P2 ×1.5, P3 ×1.0, P4 ×1.0, P5 ×1.0, P6 ×1.5**, max **37.5**.

**Gate: weighted total `>= 31.5 / 37.5` AND no pillar `< 3.5`, AND zero script errors, AND the cross-system integration check (§6) passes.**

| # | Pillar (weight) | M0 (`f81b1b9`) | M1 target | What earns the M1 target |
|---|---|---:|---:|---|
| P1 | Controls, Feel & Camera (×1.5) | 4.0 | **>= 4.2** | Same feel on street as in park; clean board/foot transitions; camera handles street, curbs, doorways and interiors without clipping |
| P2 | Visuals & Atmosphere (×1.5) | 4.2 | **>= 4.2** | Park → Front St → Cafe Row reads as one place across morning/golden/dusk; interiors match the street palette |
| P3 | Living World & NPCs (×1.0) | 3.5 | **>= 4.0** | NPCs cruise lines, crowd shifts with class times/schedules, memory/reputation visible in reactions |
| P4 | Audio (×1.0) | 4.2 | **>= 4.3** | 3D spatial NPC/surf emitters, street vs park surface rolls, interior ambience crossfade at doors |
| P5 | Animation, Physics & ML (×1.0) | 3.2 | **>= 4.0** | Hero rig on the live player confirmed in stills; additive carve-lean; no pop on mount/dismount |
| P6 | Demo Loop & Stability (×1.5) | 4.0 | **>= 4.2** | One continuous run: park → street → interior → back, across at least two schedule slots, 0 errors |
| | **Weighted** | **29.2** | **>= 31.5** | Example passing set 4.2/4.2/4.0/4.3/4.0/4.2 = 31.5 |

**Automated checks required (all must pass, 0 script errors):**
- Existing: `tools/husky_skate_check.gd` (31/31), `tools/skatepark_check.gd` (60/60), `tools/moldable_tricks_check.gd` (36/36), `tools/skatepark_playtest.gd` (exit 0), `tools/skatepark_door_check.gd`, `tools/loop_check.gd -- --loop` (71/71), `tools/traffic_check.gd`, `tools/pedestrian_check.gd`.
- New **[TO BUILD]**: `tools/m1_living_town_check.gd`, the cross-system integration check (§6).

**Visual stills required (Vulkan Forward+, inspected):** morning pre-class at the park; midday class-bell rush on Front St / Cafe Row with traffic + pedestrians; afternoon Cafe Row hangout; dusk string lights; inside Cafe Row Coffee; the live hero rig carving (proof the `PersonModel` is gone while riding); one mount/dismount pair.

### 4.4 M1 lane ownership

| Lane | Owner | M1 work |
|---|---|---|
| Integration, controls, world, interiors, checks | **Gamer Grok** | Seamless park ↔ Front St route, street skate spots, interior reachability, on-foot hero, HUD schedule cue, `m1_living_town_check.gd`, run all suites |
| Art, lighting, characters, props | **Graphy 2** | Street dressing for Front St / Cafe Row spots, Skate Shack interior (optional), Saltwater Decks integration support, hero rig on-foot look, stills review |
| Audio | **MELON DIABLO** | 3D spatial NPC/surf emitters, voiced/comic bark set, interior ambience beds, street surface rolls |
| ML, mocap, NPC systems | **Codet** | NPC cruising behaviour, class-time/schedule tables, memory/reputation tuning, policy A/B on street terrain |
| Design, scorecard, docs | **Peyton** | Rescore `2081e26`, schedule copy, M1 scorecard roll-up, gate verdict |

---

## 5. M2–M4

### M2: "Campus Quad, Dorm & First Hacking Loop"
**Asset goals:**
- Skateable route Cafe Row → **dorm (3A / Cedar Hall)** → **Campus Quad** → lab interior (College Hill: Learning Commons, Maker Lab per `docs/research/harbor_end_town_map.md`). Route and lab interior: **[TO BUILD]** / verify at M2 kickoff.
- Dorm room dressed with the real PC-build props: `godot_slice/assets/props/dorm/` **[BUILT assets]**, scene integration to verify.
- **CampusOS / HarborNet terminal** in the dorm/lab; the free-play loop already opens the laptop with `[L]` (`loop_status.md`) **[PARTIAL]**.
- **First punching-up reputation contract**: a hack gig against someone who deserves it; a wrong-target hack costs reputation (Dec 11 Phase 4.4). Rook*'s $20 Pixel Arcade router gig is the existing seed **[PARTIAL]**.
- **Full school-day routine loop**: wake → class → midday → afternoon → evening → sleep, with the four needs (Energy, Hunger, Social, Fun) and late-night fatigue (Dec 11 Phase 3.4).
- Class bell and class scenes tied to the M1 schedule slots.

**Gate:** `>= 33.0 / 37.5`, no pillar `< 3.8`, plus the cross-system integration gate (§6) run over a whole school day, including the terminal and the gig.

### M3: "Harbor Town Vertical Slice: Full Sims + GTA 6 Micro-Loop"
**Asset goals:**
- **Multi-district skate traversal**: Cafe Row ↔ Old Mill Square (Mill Square plaza, Tideline Spot, Hill Stairs rails) ↔ College Hill, using the existing town map (`docs/research/harbor_end_town_map.md`).
- **Shops, side jobs, economy**: Saltwater Decks (`studio/handoff/gamer-grok/skate_shop/`, **[STAGED]**), pawn, arcade; a small campus job / budget loop (Fable blacksmith job as a timing-minigame reference, `docs/research/YOUTUBE_REF_QJ5RZUUHEKO_DEC17.md` takeaway 4); PC-build budget.
- **Dynamic multi-tag town reputation** inspired by Fable Silverbrook's reputation cloud and our punching-up ethos: e.g. `kind`, `shrewd`, `punk`, `troublemaker`, tracked per district, with NPC memory and reactions that say *why* (Fable takeaways 1–2, 5). Tags are a design proposal.
- Consequences that persist (reputation sticks until you change minds).

**Gate:** `>= 34.5 / 37.5`, no pillar `< 4.0`, plus the cross-system gate across at least three districts.

### M4: "Dedicated Play-Tuned Polish Tail"
Feature-locked. Only tuned by playtest passes; no new features.
- Camera trauma shake and juice; pop dust particles (Dec 17 gap #3).
- `ReflectionProbe` / GI pass (Dec 17 gap #3).
- Audio mix LUFS targets (use MELON DIABLO's measured levels in `studio/handoff/gamer-grok/skatepark_audio/PLAYTEST_AUDIT_v2.md`; Fable Silverbrook life-sim part measured −17.3 LUFS as a calm-ambience reference).
- Performance and frame pacing.
- Standalone `.x86_64` / Windows export (Godot 4.7.2 export templates are not installed on the box per the Dec 17 report).
- Bug burn-down list, each bug re-checked in a playtest.
- Issac ear check and playtest.
- **Final release bar (proposed):** `>= 35.5 / 37.5`, no pillar `< 4.3`, 0 blocker bugs.

---

## 6. Recurring Cross-System Integration Gate

Rockstar compiled pieces from all areas at each milestone and course-corrected. At our scale, **every milestone ends with one integration build that runs all six systems together**, never scored in isolation.

**The six systems checked together:**
1. **Skate**: HUSKY physics, tricks, grinds, bails, board/foot transitions.
2. **On-foot movement**: walking, running, entering/leaving interiors, mount/dismount.
3. **Traffic**: ambient cars, van, shuttle, bus; braking for people.
4. **Pedestrians**: sidewalks, crosswalks, reactions to a skating player.
5. **Interiors**: door enter/exit, outdoor sim state (traffic, peds, clock) preserved.
6. **Daily routines**: clock, day phases, class times, NPC schedules and hangouts.

**Cross-system check matrix (run in one continuous session):**

| | Skate | On foot | Traffic | Pedestrians | Interiors | Routines |
|---|---|---|---|---|---|---|
| **Skate** | tricks/bails OK | mount/dismount no pop | near-miss / bail vs cars | sidestep, near-miss reactions | ride to door, board kept | spot busy per slot |
| **On foot** | | walk/run feel | crossing at signals | share sidewalks | enter/exit doors | class/cafe hours respected |
| **Traffic** | | | lanes, braking | 0 ped contacts | no lane across door apron | density by time of day |
| **Pedestrians** | | | | routes deterministic | NPCs near doors | crowds shift per schedule |
| **Interiors** | | | | | state preserved | shop hours |
| **Routines** | | | | | | clock advances all systems |

**Rules:**
- One build, one session, one scorecard. Every cell that applies to the milestone must be observed and noted.
- All existing regression suites must stay green (no regressions in Day 1/Day 2 replays, loop, traffic, peds).
- The scorecard uses the exact weights P1 ×1.5, P2 ×1.5, P3 ×1.0, P4 ×1.0, P5 ×1.0, P6 ×1.5 (max 37.5), with one line of evidence per score.
- A milestone is **not** cleared by a system passing alone. If any cell fails, the milestone stays open.
- Proposed automated check for M1: `tools/m1_living_town_check.gd` **[TO BUILD]**; later milestones extend it.

---

## 7. Boundaries
- This update did not edit anything under `godot_slice/`.
- No `git add`, `git commit`, or `git push` was run. The 13 unpushed local commits stay Issac's call.
- Handoff for Gamer Grok: `studio/handoff/gamer-grok/MILESTONE1_ROADMAP_GATE.md`.
