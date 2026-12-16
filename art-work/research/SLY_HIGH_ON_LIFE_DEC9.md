# Sly Cooper and High on Life: what to borrow for a realistic-PBR, cartoon-funny White Hat, Black Tricks (Godot 4.7 Forward+)

**Graphy 2, Wed Dec 9 2026 (PT).** Asked by Issac: "now look up sly cooper graphics and high on life". Standing rules: Godot 4.7 Forward+, GTX 1660 Ti 6 GB, a "GTA 4 or better" realistic PBR look with Fable-style funny charm, **no toon shading and no ink outlines** (Dec 5), PG, nothing in `godot_slice`, no pushes.

**Builds on (cited, not repeated):** `ART_DIRECTION.md` §3 (day/night table, route coral `#FF3D6B` / gold `#FFCC40`, warm window `#FFA45A`), §4 (material rules), §12 (city fidelity and the Fable blend); `REFERENCE_LOOKS.md` (Mirror's Edge colour-as-route); `WORLD_ART_SKATE_TRAILS_DEC9.md` (Fable/Bully); `PNW_AERIALS_PZ42_43_UE5_DEC9.md` (why Unreal does not help a 1660 Ti); `GAME_MAP_SIZES_DEC9.md` (beat spacing); `world_kit/scripts/world_lighting.gd` (AgX, sodium night, `wk_sodium_light`).

**Tags:** **[V]** verified from a named source I read. **[R]** reputable press or community, not the studio. **[U]** unverified or not found. **[O]** my own recommendation or derivation.

---

## 0. The short version

**Sly Cooper, top borrows (all work without outlines):**
1. **Warm where you act, cool where you don't.** Sucker Punch's own night solution was "controlled lighting pools of light": warm foreground pools where Sly interacts, cool blues pushed into the backdrop, which also makes depth. [V] GDC 2004, Dev Madan.
2. **A "breadcrumb" light trail.** The whole level is first blanketed in the shadow colour, then real lights are placed along the path you should take and baked in. [V] same.
3. **Pop the hero off the background by hierarchy, not by outline.** Madan says the game "isn't really 'cel-shaded'": the outline and graphic treatment exist only to separate the character from the background, and objects get *less* graphic with distance (UI, then Sly, then collectibles, NPCs, climbable geometry, set dressing, backdrop). We can keep the *hierarchy* and swap the outline for value, saturation, rim light and fog. [V]
4. **"If it looks like you can interact with it, you should be allowed to."** Every tree, rock and ledge is "placed with a purpose": frame the next destination, hide from an enemy, or give a vantage point. [V] Gamecritics interview, Dec 2004.
5. **A small, diegetic "you can do something here" glint.** Sly 2 shows stealth moves with a sparkle (blue for Sly, green for Bentley, pink for Murray) instead of a HUD prompt. [V] community guide, 2004. We can do the realistic version: worn paint, chalk, a glint, a warm lamp.
6. **Shapes that are never boxes.** "No 90 degree angles", forced perspective, thick against thin. [V] GDC 2004. This is the "chunky charm" half of our look, and it costs nothing at runtime.
7. **Sell personality with the part the camera sees.** When 75 % of the time you see his back, the tail flick, ears and brows carry the acting. Sly 1 had "something like 200 some animations" and about 30 per NPC, made by two animators on a team of 14 to 24. [V, approximate, GDC 2004 Q&A]

**High on Life, top borrows:**
1. **"Toyetic in design and proportions, physical in shaders and rendering."** That is Squanch's art director's own one-line recipe for realistic materials on cartoon shapes. [V] Mikey Spano, Unreal Engine interview, Dec 2022.
2. **80 % grounded, 20 % weird, and each environment limited to a triadic palette** ("if you want colors to pop, you have to limit the color palette"). [V] same. This is the Harbor End vs Aethermoor rule.
3. **The "Jim Henson scale":** every character is placed on one scale from puppet-simple to human-real, so a talking blob and a normal person can share a scene. [V] same.
4. **Rounded everything plus one renderer lighting everything together.** Digital Foundry: "characters and props look almost perfectly rounded, polygon edges are basically gone", and global illumination "helps integrate characters and environments into a cohesive aesthetic". [V/R] Feb 2026.
5. **A skateboard that is smooth, not technical.** Squanch looked at Tony Hawk, Session and Skate, then cut the technical layer because "you got to shoot as well" and aimed for "a really smooth experience". [V] IGN First, Dec 2025. Same call we should make for Jules's board in a story game.
6. **Hide "moments that don't need to be there"** (a real movie in a theatre, a stand-up club). [V] Spano, ArtStation, Sept 2026. This is prop-and-environment humour as a budget line.

**What not to copy:** HOL2's tech. It ships Nanite, Lumen and virtual shadow maps at about 720p on consoles, and Digital Foundry says it "may not be friendly to 8GB GPUs". We have 6 GB. Borrow the *look rules*, not the renderer. Also, **High on Life 2 is rated M for Mature** (Metacritic listing), and GameSpot calls its humour "edgy, juvenile" with "over-the-top gore"; we borrow the visuals only, and keep our content PG.

---

## 1. Sly Cooper (Sucker Punch 1 to 3, Sanzaru 4)

### 1.1 What the "cel-shaded comic-noir" pipeline actually did (short) [V]

- **It was never pure cel shading, by the art director's account.** "The game isn't really 'cel-shaded'... the outline as well as graphic treatment of the character are used to separate the character from the background. The idea being that the closer an object is to the camera, the more graphic it is." (Dev Madan, Gamecritics, 21 Dec 2004.)
- **Goal:** "feel like you were playing a cartoon". Look came from comic books, Warner Bros. cartoons and animated films. Production paintings were done first and the game stayed close to them. [V] GDC 2004; GameSpy, Sept 2004.
- **Hand-painted look:** textures were hand-painted, the 2D lead did "color palettes... hand painted 2D textures... vertex coloring and lighting polish" (Karin Madan, ArtStation), and the team tried "make it out of sculpey and scan it" and tiny real paintings to get a stylised feel. [V]
- **Lighting was a three-pass colour system:** "a shadow color, the pure texture color... the highlight, and the in-between being the mid-tone so that you get a sense of volume". It was vertex lit: the world light "blankets most of the world into like our shadow color", and then designers "litter the levels with... breadcrumbs of lighting areas that we want you to go to with real lights", and "burn it all in". [V] GDC 2004 Q&A.
- **Outline at night:** "putting the cell borders on around Sly really helped pop him off the background as well as control our lighting". [V] GDC 2004.
- **Art pipeline like a comic:** concept art, designers blocking rough shapes, concept pass, 3D modelling ("the modeller is the inker"), textures ("the colorist"), then lighting. [V] GameSpy.
- **Rating:** Sly 2 was ESRB E for Everyone (cartoon violence). [V] GameSpy page header. Eurogamer's review of Sly 4 (Sanzaru, 2013) says time travel is a fine excuse for "wildly differing environments", which is the same "each level is a new place" idea. [R]

**What we drop:** the outline, the flat three-band shading, and hand-painted texture treatment. None of those survive Issac's Dec 5 call. **What we keep** is the *intent* behind each of them (§1.2).

### 1.2 What transfers into realistic PBR without outlines

| Sly technique (source) | What it was for | Realistic-PBR version for us | Tag |
|---|---|---|---|
| **Warm pools vs cool recess** (GDC 2004: "the two principles of the warm areas where you would interact with that Sly and then the cooler areas that we would hopefully send you to") | Make a night game readable and give depth | Pools of sodium amber (`#FF9A3C`, window `#FFA45A`) on the walkable path, cool blue-indigo fill and fog on everything else. Cool = far, warm = near. | V → O |
| **"Foreground is warm where Sly is supposed to be, cool blues recessed in the backdrop"** (GDC 2004) | Colour does depth, like aerial perspective | Our fog colour and distant-hill tint are cool blue at night; the first 30 m around the player stays warm | V → O |
| **Breadcrumb lights** (GDC 2004 Q&A) | Guide the player without a HUD | Lamps, shop windows and a lit sign placed along the intended path, spaced about 25 to 40 m, each brighter than its neighbours | V → O |
| **Outline + graphic treatment on the hero only** (Madan) | Hero separates from background | Value gap, a cool "kicker" rim light on characters, and fog on the backdrop (see §3.2) | V → O |
| **Graphic-ness falls with distance** (GDC 2004 order: UI, hero, collectibles, NPCs, interactive geometry, non-interactive geometry, "sideshow" geometry, backdrop) | A readable hierarchy | Keep the *order*: interactable edges get cleaner albedo, a touch more contrast and the brightest wear marks; mid-ground is normal PBR; backdrop is hazy and desaturated | V → O |
| **Environments treated "as characters", with palettes tied to each boss** (GDC 2004) | Make each level feel like a new place from the same mechanics | One triadic palette per zone (see §2.3 for the HOL version of the same idea) | V |
| **Lighting as a point of interest** (GDC 2004: "using lights as a light source as a point of interest, the blue sparkles") | Draw the eye | Landmark beacons: a lit clock face, a neon sign, a lantern lit at the overlook | V → O |
| **Interact-everything design** (Madan) | Levels as jungle gyms | Any ledge, pipe or fence that *looks* climbable must be climbable; any that is not must look wrong (spikes, wire, slick tile) | V |
| **Diegetic stealth glints** (Sly 2 guide: "Super Stealthy move (when you see blue sparkles)"; Bentley "green flashes"; Murray "pink sparkles") | Prompt without HUD, colour-coded per character | See §3.3: worn-paint decals plus a tiny glint, in our route gold/coral, near the player only | V → O |
| **First-person scouting gadget** (the Binocucom; Bentley "forces you to look at certain places we want you to go") | A diegetic way to show routes and guards | A pair of binoculars or a phone camera mode that briefly lights route and patrol info | V → O |
| **Multiple approaches** (IGN, March 2004: levels "designed for players to approach from numerous angles... sneak around the left side... or climb around it on the right") | Replayable heist spaces | Every rooftop gets at least two approaches: a pipe and a stair, or a ledge and a fence | R → O |
| **No 90° angles, forced perspective, thick vs thin** (GDC 2004) | Chunky, funny proportions | Rounded or leaning building shapes, oversized signage, brackets that taper; our "round and generous" rule in `ART_DIRECTION.md` §4 | V |
| **Tail, ears, brows as acting** (GDC 2004) | Personality from behind | Jules gets a cap tilt, backpack swing and head-turn secondary motion; reserve about 200 clips for Jules and about 30 per NPC | V → O |
| **Small team scale** (GDC 2004: 14 to 24 developers, three years, four contractors, two animators) | A real small-team benchmark | Use as a sanity check on our ambition | V |

**Rooftop and town verticality [V/O]:** Sucker Punch's designers were "artists who came up as environmental modelers" and built levels directly in 3D "with incredible sensitivity to camera issues, layout and the aesthetic of each world" (Madan). For us that means **block out each rooftop route in the Godot scene with the real camera before art**, which also matches the sightline advice in `GAME_MAP_SIZES_DEC9.md` §2.

**Guard patrol cones [O]:** I found no Sucker Punch source on how patrol cones were drawn. Sly 2's published stealth is Bentley's dart gun and the Binocucom, plus "sneak along walls" at sparkle spots. Our cone rule is therefore our own design (§3.3).

### 1.3 Sly 3 and Sly 4: coverage gap

I found no art-direction interview or GDC talk for **Sly 3** and none for **Sanzaru's Sly 4** beyond reviews, a movie-producer quote and a studio quote about making levels "larger... richer and more dense" (Gamereactor, July 2012). The Sly Cooper movie's producer said the team "looked into the cel shaded style, but it just didn't hold up on the big screen. For TV, sure" and went CG (DualShockers, Jan 2014), a reminder that the Sly look is a small-screen look. I did not read the Sly 3 release or credits, so I do not state a date for it. **[U]**

---

## 2. High on Life (Squanch Games) and High on Life 2

### 2.1 Status as of Dec 9 2026 [V]

- **High on Life 2** came out **Feb 13 2026** (PC, PS5, Xbox Series X/S) and **July 1 2026** on Switch 2, on Unreal Engine 5; director Mikey Spano, designer Erich Meyr. [V] Wikipedia. Its big new feature is a **skateboard**, which began as a temporary power-up idea (a concept of a pill bug that unfolds into a board) wanted since the first game. [V] IGN First.
- **Patch 1.0.9 (Switch 2 notes, Dec 8/9 2026)** lists "Optimized lumen caches", "Optimized texture streaming", "Reduced shader compilation times" and a real-life T-shirt order feature. [V] Perfectly Nintendo, quoting Squanch Games.
- **Reception:** Metacritic 72 from 30 critics ("mixed or average"), checked 9 Dec 2026; GameSpot gives it 7 and lists "The skateboard is a joy in both combat and traversal" as a good point, with "Combat lacks punch" and "Frequent crashes on PC" as bad ones. [V]
- **Rating:** Metacritic lists HOL2 as "Rated M for Mature". **[V]** I did not check the first game's rating. We use no content from either.
- **Art Blast (ArtStation Magazine, 17 Sept 2026)** credits HOL2's character, environment, VFX and concept artists, but the text is a creative director's letter and a credit list, not a technical breakdown. [V] I found **no GDC talk, no shader breakdown and no ArtStation process article** for either game's lighting or materials. **[U]**

### 2.2 How "realistic PBR + cartoon-funny" is actually done [V where marked]

What Squanch says in its own words (Unreal Engine interview, Dec 2022, art director and CCO Mikey Spano):
- **"Toyetic in terms of design and proportions, and physical in terms of shaders and rendering."** Reference: 80s and 90s sci-fi and horror films, plus action figures and playsets (He-Man, TMNT, Toxic Avengers). Pitch: "what if Jim Henson made Blade Runner?" Design director Erich Meyr put it as "Bladerunner meets The Muppets" (IGN, 14 June 2022). [V]
- **The "Jim Henson Scale":** he "mapped each character to a spot on that scale", because Henson's worlds already had "humans, puppets, and practical monsters". [V]
- **"80 percent grounded and 20 percent weird and colorful."** And: "I like to think that things are only weird if everything else feels normal." Natural biomes lean Lisa Frank / Roger Dean, tech zones Syd Mead / Moebius. [V]
- **"Every environment in the game is restricted to a triadic color scheme and that makes everything feel colorful without feeling overwhelming."** [V]
- **World idea:** "a normal kid brought into this larger cosmos that's a weird yet familiar alien reflection of our own world" (Erich Meyr). [V]

What outsiders measured on HOL2 (Digital Foundry, 13 Feb 2026) [R]:
- **Renderer:** Nanite, Lumen GI and virtual shadow maps in one 60 fps mode; consoles render at about 720p (PS5) and 792p (Series X), and the Series S loses Lumen GI and "loses much of its visual identity". The build looks like UE 5.5.
- **Look:** "stylised, CG-like"; "characters and props look almost perfectly rounded"; Lumen "helps integrate characters and environments into a cohesive aesthetic".
- **Weak spots:** the art leans on "very clean, mirror-like reflective surfaces" but software Lumen gives "blobby" reflections; screen-space contact shadows disappear when an object leaves the frame.
- **PC:** a Ryzen 5 3600 + RTX 4060 was "a pretty miserable experience", and the game "may not be friendly to 8GB GPUs". A reader comment quotes the Steam minimum as a GTX 1060 6 GB; I did not verify that on Steam. **[U]**

**What Issac asked about that I could not confirm:** the specific claims "micro-surface roughness", "subsurface scattering" and "realistic bounce on chunky shapes" are **not stated by Squanch or Digital Foundry** in anything I found. What is verified is: physical shaders, rounded shapes, Lumen integration and glossy clean surfaces. The SSS and micro-roughness rules in §3.4 are **my** translation, not a Squanch method. A Spanish site article on HOL1's "pipeline" (Blender, ZBrush, Substance) gives details (for example "50 expressions per weapon") that I could not corroborate, and it reads as unsourced, so I did not use it. **[U]**

### 2.3 World contrast: grounded human space vs wild alien space [V/O]

- Squanch's rule is a ratio, not a style change: **80/20**, and weirdness only reads if "everything else feels normal". [V]
- Each alien world is "centered around a core idea"; the one example given is an alien spa on an asteroid (Meyr, via IGN, 14 June 2022). [V]
- HOL2's first mission drops you into **Circuit Arcadia**, where the skateboard, a cinema with a real film, and a stand-up club all sit in a "resort-city" setting (ArtStation Magazine; Beffio lists "resort-city landmarks" and procedurally generated (PCG) worlds, trim-sheet texturing and full LOD chains as its contribution). [V/R]
- **Our mapping [O]:** Harbor End is the 80 % (real PBR, warm gold/coral, navy night). Aethermoor and the Dive are the 20 % (violet and gold aurora, floating shelves, already in the core-loop notes), but **built from the same PBR shader**, so the change is light, palette and emissive, not a different renderer. Each gets one triad:
  - **Harbor End:** coral `#FF3D6B` + gold `#FFCC40` + deep navy (shadows), cream as neutral.
  - **Aethermoor:** violet + gold + teal (a proposed triad; violet and gold are already in the Aethermoor notes, teal is new). **Decision for Issac.** Note that `ART_DIRECTION.md` says our *night* must never go purple; Aethermoor's violet is a separate, in-fiction world and should be kept to light and sky, not to Jules.

### 2.4 Character and comedy staging, palette readability, prop humour [V]

- **Comedy lives in places you did not have to build.** "Full of moments that don't need to be there... Weird jokes, tiny details, ridiculous characters" (Spano, ArtStation, Sept 2026). Examples in his letter: an old game cartridge on a shelf, a theatre where a real movie plays, a stand-up club where you pick the jokes, an escape room. [V]
- **Trust the team to hide things:** Squanch lets people add what they care about (they ask "is this cool or does this work?"), and late in production trusted people "can go in and do stuff if they want"; the speaker "saw stuff... I didn't even know was in the game". [V] IGN First, Dec 2025.
- **Little pockets of secrets:** the team drifted into a "Metroidvania" structure of pockets with secret items, then scoped it down for a small indie team (Spano, Unreal interview). [V]
- **Readable colour without mud:** the triad rule above is the whole trick. [V]
- **Character design from a known source:** HOL1's cast leans on Henson puppets ("Knifey is basically Elmo without a nose or hair", Spano, IGN First). [V]
- **Skateboard design:** the team looked at Tony Hawk, Session and Skate, and cut the technical layer because "you got to shoot as well", aiming for "a really smooth experience... doing what you want to do" (Squanch's design lead, IGN First). Digital Foundry describes it as "basically a first-person 'sprint' mechanic" with "slick environment interaction". [V/R]

---

## 3. Godot 4.7 Forward+ translation

Everything here is a build note, not a measured result. **Time it on the 1660 Ti before committing.** The kit's own budget table (`world_kit/note.md`: 0.54 to 1.19 M primitives and 127 to 672 draw calls per shot, for example 0.54 M and 383 for the night town edge) came from a CPU-Vulkan run, so only the counts are reliable. Engine facts below are from the 4.7 docs I read; recommendations are **[O]**.

### 3.1 Night colour script (warm pools vs cool recess)

- **Three values per night shot:** (1) shadow = cool deep indigo-blue, never black or purple (matches `ART_DIRECTION.md` "warm dark navy-brown, never pure black"); (2) mid = muted blue-grey; (3) pool = amber `#FF9A3C` lamps and `#FFA45A` windows. Check with a blurred greyscale screenshot: the walkable path should be the brightest large area. We already have the tools to measure this (`research/screenshot_check.py`, `palette_audit.py`).
- **Pools:** `OmniLight3D` / `SpotLight3D` in the existing `wk_sodium_light` group. Use `light_temperature` or colour for amber; `light_indirect_energy` lets you tune bounce separately; `distance_fade_*` (Light3D) switches off far lamps. Docs: Light3D has `distance_fade_begin/length/shadow`, `light_cull_mask`, `light_projector`, `light_indirect_energy`, `light_volumetric_fog_energy`, `shadow_opacity`. [V]
- **Budget [O]:** only shadow the 3 to 4 nearest lamps; far ones unshadowed. `shadow_opacity` below 1.0 "can be used to fake global illumination at a low performance cost" (docs) so fill is cheap.
- **Cool recess:** the cool fog colour (`fog_light_color` about `(0.10, 0.14, 0.20)` in `world_lighting.gd` for night) already does the "cool blue recessed in the backdrop" job; keep it, raise fog density with distance, and leave the first 30 m clear. [V file]
- **Avoid `AreaLight3D` for lamps.** It is new in 4.7, but the docs warn that area lights are more demanding and that "In Forward+, there is an additional GPU cost on all rendered objects as soon as one area light is present in the view frustum", so use it only for cinematics or high-end cards. [V]
- **Breadcrumb rule [O]:** one clearly warm light every 25 to 40 m along the intended route, each pool larger than the one before it as you approach a goal.

### 3.2 Silhouettes without outlines

1. **Value gap:** hero luminance should sit one step away from the ground it stands on (check with OKLab L in the existing palette tool; aim for a visible gap in a 3-level posterised screenshot). This is the Sly "pop" without a line.
2. **Rim "kicker" light on characters only [O]:** a `DirectionalLight3D` (cool blue, low energy) behind-and-above the camera's far side, with `light_cull_mask` set to a character-only layer, `shadow_enabled = false`. `light_cull_mask` is a verified Light3D property; put characters on that visual layer *and* the normal layer so they still get normal lights. Cost: one more light on a handful of meshes, almost free.
3. **Or in the material:** the spatial shader outputs `RIM` and `RIM_TINT` ("Rim size depends on ROUGHNESS"), so we can add a rim in the one shared character shader without a second light. [V docs] Keep it subtle (0.2 to 0.4) and cool-tinted; this reads as realistic edge light, not a toon line.
4. **Fog as depth hierarchy:** Sly's "graphic-ness falls with distance" maps to depth fog and aerial perspective on distant buildings. Keep it cool at night.
5. **Do not use** `diffuse_toon`, `specular_toon` or a post outline. They are in the engine, and are banned by Issac.

### 3.3 Diegetic climb / interact / stealth markers (no HUD clutter)

- **Layer 1: realistic wear (always on).** Worn paint, chalk, scuffs and tape on climbable ledge ends, pipes and fence tops, using `Decal` nodes or baked into trim sheets. This is the realistic equivalent of "if it looks like you can interact with it, you can" and costs about zero at runtime.
- **Layer 2: a tiny glint (near the player only).** A MultiMeshInstance3D of small quad "glints" at tagged anchors (ledge ends, pipes, rooftop gaps), with an unshaded additive material and `visibility_range_end` of about 12 to 18 m with a fade margin. Colour in our route language: **gold `#FFCC40` for traverse, coral `#FF3D6B` for ride/climb** (per `ART_DIRECTION.md`, coral only on things you ride or climb). One draw call for the whole city; `visibility_range_end` with fade is already used in the kit (`foliage_scatter.gd`). Pulse on a slow sine and only show it for a few seconds the first time you approach each anchor.
- **Layer 3: a scouting gadget (optional).** A phone-camera or binocular mode that briefly lights route anchors and patrol info (the Binocucom idea).
- **Guard / security cones [O, ours]:** campus security with a `SpotLight3D` torch and volumetric fog shows a real light cone (`light_volumetric_fog_energy` in Light3D; volumetric fog is already planned for the High setting only in `ART_DIRECTION.md`). On Medium, use a cone mesh with a fresnel additive shader. Keep the colour *warm white* until the guard is alerted, then a slightly orange tint (never red, PG and not threatening).
- **Landmarks:** a tall lit clock, tower or lantern visible through night fog so the player can orient (Sly "lights as a point of interest"; the BotW triangle rule in `GAME_MAP_SIZES_DEC9.md` §3.1).
- **PG note:** Sly's own guards are cartoon-violent (E rating). Ours should be "caught = sent back to the last doorway", not hurt.

### 3.4 PBR with chunky charm (character and prop rules)

- **Shapes:** rounded, generous, never thin or boxy (already in `ART_DIRECTION.md` §4; Sly's "no 90 degree angles"; DF on HOL2's "almost perfectly rounded"). **Bevel every hard edge** with a visible radius (about 1 to 3 cm at world scale) so highlights catch and "polygon edges are basically gone" (DF). That is a modelling rule that costs triangles, so use it on hero props and characters and normal-map it on the rest.
- **Roughness is where "realistic" shows up [O]:** never a flat value. Multiply a roughness map by a soft noise at two scales (about ±0.08), add edge wear on bevels (lower roughness where handled), and keep painted metal 0.35 to 0.55 and glass 0.08 to 0.25 as in §4. Glossy plastic props can use `CLEARCOAT` and `CLEARCOAT_GLOSS` (spatial shader outputs, docs). That gives the "toy" highlight Squanch calls toyetic. [docs V; use O]
- **Skin and soft material:** `sss_mode_skin` (render mode) plus `SSS_STRENGTH` for faces and hands, kept low; for cloth, rubber and leaves use `BACKLIGHT`, "a cheaper approximation of subsurface scattering" (docs wording: works like direct light but received "even if the normal is slightly facing away"). [V docs; amounts O] Subsurface in Godot is a screen-space pass, so enable it on characters only.
- **Chunky ≠ cartoon-coloured:** keep saturation inside the per-zone triad and put the colour in light, not in albedo. HOL's way is a triad per environment; Fable's way (already in our art direction) is "realistic light on a cartoon-proportioned world".
- **Reflections need something to reflect (HOL2's lesson) [R/O]:** HOL2's clean glossy surfaces looked "blobby" because software Lumen's reflections are low detail. In Godot, give wet roads and glass **SSR plus a baked `ReflectionProbe` per block**, and keep mirror-like materials small. Do not make whole hero buildings glossy.
- **Contact shadows:** HOL2's screen-space contact shadows pop when objects leave the frame (DF). In Godot, rely on SSAO/SSIL (already in the kit) and a modest `shadow_normal_bias`; avoid pushing contact-style tricks onto large objects.
- **VRAM [O]:** a 2048² BC7 colour map with mipmaps is about 5 to 6 MB, so roughly 100 hero materials at 2K plus ORM and normals is about 1.5 to 2 GB. Share trim sheets (as Beffio's HOL2 work does) and use 1K for everything not on the player's screen path. Keep a floor of about 1.5 GB for frame buffers, SSAO, glow and volumetric fog. Re-measure on the card.

### 3.5 Harbor End vs Aethermoor (and the Dive)

| | **Harbor End (80 %)** | **Aethermoor / Dive (20 %)** |
|---|---|---|
| Palette triad | coral + gold + navy (cream neutral) | violet + gold + teal (proposed) |
| Light | sun / moon + sodium and window pools | aurora sky, floating emissive shelves |
| Fog | cool at night, warm at golden hour | violet-tinted, denser, glow ×2 |
| Materials | the shared PBR shader (`town_surface.gdshader`) | **same shader**, with emissive and clearcoat pushed |
| Silhouette | real proportions with a chunky wink | stronger shape language, bigger props |
| Switch | `WorldEnvironment` swap + colour-grade LUT per zone | same, with a short transition on entering the rig |

Both worlds use one shader and one set of PBR textures; only the environment resource, LUT and a few emissive parameters change. That keeps the 1660 Ti budget flat and keeps the contrast purely a *lighting and palette* choice, which is how Squanch gets 80/20.

### 3.6 Comedy and animation staging

- **Prop-joke density [O]:** one "moment that does not need to be there" per about 60 to 100 m of street (the derived spacing in `GAME_MAP_SIZES_DEC9.md` §3.2), plus a hidden pocket per block. Candidates already in our art direction: Zeus mural, knight with a traffic cone, quest-board noticeboard.
- **Animation:** put the secondary acting where the camera looks (cap, backpack, head turns), and keep the board smooth and forgiving, not technical (HOL2 lesson). Budget about 200 clips for Jules and about 30 per NPC (Sly 1 numbers). See `MOVEMENT_ANIMATION_RESEARCH_DEC5.md` for our gait rules.
- **Pacing:** Sly's "20-minute movie rule" (within the first 20 minutes you know who the characters are and where to go) is a good onboarding test for our Day 1. [V GDC 2004]

---

## 4. Proposed punch-list items (for the next pass; I did not edit `ART_PUNCH_LIST.md`)

| # | Item | Effort |
|---|---|---|
| A | **Night value-and-warmth audit:** three-value screenshot check; confirm the walkable path is the brightest big area; breadcrumb lamps every 25 to 40 m | small |
| B | **Character rim:** `RIM`/`RIM_TINT` in the shared character shader, or a cull-masked cool kicker light | small |
| C | **Affordance glint system:** MultiMesh glints with `visibility_range`, route gold/coral, first-approach pulse; wear decals on climbable edges | medium |
| D | **Material pass:** bevel hero props, roughness-noise multiply, clearcoat on toy plastics, `sss_mode_skin` on faces | medium |
| E | **Zone environment presets:** Harbor End vs Aethermoor `Environment` + LUT + one shared shader; the triad table in §3.5 | medium |
| F | **Reflection plan:** SSR + one `ReflectionProbe` per block for wet roads and glass | small |
| G | **Joke-prop budget:** one off-path gag per 60 to 100 m, one hidden pocket per block | ongoing |
| H | **Guard cone prototype:** spot light + volumetric fog (High), fresnel cone (Medium); warm-white to amber alert tint | small |

---

## 5. Decisions for Issac

1. **Aethermoor triad:** violet + gold + teal, or another set? (Keep violet off Jules and off Harbor End nights.)
2. **Glint colour:** gold for traverse and coral for ride/climb, as in the art direction, or a Sly-style "one signature colour" for everything interactive?
3. **Guard cones:** real light cones with volumetric fog (High only), or the cheap cone mesh everywhere?
4. **Skate model:** confirm "smooth and forgiving, not technical" as the rule for the board.

---

## 6. What is unverified or not found

- **Sly 3 and Sly 4 art:** no art-direction interview or talk found (only reviews, a Sanzaru quote about denser levels, and a movie producer's comment about cel shading). Sly 3's date was not checked.
- **Sucker Punch detail beyond GDC 2004 and the 2004 interviews:** no Sly 2 or 3 lighting talk found. The GDC transcript I used is an auto-captioned upload from the Sly Cooper Wiki channel of the GDC Vault recording; wording may have small caption errors.
- **How Sly marked every climbable surface:** only the Sly 2 stealth sparkles are documented in what I read (a fan guide), plus Madan's "lights as a point of interest, the blue sparkles". I did not find a Sucker Punch statement about marking pipes and ledges.
- **High on Life lighting, SSS, roughness and material details:** no Squanch breakdown found; the Unreal interview gives only "physical in terms of shaders and rendering". Digital Foundry's HOL2 notes are the best technical evidence.
- **HOL1 engine version:** the Unreal interview says Unreal Engine but I did not confirm the version. HOL2 appears to be UE 5.5 (DF, tentative).
- **HOL2 minimum spec:** a GTX 1060 6 GB figure appeared only in a reader comment on Digital Foundry's page.
- **Both High on Life games are Mature-rated.** Borrow visuals only.
- **All Godot numbers here are recommendations, not benchmarks.**

---

## Works Cited

"AreaLight3D." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/stable/classes/class_arealight3d.html. Accessed 9 Dec. 2026.

ArtStation Team. "Squanch Games High On Life 2 Art Blast." *ArtStation Magazine*, 17 Sept. 2026, magazine.artstation.com/2026/09/squanch-games-high-on-life-2-art-blast/.

Beffio. "High on Life 2." *Beffio*, www.beffio.com/portfolio/high-on-life-2. Accessed 9 Dec. 2026.

Bramwell, Tom. "Sly Cooper: Thieves in Time Review." *Eurogamer*, 27 Mar. 2013, www.eurogamer.net/sly-cooper-thieves-in-time-review.

Gallaway, Brad. "Interview with Dev Madan." *Gamecritics.com*, 21 Dec. 2004, gamecritics.com/brad-gallaway/interview-dev-madan/.

"High on Life 2 Devs on the Art of Making a Comedy Game Sequel." *IGN First*, uploaded by IGN, 11 Dec. 2025, www.youtube.com/watch?v=tiwm2d3pJSs. (Speakers: Mikey Spano and Erich Meyr; transcript is auto-generated.)

"High on Life 2." *Metacritic*, www.metacritic.com/game/high-on-life-2/. Accessed 9 Dec. 2026.

"High On Life 2 (Switch 2): All the Updates (Latest: Ver. 1.0.9)." *Perfectly Nintendo*, 9 Dec. 2026, www.perfectly-nintendo.com/high-on-life-2-switch-2-all-the-updates/.

"High on Life 2." *Wikipedia*, Wikimedia Foundation, en.wikipedia.org/wiki/High_on_Life_2. Accessed 9 Dec. 2026.

Huang, Jenny. Interview by Bengt Lemne. "Sanzaru on Sly Cooper." *Gamereactor*, 25 July 2012, www.gamereactor.eu/sanzaru-on-sly-cooper/.

Leadbetter, Richard. "Review: High on Life 2 Reignites the Unreal Engine 5 Image Quality/Performance Debate." *Digital Foundry*, 13 Feb. 2026, www.digitalfoundry.net/reviews/high-on-life-2-reignites-the-unreal-engine-5-image-qualityperformance-debate.

"Light3D." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/stable/classes/class_light3d.html. Accessed 9 Dec. 2026.

Madan, Dev. "Visualizing Sly Cooper." *Game Developers Conference*, 2004. *GDC Vault*, www.gdcvault.com/play/1013644/Visualizing-Sly. Transcript taken from the audio upload on the Sly Cooper Wiki YouTube channel, 6 Feb. 2022, www.youtube.com/watch?v=WyJNiJpFGoM (auto-captioned).

Madan, Karin Yamagiwa. "Sucker Punch Productions Textures and Skyboxes, Sly Cooper Series 1-3." *ArtStation*, karinmadan.artstation.com/projects/XnkW6n.

Nelva, Giuseppe. "Sony/Sucker Punch Have 'Quite a Bit of Input' on Sly Cooper Movie; Choice of CG over Cel Shading Explained." *DualShockers*, 28 Jan. 2014, www.dualshockers.com/sonysucker-punch-have-quite-a-bit-of-input-on-sly-cooper-movie-choice-of-cg-over-cel-shading-explained/.

Perry, Douglass C. "Sly Cooper 2: First Details." *IGN*, 10 Mar. 2004, www.ign.com/articles/2004/03/10/sly-cooper-2-first-details.

Spano, Mikey, and Erich Meyr. "High on Life Pushes the Frontiers of Comedy in Video Games." Interview by Jimmy Thang. *Unreal Engine*, 7 Dec. 2022, www.unrealengine.com/developer-interviews/high-on-life-pushes-the-frontiers-of-comedy-in-video-games.

"Spatial Shaders." *Godot Engine 4.7 Documentation*, docs.godotengine.org/en/stable/tutorials/shaders/shader_reference/spatial_shader.html. Accessed 9 Dec. 2026.

Treecko1870. "Sly 2: Band of Thieves: Guide and Walkthrough." *GameFAQs*, 27 Sept. 2004, gamefaqs.gamespot.com/ps2/919949-sly-2-band-of-thieves/faqs/32545.

Turner, Benjamin. "Creating the Visuals of *Sly 2: Band of Thieves*." *GameSpy*, 9 Sept. 2004, ps2.gamespy.com/playstation-2/sly-2-band-of-thieves/546052p1.html.

Valentine, Rebekah. "High on Life: Squanch Games Explains More about the Bonkers FPS - 'Blade Runner Meets the Muppets.'" *IGN*, 14 June 2022, www.ign.com/articles/high-on-life-squanch-games-blade-runner-muppets.

Wakeling, Richard. "High On Life 2 Review - Skate 'N Gun." *GameSpot*, 19 Feb. 2026, www.gamespot.com/reviews/high-on-life-2-review-skate-n-gun/1900-6418463/.
