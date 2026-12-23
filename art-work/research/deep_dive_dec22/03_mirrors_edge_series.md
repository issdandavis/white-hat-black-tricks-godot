# Deep Dive 03 — Mirror's Edge (2008) & Mirror's Edge Catalyst (2016)

**Builds on existing project research:**
- `/workspace/college-hacker-game/docs/research/panline_mirrors_edge.md`
- `/workspace/college-hacker-game/art-work/research/REFERENCE_LOOKS.md`
- `/workspace/college-hacker-game/art-work/research/REAL_VS_DIVE_STYLE_GUIDE_DEC11.md`

---

## 1. Making Of
- **Studio:** EA DICE (Stockholm, Sweden); published by Electronic Arts.
- **Engines:**
  - *Mirror's Edge* (2008): **Unreal Engine 3**, heavily customized with **Illuminate Labs' Beast** offline radiosity lightmapper to bake multi-bounce colored global illumination directly into lightmaps.
  - *Mirror's Edge Catalyst* (2016): **Frostbite 3**, paired with **Geomerics Enlighten** real-time dynamic radiosity so the city of Glass could run a full day-night cycle while preserving bounced color bleed on white architecture.
- **Art pipeline & look:** Built around **high-albedo white/concrete architecture + strictly rationed single-hue color accents** (red for interactive Runner's Vision, plus one district/room color — lime green, cobalt blue, safety orange, or golden yellow). Radiosity GI turned clean geometry into rich photography without noisy grunge textures.
- **Sources:**
  - *Lighting Mirror's Edge: Catalyst* (DICE tech talk) — https://www.youtube.com/watch?v=B0sM7ZU0Nwo
  - *Mirror's Edge Catalyst and the art of videogame lighting* (Kill Screen) — https://www.killscreen.com/mirrors-edge-catalyst-and-the-art-of-videogame-lighting/

## 2. Player View (Watched Gameplay Footage)
> **Disclosure:** Watched gameplay footage (no Steam/GPU on this box; not played directly).
- **Videos examined:**
  1. *Mirror's Edge (2008) Full Game Walkthrough (No Commentary)* — https://www.youtube.com/watch?v=EFYKbkuoulE (**30.0 minutes**, 05:00–35:00, 20 sampled frames) — Contact sheet: `sheets/03a_mirrors_edge_2008_sheet.jpg`
  2. *Mirror's Edge Catalyst Full Game Walkthrough (No Commentary)* — https://www.youtube.com/watch?v=TCC-dnik8fQ (**30.0 minutes**, 10:00–40:00, 20 sampled frames) — Contact sheet: `sheets/03b_mirrors_edge_catalyst_sheet.jpg`
- **Total footage examined:** **60.0 minutes** (30.0 min 2008 + 30.0 min *Catalyst*).
- **Camera & movement:** Full-body first-person camera — you see Faith's red-gloved hands grabbing ledges (`13:10` in 2008; `28:47` in *Catalyst*) and feet/legs during vaults (`08:37` in 2008). Camera tilt and bob sell momentum without obscuring landings.
- **Faces (key Issac reference!):** Look closely at Faith's close-ups in *Catalyst* (`22:43`, `30:18`) and NPCs (`27:16`, `33:20`): **clean, uncluttered skin planes** with zero hyper-detailed pore/wrinkle soup, strong dark hair silhouettes framing clear cheekbones, crisp eye catchlights, and restrained value contrast. In 2008, DICE used stylized 2D Flash cutscenes (`07:06`, `19:14`) because 2008 UE3 faces couldn't match the graphic look; by *Catalyst*, Frostbite 3 achieved that cleanliness in real-time 3D.
- **Lighting & color discipline:** 2008's Beast-baked bounce light still looks stunning — lime-green office bounce (`10:08–11:39`), orange courtyard (`14:41`), cyan door on white concrete (`20:45`), red pipes popping against gray concrete (`23:47`, `32:53`). *Catalyst* adds slick reflections, night neon, and crisp sunlit rooftops (`19:41`, `31:49`, `36:22`).
- **UI:** Almost zero persistent HUD — just a tiny center dot and sleek translucent white/red/black cards when needed (`21:12`, `25:45`, `36:22` in *Catalyst*).
- **What works / what doesn't:** Works: instant spatial readability at high speed, timeless clean faces, zero visual clutter. Doesn't work as well: *Catalyst*'s open-world rooftops can feel sterile/empty of everyday human life compared to a lived-in college town.

## 3. Developer Behind the Scenes
- **Struggles & solutions:** Standard UE3 lighting looked muddy and grey on white walls in 2008; DICE integrated Beast radiosity so color bled naturally off red/orange/green surfaces onto white concrete. For *Catalyst*, moving to an open world with dynamic time-of-day broke static lightmaps — DICE solved it with Enlighten real-time GI plus strict art-direction rules capping how many hues can share one frame ([Lighting Mirror's Edge: Catalyst](https://www.youtube.com/watch?v=B0sM7ZU0Nwo)).

## 4. My Own Processing (For *White Hat, Black Tricks* in Godot 4.7.2 Forward+)
- **Borrow — "Catalyst Clean" face shading for Jules, Mara, and cast:** Keep skin albedo smooth with gentle subsurface warmth (no noisy pore-bump maps or muddy ambient occlusion in cheek folds). Let clean brow/eyelid geometry, strong hair silhouettes, and crisp specular eye catchlights do the work — directly matching Issac's *"Mirror's Edge faces — cleaner faces, can be more cartoon"* note.
- **Borrow — Color-coded traversal / interactive cues:** In Harbor End and especially in the **Dive / Sightline VR world**, keep base architecture quiet (neutral concrete/wood/glass) and reserve 1–2 punchy accent hues (e.g., teal/amber for hackable nodes or skate lines) so interactive paths read in half a second.
- **Borrow — Baked bounce light for interiors:** Godot 4.7.2's `LightmapGI` (for static interiors like dorms/library) + `VoxelGI` or `ReflectionProbe` gives us clean colored bounce on walls at minimal runtime cost on a GTX 1660 Ti.
- **Do NOT borrow:** Don't make Harbor End sterile or hyper-minimalist; keep the real-world town cluttered with lived-in college props, and save the pure graphic minimalism for the Dive/VR layer and UI.
