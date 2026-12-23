# Deep Dive 21 — Assassin's Creed (Crowds — Focus on Unity / AnvilNext 2.0)

**Builds on existing project research:**
- Referenced by Issac on Dec 16 specifically for **crowds**; paired with `/workspace/college-hacker-game/docs/research/AI_VILLAGE_NPC_LOGIC_DEC16.md`.

---

## 1. Making Of
- **Studio:** Ubisoft Montreal (with Ubisoft's global co-dev studios); published by Ubisoft (*Assassin's Creed Unity*, 2014).
- **Engine:** **AnvilNext 2.0** — built specifically to render **thousands of concurrent Parisian citizens** in revolutionary squares, seamless enterable building interiors, and physically based baked global illumination ([Ubisoft Anvil Engine Overview](https://www.mycplus.com/game-development/game-engines/ubisoft-anvil-game-engine/)).
- **Crowd Tech (GDC):** At **GDC 2015** (*Massive Crowd on Assassin's Creed Unity: AI Recycling*), Ubisoft Montreal revealed how they simulated massive crowds without melting the CPU: **AI Level of Detail (AI-LOD) and Agent Recycling** — only the closest ~10–30 NPCs run full individual behavior/pathfinding/cloth; mid-ring NPCs run lightweight group steering/flock animations; distant crowds are hardware-instanced low-LOD meshes sharing animation cycles, and agents recycle seamlessly as the player moves ([GDC Vault — Massive Crowd AI Recycling](https://www.gdcvault.com/play/1022411/massive-crowd-on-assassin-s); [Developing Systemic Crowd Events](https://www.youtube.com/watch?v=FaV88JAWnbQ)).

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Video examined:**
  1. *ASSASSIN'S CREED UNITY Gameplay Walkthrough FULL GAME (No Commentary)* — https://www.youtube.com/watch?v=35tL1atDodM (**30.0 minutes**, 20:00–50:00, 20 sampled frames) — Contact sheet: `sheets/21_assassins_creed_crowds_sheet.jpg`
- **Total footage examined:** **30.0 minutes**.
- **Crowd feel & density (key Issac reference!):** Look at `25:08` and `37:16` — crowds aren't uniformly spaced zombies marching in parallel lines. They form **organic social clusters** (small groups arguing, watching, queueing by carriages, stepping aside with shoulder-turn animations as Arno weaves through). Even 30–50 NPCs arranged in smart clusters make a courtyard look packed!
- **Seamless interior/exterior flow:** Look at `26:39`, `31:12`, `38:47`, `40:18`: stepping straight through open windows and doorways from bright Paris streets into warm candlelit parlors with zero loading screen makes the city feel truly three-dimensional.
- **Faces & lighting:** Warm golden-hour and candlelight interior GI (`28:10`, `29:41`, `34:14`, `41:49`) looks remarkably modern even 12 years later.
- **What works / what doesn't:** Works: clustered social crowd staging, gentle physical shoulder-parting when walking through people, seamless open-door interiors. Doesn't work as well: *Unity*'s infamous launch-day LOD pop-in when crowds swapped meshes too close to the camera.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Rendering thousands of unique-looking citizens on 2014 console CPUs required **modular clothing/hat/palette tinting** (one shared base skeleton + swapped hats/jackets/color palettes) plus **tiered AI-LOD** so distant NPCs cost almost zero CPU/draw calls ([GDC Vault](https://www.gdcvault.com/play/1022411/massive-crowd-on-assassin-s)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — 3-Tier Campus Crowd AI-LOD (built for GTX 1660 Ti 6 GB):**
  - **Tier 1 (0–15 m, ~8–12 NPCs):** Full 55-bone rig, 38 facial blendshapes, gaze reactions, and shoulder-parting avoidance when Jules walks/skates past.
  - **Tier 2 (15–40 m, ~15–25 NPCs):** Simplified animation loop + reduced shadow casting + clustered conversation poses (2–4 students talking on benches/steps).
  - **Tier 3 (40 m+):** `MultiMeshInstance3D` / low-LOD distant walkers with palette-tinted hoodies/jackets so the Harbor State quad looks bustling between classes without blowing our draw-call budget.
- **Borrow — Clustered social staging:** Place campus crowds in natural pockets (coffee line, library steps, quad lawn groups) rather than evenly scattered lone walkers.
- **Do NOT borrow:** Don't try to spawn 2,000 revolutionary rioters; 35–60 well-clustered, color-varied students will make Harbor State College feel genuinely alive at 60 fps.
