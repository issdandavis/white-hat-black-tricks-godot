# Deep Dive 13 — High on Life (2022)

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/SLY_HIGH_ON_LIFE_DEC9.md`

---

## 1. Making Of
- **Studio:** Squanch Games (Burbank, CA / Raleigh, NC); self-published.
- **Engine:** **Unreal Engine 4** (leveraging physically based rendering, subsurface scattering on creature skin, volumetric fog, and dynamic dialogue/branching triggers tied to player gaze and proximity) ([Unreal Engine Developer Interview](https://www.unrealengine.com/developer-interviews/high-on-life-pushes-the-frontiers-of-comedy-in-video-games)).
- **Art pipeline & look:** Squanch Games deliberately anchored absurd cartoon silhouettes and bright alien comedy inside **full realistic PBR lighting, roughness, and subsurface materials** — never using flat cel-shading or ink outlines. Ordinary suburban Earth interiors (`12:06`, `21:12`) use grounded PBR wood, leather, and drywall so the contrast with goofy characters hits even harder.
- **Sources:**
  - *High on Life pushes the frontiers of comedy in video games* (Unreal Engine, 2022) — https://www.unrealengine.com/developer-interviews/high-on-life-pushes-the-frontiers-of-comedy-in-video-games
  - *High on Life UE4 Environment Breakdown* (James Nicholson) — https://www.jnicholsondesign.com/high-on-life

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *High On Life | Full Game Walkthrough (No Commentary)* — https://www.youtube.com/watch?v=Kucf48iiNhE (**30.0 minutes**, 10:00–40:00, 20 sampled frames) — Contact sheet: `sheets/13_high_on_life_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Realistic PBR + cartoon-funny proof of concept:** Compare `12:06` and `21:12` (a totally believable suburban house with realistic leather couch speculars, warm hallway bounce, and stair balusters) with `13:37`, `19:41`, `24:14`, `27:16`, and `31:49` (chunky, bright, absurdly expressive characters with big readable eyes and bold color-blocked outfits). The realism of the lighting makes the comedy *funnier*, not less cartoon.
- **Signage, clutter & visual humor:** Shops like *Mr. Keep* (`19:41`) and *Shady's* (`31:49`, `33:20`) pack walls with readable comedic posters, hand-lettered signs, and playful pop-up billboards (`18:10`) that reward looking around.
- **Lighting & atmosphere:** Transitions smoothly from crisp sunny suburbs (`10:36`) to neon-warm bazaar alleys (`15:08`, `25:45`, `36:22`) and misty chartreuse-gold marsh docks (`30:18`, `31:49`).
- **UI:** Clean bottom-left health/shield bars + snappy diegetic screen terminals (`22:43`) and joke warning popups (`18:10`).
- **What works / what doesn't:** Works: proves realistic PBR + cartoon-funny characters works without toon shaders; dense environmental jokes; super-readable character eyes/silhouettes. Doesn't work for us: *High on Life*'s M-rated crude humor and constant rapid-fire chatter would violate our PG college-comedy tone.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Squanch Games noted in their Unreal Engine interview that comedy timing breaks if NPCs stand frozen waiting for scripted cutscenes. They built proximity- and gaze-reactive dialogue systems so characters interrupt, react to where the player looks, and keep moving naturally in-world ([Unreal Engine](https://www.unrealengine.com/developer-interviews/high-on-life-pushes-the-frontiers-of-comedy-in-video-games)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Realistic PBR rooms + bold expressive character silhouettes:** Keep Harbor End's wood, brick, leather, and concrete grounded in realistic PBR roughness/lighting while letting character proportions, eye readability, and comedic posture carry the cartoon-funny charm (zero cel outlines).
- **Borrow — Environmental comedy via campus flyers, posters & shop signs:** Populate Harbor State College bulletin boards, dorm walls, and downtown storefronts with crisp, readable PG visual jokes (absurd campus club flyers, broken-printer notes, student-run cafe boards).
- **Borrow — Gaze/proximity micro-reactions:** Trigger subtle head-turns and one-liner barks when Jules stares at an NPC or lingers near a funny prop.
- **Do NOT borrow:** Keep everything strictly PG — none of *High on Life*'s M-rated gross-out humor or nonstop talking-weapon noise.
