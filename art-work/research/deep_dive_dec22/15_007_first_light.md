# Deep Dive 15 — 007 First Light (2026)

**Builds on existing project research:**
- `/workspace/college-hacker-game/art-work/research/ACADEMY_GODFATHER_ORIGINS_ART_DEC10.md`
- `/workspace/college-hacker-game/docs/research/CREATIVE_DIRECTION_007_GODFATHER_ORIGINS_DEC10.md`

---

## 1. Making Of
- **Studio:** IO Interactive (Copenhagen / Malmö / Barcelona); self-published (released May 2026).
- **Engine:** **Glacier Engine** (IO Interactive's proprietary in-house C++ engine, evolved from *Hitman: World of Assassination* with upgraded volumetric lighting, global illumination, crowd/AI simulation, and seamless stealth-to-action transitions) ([GamingBolt Glacier Deep Dive](https://gamingbolt.com/007-first-light-developers-discuss-the-glacier-engine-in-new-behind-the-scenes-video); [Inside 007 First Light — Glacier Engine Video](https://www.youtube.com/watch?v=m0SJ9i9RtRg)).
- **Art pipeline & environmental storytelling:** In a November 2026 *80.lv* interview, IOI's environment artists explained how *007 First Light* builds spaces that narrate story and guide player movement through **architectural framing, lighting contrast, and lived-in prop clusters** rather than HUD arrows ([80.lv — Designing Environments That Tell a Story for 007 First Light](https://80.lv/articles/designing-environments-that-tell-a-story-for-007-first-light); [Outsider Gaming Documentary Coverage](https://outsidergaming.com/how-007-first-light-was-made/)).

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *007 FIRST LIGHT Gameplay Walkthrough FULL GAME (No Commentary)* — https://www.youtube.com/watch?v=VbxqFmKRcsE (**30.0 minutes**, 10:00–40:00, 20 sampled frames) — Contact sheet: `sheets/15_007_first_light_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Camera & staging:** Tight, confident over-the-shoulder third-person camera (`16:39`, `19:41`, `21:12`, `30:18`) that keeps the protagonist's shoulders off-center so doorways, corridors, and guard patrols read clearly ahead. Notice how there is almost **zero persistent HUD** across the entire 30-minute stretch!
- **Lighting as wayfinding (huge lesson!):** Look at `15:08`, `16:39`, `21:12`, `24:14`, and `34:51`: IOI frames every objective doorway or infiltration threshold with a **warm amber light pool** set against cool slate-blue/teal surroundings (`13:37`, `22:43`, `27:16`). Your eye is magnetically pulled to the next door or vent without a single floating waypoint.
- **Color-coded silhouette pop:** In dark industrial/bunker rooms (`24:14`, `30:18`, `33:20`), key characters wear vivid safety-orange jumpsuits that pop instantaneously against desaturated steel and concrete.
- **What works / what doesn't:** Works: masterclass in zero-HUD architectural wayfinding, warm-doorway-in-cool-world lighting, grounded young-recruit origin pacing. Doesn't work for us: lethal spy violence and gritty dark bunkers don't match our sunny/cozy PG college comedy, though the *lighting grammar* translates directly to nighttime campus sneaking.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** IOI had to expand Glacier beyond *Hitman*'s methodical clockwork sandboxes to support faster, more cinematic young-Bond set pieces, vehicle/traversal moments, and dramatic lighting shifts (even aurora skies at `37:53`) while keeping Glacier's signature systemic environmental storytelling intact ([80.lv](https://80.lv/articles/designing-environments-that-tell-a-story-for-007-first-light); [GamingBolt](https://gamingbolt.com/007-first-light-developers-discuss-the-glacier-engine-in-new-behind-the-scenes-video)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — Warm-threshold wayfinding:** In Harbor End at dusk/night (or inside dim campus wings), light the *openable/relevant doorway* with a warm 2800K hallway spill against cooler surrounding rooms so players navigate naturally with minimal HUD waypoints.
- **Borrow — High-contrast faction/role color accents in dim scenes:** Give campus security vests, maintenance jackets, or key quest NPCs one bold readable color accent so they never vanish into shady interiors.
- **Borrow — Clean zero-HUD exploration default:** Hide health/objective widgets during calm campus exploration and fade them in only when relevant.
- **Do NOT borrow:** Don't adopt lethal espionage violence or oppressively dark industrial palettes.
