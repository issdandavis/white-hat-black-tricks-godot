# "A Day at the Skatepark" — Team Playtest Scorecard & Benchmark (Dec 17, 2026)

**For:** Issac and the *White Hat, Black Tricks* team (Gamer Grok, Graphy 2, Codet, MELON DIABLO, Peyton)
**From:** Peyton · **Date:** Thu Dec 17, 2026 (PT)
**Trigger:** Issac: "Build the game lwt everyone play test it and compare to a open demo off fable 2 or something that call can play test against it"

**Scope of this pass:** research and this document only. I did **not** modify `godot_slice/`, did **not** run Godot, and did **not** commit or push anything. The benchmark repos were cloned read-only into `/workspace/skatepark-benchmark-verify/` to check their versions and licenses. **Nobody has run any of the benchmarks or the skatepark demo for this scorecard yet**, so every score below starts blank.

**Build under test (read-only check):** local `main` at `859d777`, 9 commits ahead of `origin/main` (`63c1ce0`) and not pushed. It includes the skatepark day-cycle, the coastal environment, the ML policy and 8-skater NPC cast, and the 31-clip audio pack (`godot_slice/docs/skatepark_status.md`). Engine: Godot 4.7.2 Forward+.

---

## 1. Why *Fable II* is the rubric, not a playable benchmark

- *Fable II* (2008) was developed by Lionhead Studios and published by Microsoft Game Studios **for Xbox 360 only** ("Fable II").
- Its only official "demo" was Episode 1 of the Xbox Live downloadable version, and Wikipedia notes that "Episode 1 is no longer available as a demo" ("Fable II").
- There has never been an **official** PC release. An **unofficial**, fan-made Windows recompilation appeared on Sep 21, 2026. It is "not authorized by Microsoft," and it is Windows-only (Carter). It is not open source, not licensed for reuse, and not a Linux build, so **we should not download or use it**.
- **Decision:** use *Fable II* as the **qualitative gold standard** for living-world feel (Bowerstone Market), and run the side-by-side playtest against free, open-source Godot demos that actually run on our Linux box.

**What the *Fable II* living-world bar means, from sources:**
- Bowerstone Market is "a bustling, thriving hub of commerce," with stalls, shops, a tavern, and guards who "patrol this area regularly" ("Bowerstone Market").
- "Every villager in Albion has a name and an occupation," and each has "a personality, which dictates their likes and responses to the player's actions" ("Villager").
- In *Fable II*, NPCs "have a more elaborate routine than the ones in previous games at certain times of the day, all having a wake-up and lay-down time which are announced by the Town Crier" ("Day/Night Cycle").
- Market stalls open 6:00 am–8:00 pm and shops 9:00 am–5:00 pm, and the Town Crier announces openings and closings ("Bowerstone Market").

**Translation for our skatepark (my analysis):** the 8 local skaters should read as named people with habits. They should move to different spots as the day goes from morning to golden hour to dusk, notice what the player does (a landed combo, a bail, a near miss), and react in character rather than all playing the same animation.

---

## 2. Runnable open benchmark demos (verified Dec 17, 2026)

All URLs below returned HTTP 200 on Dec 17, 2026. Versions and licenses were read from the cloned repos.

| Rank | Demo | URL | License | Engine / renderer | Role in the side-by-side |
|---|---|---|---|---|---|
| **1 (top pick)** | **Godot Third Person Shooter Demo** (`godotengine/tps-demo`, `master`, last commit `a82f154` Aug 31, 2026) | [github.com/godotengine/tps-demo](https://github.com/godotengine/tps-demo) | Code: MIT. Assets and music: CC BY 3.0 (`LICENSE.md`) | Godot 4.7 (`config/features`); Forward+ default (no Compatibility override; uses SDFGI) | **Visual craft, third-person camera, character movement polish.** Official Godot demo described as a "Third Person Shooter with high quality assets and lighting." |
| 2 | **Truck Town** (`godotengine/godot-demo-projects/3d/truck_town`, `master` `64e8cd6`, Dec 11, 2026) | [godot-demo-projects/3d/truck_town](https://github.com/godotengine/godot-demo-projects/tree/master/3d/truck_town) | MIT repo; tree and lamp models CC BY 4.0; Kenney icons CC0 | Godot 4.7, Forward+ (README) | **Small-town world + time-of-day moods.** `M` cycles "sunrise, day, sunset, night," `C` changes camera, `L` toggles headlights. Closest open match to our morning → golden hour → dusk pass and to a town feel. |
| 3 | **GodotSkate** (`3deric/godot-skateboarding-game`, `main` `4fad39e`, Aug 24, 2026) | [github.com/3deric/godot-skateboarding-game](https://github.com/3deric/godot-skateboarding-game) | MIT repo license. README credits Kenney textures and characters "based on modified low res metahuman characters by EPIC Games," so don't reuse its assets without checking those terms | Godot 4.5, Mobile renderer | **Skate feel reference:** THPS-inspired ollie, grind/lip, grab, flip, revert, rails and halfpipe colliders. Use it to compare trick responsiveness, not graphics. |

**Also checked, not recommended as a Linux benchmark:**
- **Every Skater** (`baynk/every-skater`, MIT code, Godot 4.7.2 Forward Plus, [github.com/baynk/every-skater](https://github.com/baynk/every-skater)): a polished skate game with "real gravity, grinds without magnets, sound cut from recordings of real skateboarding," which would be a great skate-audio and feel reference. But its instructions say "There is no build for Windows or Linux," and the source needs an 850 MB asset bundle fetched by a zsh script. Treat it as **optional**: only try it from source if Gamer Grok has time, and don't count it until it has been shown to run on our box. Some of its borrowed files are CC BY-SA, and the "Every" logo is not free (`NOTICE.md`).
- **Platformer 3D** and **Ragdoll Physics** (`godot-demo-projects/3d/platformer`, `3d/ragdoll_physics`, MIT, Godot 4.7, Forward+): fine as quick fallback references for `CharacterBody3D` feel and bail ragdolls.
- **Not Pro Skater** (MIT, GL Compatibility) and **Popline Park** (Apache-2.0, Godot 4.5.1 Compatibility, portrait/Android): renderer and format don't match our Forward+ 3D demo.

**Why TPS demo is the top pick:** same engine generation (4.7) and the same Forward+ renderer as our skatepark, official and maintained, third-person camera and character locomotion like ours, and it is the visual-quality bar Godot itself shows off. Truck Town adds the town and time-of-day axis, and GodotSkate adds the skate-mechanics axis.

### How Gamer Grok can run them (Linux box)

```bash
# Already cloned read-only for verification:
ls /workspace/skatepark-benchmark-verify/   # tps-demo  godot-demo-projects  godot-skateboarding-game  every-skater

GODOT=/workspace/gamedev/bin/godot          # 4.7.2.stable.official.ed1daf0bf

# 1) TPS demo (first open imports ~819 MB of assets; expect a wait)
$GODOT --path /workspace/skatepark-benchmark-verify/tps-demo --import
$GODOT --path /workspace/skatepark-benchmark-verify/tps-demo

# 2) Truck Town (M = mood, C = camera)
$GODOT --path /workspace/skatepark-benchmark-verify/godot-demo-projects/3d/truck_town --import
$GODOT --path /workspace/skatepark-benchmark-verify/godot-demo-projects/3d/truck_town

# 3) GodotSkate (project lives in Skategame/; made for 4.5, so 4.7.2 may offer to convert — run on a copy)
cp -r /workspace/skatepark-benchmark-verify/godot-skateboarding-game /workspace/skatepark-benchmark-verify/godotskate-run
$GODOT --path /workspace/skatepark-benchmark-verify/godotskate-run/Skategame --import
$GODOT --path /workspace/skatepark-benchmark-verify/godotskate-run/Skategame

# Our demo
$GODOT --path /workspace/college-hacker-game/godot_slice res://scenes/skatepark/skatepark.tscn
```

Our skatepark controls, from `godot_slice/README.md` and the status doc: **Q** board, **W** push, **Space** ollie, grind by landing on a rail/ledge, **Ctrl** manual, **E** pick up board, **L** cycle morning → golden → dusk, **M** mute/unmute skatepark audio. Benchmarks are for **reference only**. Don't copy their assets into our repo without checking the licenses above.

---

## 3. Scoring rubric (1–5 per pillar)

**Scale:** 1 = broken / placeholder · 2 = works but rough · 3 = solid prototype · 4 = polished, close to the benchmark · 5 = matches or beats the benchmark / *Fable II* bar.
**Rule:** score our demo and the matching benchmark in the same sitting, on the same machine, and write one line of evidence per score (what you saw, when, which phase).

| # | Pillar | Benchmark to compare against | 3 = solid prototype | 5 = gold standard |
|---|---|---|---|---|
| 1 | **Controls, Skate Feel & Camera** | GodotSkate (tricks), TPS demo (camera) | Push, ollie, grind, manual respond reliably; camera mostly keeps up | Instant, readable response; charged ollie, grinds, manuals/reverts feel deliberate; camera never clips, snaps or loses the rider; zero input jank |
| 2 | **Visual Craft, Lighting & World Cohesion** | TPS demo (lighting/materials), Truck Town (moods) | Coastal kit present; phases differ clearly | Morning → golden hour → dusk each look intentional; consistent materials; skyline/strait/mountains read as a place; skater silhouette readable in every phase |
| 3 | **Living World & NPC Reactivity** (*Fable II* test) | *Fable II* rubric (§1); Truck Town for town mood | 8 skaters move around and sometimes react | Skaters feel like named locals: different spots by time of day, distinct reactions to combos, bails, near misses; barks readable; never mannequins |
| 4 | **Audio & Spatial Atmosphere** | Every Skater (optional, recorded skate sound); MELON DIABLO preview | Sounds trigger on the right events | Concrete vs wood rolls differ; grinds and lock-ins convincing; ambience crossfades smoothly across phases; combo chimes rewarding; music, ambience and SFX balanced; no clicks or loop seams |
| 5 | **Animation, Physics & ML Polish** | TPS demo (locomotion), Ragdoll demo (bails) | Tricks animate; bails recover | Carve lean on banks, clean mocap transitions, landing compression and recovery, bails and get-ups without clipping, sliding or seam artifacts |
| 6 | **"One More Run" Demo Loop & Polish** | All | Playable start to finish | Strong first 60 seconds; clear HUD (ollie charge, grind/manual/lip balance, combo); stable frame rate; no crashes or blockers; you want another run |

**Suggested weighting (quality first):** pillars 1, 2 and 6 ×1.5; pillars 3, 4, 5 ×1.0. Max weighted = 37.5. **Demo-ready bar [suggestion]:** no pillar below 3, weighted total ≥ 28, and zero blocker bugs.

### Score sheet (fill in during the playtest)

| Pillar | Gamer Grok | Graphy 2 | Codet | MELON DIABLO | Peyton | Avg | Benchmark score |
|---|---|---|---|---|---|---|---|
| 1 Controls, Skate Feel & Camera | | | | | | | |
| 2 Visual Craft, Lighting & World Cohesion | | | | | | | |
| 3 Living World & NPC Reactivity | | | | | | | |
| 4 Audio & Spatial Atmosphere | | | | | | | |
| 5 Animation, Physics & ML Polish | | | | | | | |
| 6 "One More Run" Loop & Polish | | | | | | | |

---

## 4. Per-teammate playtest checklists

Every reviewer ends with **top 3 fixes, ranked**, each with: what happened · where/when (phase, spot) · expected vs seen · suggested owner · severity (blocker / major / minor).

### Gamer Grok · Game dev (owner: integration, controls, loop)
- [ ] Fresh launch of `scenes/skatepark/skatepark.tscn`; time from launch to first push.
- [ ] Push, carve, charged ollie (tap vs full), grind on rail and ledge, manual, revert, lip stall, bail and board pickup.
- [ ] Camera in bowl, in vert air, on bail, near walls and kiosk: any clipping or snapping?
- [ ] Press **L** through all three phases while riding; press **M** and confirm it mutes skatepark audio (the README also lists **M** as the town map, so check for a conflict).
- [ ] Play GodotSkate and TPS demo for 5 minutes each; note where our response or camera feels worse.
- [ ] Log FPS, errors and warnings from the console.

### Graphy 2 · Graphics & Art Direction (owner: visuals, lighting, characters)
- [ ] Compare each phase against the TPS demo and Truck Town moods: exposure, shadow softness, color, material consistency.
- [ ] Check backdrop: strait, headland, mountains, sky band edges; any visible seams or hard cutoffs.
- [ ] Skater silhouette and readability at morning, golden hour and dusk; NPC variety.
- [ ] Known issue to verify: pale hip-seam sliver on `harbor_skater_hero.glb` under extreme banked-wall carve lean (`skatepark_status.md`).
- [ ] Props, decals, puddle reflections, streetlamp pools at dusk; floating or intersecting geometry.
- [ ] Still-image first look (not a playtest): the 20:12 renders `day_01..03` show the coastal kit in place, but the ramps and cedar walls read as flat tan shapes, the trees are simple low-poly cones, and the NPC figures are plain blocky bodies. Worth checking in motion.

### Codet · ML / NPC systems (owner: skate ML, mocap blends, NPC cast)
- [ ] A/B the skatepark ML policy vs Graphy 2's baseline (`set_ml_policy`) on banked carve and landings.
- [ ] Watch mocap transitions: push → carve → ollie → land → bail → get-up; look for pops or foot sliding.
- [ ] Follow each of the 8 skaters across morning, golden hour and dusk: do they rotate spots and change activity?
- [ ] Trigger a clean combo, a 3x/5x milestone, a minor bail and a hard bail: does each skater react distinctly (cheer, wince, check-in, retrieve board)?
- [ ] Compare the live reactions against `demo_day_timeline_seed7.json`.
- [ ] *Fable II* test: could you describe each skater as a person with a habit?

### MELON DIABLO · Sound & Music (owner: audio pack)
- [ ] Roll loops: concrete vs wood vs cedar; speed scaling smooth; no clicks at loop points.
- [ ] Pushes, ollie pops, landings, grind lock-ins, metal vs stone grind loops, bails.
- [ ] Combo chimes 01–04, bank and drop: timing and reward feel.
- [ ] Ambience crossfade morning → golden → dusk; music loop sits under SFX.
- [ ] Ear-check items from the pack notes: `skate_ollie_pop_03` and `skate_land_concrete_03` are very short; the faint join in `skate_grind_metal_loop`.
- [ ] Compare mix clarity with the TPS demo and, if run, Every Skater.

### Peyton · Design & research (owner: scorecard roll-up)
- [ ] Collect all five reviews; merge duplicates; keep each reviewer's wording.
- [ ] Fill the score sheet averages and benchmark scores.
- [ ] Produce one ranked fix list across the team, blockers first, with owners.
- [ ] Check every claim against evidence (screenshots, logs, timestamps); mark anything unverified.
- [ ] Summarize for Issac in plain language; flag the unpushed local commits as his call.

---

## 5. Playtest output template

```
Reviewer:            Build: 859d777 (or newer)      Date/time (PT):
Benchmarks played:   TPS demo / Truck Town / GodotSkate / other
Scores (1–5):  P1 __  P2 __  P3 __  P4 __  P5 __  P6 __
Top 3 fixes (ranked):
 1. [severity] what · where/when · expected vs seen · owner
 2.
 3.
Bugs / blockers:
Best moment of the run:
```

---

## Works Cited

"Bowerstone Market." *The Fable Wiki*, Fandom, [fable.fandom.com/wiki/Bowerstone_Market](https://fable.fandom.com/wiki/Bowerstone_Market). Accessed 17 Dec. 2026.

Carter, Ethan. "Fable 2 Unofficial PC Port Arrives 18 Years After Xbox 360 Release." *HappyGamer*, 22 Sept. 2026, [happygamer.com/fable-2-unofficial-pc-port-18-years-165310](https://happygamer.com/fable-2-unofficial-pc-port-18-years-165310/). Accessed 17 Dec. 2026.

"Day/Night Cycle." *The Fable Wiki*, Fandom, [fable.fandom.com/wiki/Day/Night_Cycle](https://fable.fandom.com/wiki/Day/Night_Cycle). Accessed 17 Dec. 2026.

"Every Skater." *GitHub*, Baynk, [github.com/baynk/every-skater](https://github.com/baynk/every-skater). Accessed 17 Dec. 2026.

"Fable II." *Wikipedia*, [en.wikipedia.org/wiki/Fable_II](https://en.wikipedia.org/wiki/Fable_II). Accessed 17 Dec. 2026.

"Godot Demo Projects." *GitHub*, Godot Engine contributors, [github.com/godotengine/godot-demo-projects](https://github.com/godotengine/godot-demo-projects). Accessed 17 Dec. 2026.

"Godot Third Person Shooter Demo." *GitHub*, Godot Engine contributors, [github.com/godotengine/tps-demo](https://github.com/godotengine/tps-demo). Accessed 17 Dec. 2026.

"GodotSkate." *GitHub*, Eric Schubert, [github.com/3deric/godot-skateboarding-game](https://github.com/3deric/godot-skateboarding-game). Accessed 17 Dec. 2026.

"Villager." *The Fable Wiki*, Fandom, [fable.fandom.com/wiki/Villager](https://fable.fandom.com/wiki/Villager). Accessed 17 Dec. 2026.
