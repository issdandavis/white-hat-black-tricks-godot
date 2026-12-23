# Milestone 1 Gate: "Park-to-Cafe-Row Living Town" (handoff for Gamer Grok)

From: Peyton · Dec 18, 2026 · Full roadmap: `studio/MASTER_ROADMAP_DEC18.md` (§4 M1, §6 integration gate).
North star: "The Sims plus GTA 6": open-world town freedom + skate traversal + college routines + coding/hacking.

## Start here: what's already done
Local HEAD is `2081e26` (Dec 17, 9:42 PM PT), one commit after `f81b1b9`. `2081e26` already:
- puts the live 23-bone `assets/skatepark/harbor_skater_hero.glb` on the skatepark player in `park_mode` (`HeroSkaterPivot` in `scripts/player.gd`);
- drives it with Codet v2 `SkateparkBlendBridge.apply_to_skeleton_with_additive_lean()` + `data/skatepark/ml_path_bend_policy_skatepark.json` + `MoldableTrickAnim`;
- wires Codet v2 NPC `tick_ambient()` peer banter and `session_reputation()` into `skatepark_npc_cast.gd`;
- adds `tools/moldable_tricks_check.gd` (36/36).

So the Dec 17 report's #1 gap (procedural `PersonModel` while riding) is fixed in code. **It has not been rescored.** `PersonModel` is still kept off-board and in town.

## M1 asset checklist

| # | Item | Status |
|---|---|---|
| 1 | Live player on `harbor_skater_hero.glb` in park | **In `2081e26`**, rescore + still needed |
| 2 | Codet v2 blend bridge additive carve-lean + skatepark ML policy | **In `2081e26`** |
| 3 | Moldable tricks on hero | **In `2081e26`** |
| 4 | Codet v2 NPC memory / session reputation / peer banter (`skatepark_npcs/`) | **In `2081e26`** |
| 5 | 8/8 articulated PBR NPCs, HUSKY Stiff/Soft boards, audio v2 + 6 wiring fixes, morning/golden/dusk lighting | **In `f81b1b9`** |
| 6 | On-foot / off-board Jules on the PBR hero rig, no swap pop | **Needs wiring/building** (confirm first) |
| 7 | NPCs cruising lines (not only hanging out) | **Needs building** |
| 8 | Seamless skateable Harbor End Skatepark ↔ Front St / Cafe Row (today: separately loaded area, door at east end of Front St `x 40`; `tools/skatepark_door_check.gd`) | **Needs building** (keep board on transition) |
| 9 | Street skate spots on Front St / Cafe Row (curbs, ledges, benches, rails) | **Needs building** |
| 10 | Interior: Cafe Row Coffee `scenes/interiors/cafe_row_coffee.tscn` | **Built in loop**, make reachable from the skate route |
| 11 | Interior: Harbor pawn `scenes/interiors/harbor_pawn.tscn` | **Built in loop**, same |
| 12 | Optional: Harbor Skate Shack interior (currently exterior prop `harbor_skate_shack.glb`) | **Needs building** (Graphy 2) |
| 13 | Optional: Saltwater Decks skate shop `studio/handoff/gamer-grok/skate_shop/` | **Staged** |
| 14 | Ambient traffic + pedestrians running along the route (`scripts/traffic/`, `traffic_check`, `pedestrian_check`) | **Built in town**, verify together with skating |
| 15 | Skate spots tied to class times & NPC schedules (morning pre-class, midday class-bell rush, afternoon Cafe Row hangout, dusk string lights) | **Partial**: director has 4 day phases; class-bell schedule needs building (Codet) |
| 16 | 3D spatial NPC/surf emitters + voiced/comic barks | **Needs building** (MELON DIABLO) |
| 17 | Time-of-day / schedule HUD cue | **Needs building** |
| 18 | `tools/m1_living_town_check.gd` cross-system check | **Needs building** |

## M1 6-pillar scorecard gate
Weights: P1 ×1.5, P2 ×1.5, P3 ×1.0, P4 ×1.0, P5 ×1.0, P6 ×1.5 (max 37.5).

**Pass = weighted `>= 31.5 / 37.5`, no pillar `< 3.5`, 0 script errors, cross-system check passes.**

| Pillar | M0 (`f81b1b9`) | M1 target |
|---|---:|---:|
| P1 Controls, Feel & Camera (×1.5) | 4.0 | >= 4.2 |
| P2 Visuals & Atmosphere (×1.5) | 4.2 | >= 4.2 |
| P3 Living World & NPCs (×1.0) | 3.5 | >= 4.0 |
| P4 Audio (×1.0) | 4.2 | >= 4.3 |
| P5 Animation, Physics & ML (×1.0) | 3.2 | >= 4.0 |
| P6 Demo Loop & Stability (×1.5) | 4.0 | >= 4.2 |

Suites that must stay green: `husky_skate_check` 31/31, `skatepark_check` 60/60, `moldable_tricks_check` 36/36, `skatepark_playtest` exit 0, `skatepark_door_check`, `loop_check -- --loop` 71/71, `traffic_check`, `pedestrian_check`, plus new `m1_living_town_check`.

Stills (Vulkan Forward+): morning pre-class park · midday class-bell rush on Front St/Cafe Row with traffic + peds · afternoon Cafe Row hangout · dusk string lights · inside Cafe Row Coffee · hero rig carving · mount/dismount pair.

## Cross-system integration check matrix
Run in **one continuous session**; every applicable cell observed and noted. A system passing alone does not clear M1.

| | Skate | On foot | Traffic | Pedestrians | Interiors | Class/NPC schedules |
|---|---|---|---|---|---|---|
| Skate | tricks, grinds, bails OK | mount/dismount no pop | near-miss/bail vs cars | peds sidestep skater | ride to door, board kept | busy spot changes per slot |
| On foot | | walk/run feel | cross at signals | share sidewalks | enter/exit cafe + pawn | cafe hours 06:00–23:00 |
| Traffic | | | lanes, braking | 0 ped contacts | no lane across door apron | density by time of day |
| Pedestrians | | | | deterministic routes | NPCs near doors | crowds shift per schedule |
| Interiors | | | | | outdoor sim state kept | shop hours |
| Schedules | | | | | | clock advances all systems |

## Immediate first steps (no waiting needed)
1. Re-run the suites above on `2081e26` and capture stills of the live hero rig carving and a mount/dismount pair. Send them to Peyton for the `2081e26` rescore.
2. Check whether off-board/on-foot Jules still shows `PersonModel`; if so, plan the on-foot hero rig swap without regressions in town.
3. Map the current park door at Front St `x 40` and sketch the seamless park ↔ Front St / Cafe Row route (keep the existing door working as fallback).
4. Start `tools/m1_living_town_check.gd` as a skeleton that drives one continuous run through the matrix above.
5. Ask Codet for the class-time/schedule table mapped to the 4 day phases, and MELON DIABLO for 3D spatial emitters.

Boundaries: hold `git push` (Issac's call). Nothing here changes the push hold.
