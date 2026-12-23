# Deep Dive 10 — Tony Hawk's Pro Skater (THPS 1+2 / Neversoft Original)

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/WORLD_ART_SKATE_TRAILS_DEC9.md`
- `/workspace/college-hacker-game/art-work/research/MOVEMENT_ANIMATION_RESEARCH_DEC5.md`
- `/workspace/college-hacker-game/docs/research/SKATEPARK_MECHANICS_BULLY_THPS_DEC12.md`
- `/workspace/college-hacker-game/docs/research/SKATEPARK_PLAYTEST_BENCHMARK_DEC17.md`

---

## 1. Making Of
- **Studios:** Original *THPS* (1999) by **Neversoft** (Woodland Hills, CA; published by Activision); *THPS 1+2* remaster (2020) by **Vicarious Visions**.
- **Engines:** Original PS1 *THPS* ran on Neversoft's custom C++ engine evolved directly from their 3D action game *Apocalypse* (Bruce Willis), repurposed in under a year into a fluid trick-chaining physics sandbox ([VG247 Making Of](https://www.vg247.com/the-making-of-tony-hawks-pro-skater); [The Ringer Oral History](https://www.theringer.com/2019/08/30/video-games/oral-history-tony-hawk-pro-skater-soundtrack-les-claypool-neversoft-activision)). *THPS 1+2* rebuilt the visuals in **Unreal Engine 4** while preserving Neversoft's exact legacy handling/physics feel.
- **Sources:**
  - *Tony Hawk and Neversoft tell the story of making THPS* (VG247, 2020) — https://www.vg247.com/the-making-of-tony-hawks-pro-skater
  - *Tricks, Kickflips, and Thumbsticks: An Oral History of THPS* (The Ringer, 2019) — https://www.theringer.com/2019/08/30/video-games/oral-history-tony-hawk-pro-skater-soundtrack-les-claypool-neversoft-activision
  - *Behind the Scenes - Tony Hawk's Pro Skater* — https://www.youtube.com/watch?v=TwTYs_l4igY

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *Tony Hawk's Pro Skater 1+2 | Gameplay Walkthrough FULL GAME (No Commentary)* — https://www.youtube.com/watch?v=3oPbQbYRDsw (**30.0 minutes**, 03:00–33:00, 20 sampled frames) — Contact sheet: `sheets/10_tony_hawk_pro_skater_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Camera & movement feel:** Low, snappy chase camera that tilts subtly into bowls (`03:36`, `21:47`) and pulls back just enough on big air (`18:45`) so you always see your landing ramp. Skater animations read instantly in silhouette — crouched ollie wind-up, crisp board flip, arms out for balance on grinds (`17:14`, `20:16`).
- **Level art & line readability:** Every grindable ledge, rail, and coping strip is visually highlighted by **material contrast and lighting** — worn waxed metal edges, yellow hazard stripes (`32:24`), glowing street lamps along concrete curbs (`14:12`, `15:43`), and painted bowl graphics (`03:36`, `08:08`) that naturally guide your eye along flow lines.
- **UI:** Masterclass in peripheral skate HUD: tiny curved **balance meter right beside the skater** (`20:16`) so your eyes never leave the rail, crisp bottom-center trick combo ticker, and minimal top-left Special bar.
- **What works / what doesn't:** Works: effortless visual flow-line signposting, crisp skater silhouette/pose readability, zero-clutter balance arc. Doesn't work for us: arcade moon-gravity 15-foot airs and 2-minute score timers don't fit a grounded college RPG.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Neversoft initially tried realistic skateboarding physics and found it frustrating and slow; their breakthrough was **magnetic rail-snapping + forgiving landing alignment + clear pose anticipation** (holding crouch to wind up an ollie). Vicarious Visions' biggest challenge on *THPS 1+2* was modernizing lighting/materials in UE4 without breaking muscle-memory timing — they ported Neversoft's core handling code underneath the new renderer ([VG247](https://www.vg247.com/the-making-of-tony-hawks-pro-skater)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Visual signposting of skateable campus edges:** Give Harbor End's skateable concrete benches, planters, and handrails subtle **waxed sheen + scuffed dark rubber/paint marks** so players spot skate lines naturally without glowing arcade arrows.
- **Borrow — Snappy skater pose anticipation:** Make Jules's crouch-to-ollie, kick-push, and rail-balance poses read crisply in silhouette (clear knee bend, extended balance arms, leaning into carves).
- **Borrow — Subtle world-adjacent balance arc:** If we include rail grinds/manuals in our BullySkate system, place a tiny clean arc near Jules's hip (`20:16`) rather than in a screen corner.
- **Do NOT borrow:** Don't give Jules superhuman 12-foot arcade jumps or score-attack timers; blend *THPS*'s pose clarity with *Bully*/*Skate 3*'s grounded street scale.
