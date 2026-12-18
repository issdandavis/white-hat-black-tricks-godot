# Art assets and licenses (Harbor End slice)

Short version: **all the art in the game is made by our own code.** No models, textures or
sounds were downloaded, and nothing is copied from Bully, PANLINE or Mirror's Edge. Those
games were only used as references for mood and layout (see `../../docs/research/`).

| What | Where it comes from | License |
|---|---|---|
| Buildings, storefronts, awnings, windows, roofs, water tanks, vents, antennas | `scripts/town_art.gd` + `scripts/art_kit.gd` (procedural meshes built when the game starts) | Ours (project code) |
| Cafe Row hero dressing, Mill Square plaza, Harbor State gate, quad, fountain | `scripts/town_art.gd` (`hero_*` functions) | Ours |
| Trees, benches, planters, lamp posts, bus shelters, curbs, crosswalks | `scripts/town_art.gd`, `scripts/town_builder.gd` | Ours |
| Original Cafe Row block (laundromat, apartment, cafe) | `scripts/world_builder.gd` | Ours |
| Dorm chemistry workbench, glassware, upgraded Book Scanner & curved ultrawide PC desk | `scripts/gadgets/bench_meshes.gd`, `scripts/gadgets/pc_desk_upgrade.gd` (procedural meshes & textures; uses existing CC0 Poly Haven `wooden_planks` via `PbrLib`) | Ours (project code) + CC0 Poly Haven |
| Characters (faceted low-poly rig) | `scripts/person.gd` (meshes from `ArtKit`) | Ours |
| Sky, fog, lighting, day/night grade | `scripts/day_night.gd` (Godot's built-in procedural sky) | Ours, using engine features |
| Town map picture | `tools/town_map.py` (drawn by our script) | Ours |
| Sounds and the radio loop | `tools/make_audio.py` (synthesised) | Ours |
| Text on signs | Godot's built-in default font | Ships with Godot (open-source font, see Godot's `COPYRIGHT.txt`) |
| v5 surface textures (brick, siding, plaster, concrete, ribbed metal, asphalt with cracks, slab sidewalk, grass) and their bump/roughness maps | `scripts/tex_gen.gd` (generated in code at startup from noise + our own patterns) | Ours |
| v5 decals (oil stains, manholes, grime, puddles, shop light pools, a made-up graffiti tag) | `scripts/tex_gen.gd`, placed by `scripts/look_pass.gd` | Ours |
| v5 murals, posters (all made-up text), parked cars, bikes, dumpsters, fences, infill shops | `scripts/town_infill.gd` | Ours |
| v5 surface shader and sky shader (clouds, stars) | `shaders/town_surface.gdshader`, `shaders/town_sky.gdshader` | Ours |
| v5 characters (outfits, hair, faces, backpack) | `scripts/person.gd` | Ours |
| Game engine | Godot 4.7.2 (4.3 is also kept installed) | MIT |

Shop and place names are all made up (Cafe Row Coffee, Harbor Coin Laundry, Night Owl Diner,
Harbor State College, KettleCloud DC-1, and so on).

**Adding outside assets later:** use CC0 only (for example Kenney.nl or Poly Haven), and add a
row to this table with the source URL and license before committing the file.

## v6 art direction pass (Dec 4, 2026)

| What | Where it comes from | License |
|---|---|---|
| Palette, time-of-day lighting moods, storybook colour grade (3D lookup table built in code) | `scripts/art_direction.gd` | Ours (project code) |
| Painterly cumulus sky (lit tops, shaded bellies, golden rims, horizon haze) | `shaders/town_sky.gdshader` (rewritten) | Ours |
| Weathering patches and sun-bleach in the shared surface shader | `shaders/town_surface.gdshader` (procedural noise, no textures) | Ours |
| Harbour water (procedural ripples, shallow/deep tint) | `shaders/town_water.gdshader` | Ours |
| Real-scale street trees (new canopy meshes) | `scripts/town_art.gd` `tree_mesh()` | Ours |
| Joke posters (all made-up text) | `scripts/town_infill.gd` `POSTERS` | Ours |
| Scale audit tool | `tools/scale_audit.py` | Ours |

Fable, Bully, Mirror's Edge, PANLINE, Skate, The Sims and Project Zomboid were used only as written mood
references. No assets, names, logos or map shapes were taken from them. No outside files were added in this pass.

## v6 F1: 3D Jules + Mara and the painted posters (Dec 4, 2026)

All of these were made by Graphy 2 in `art-work/` and copied in as finished files only.
**No MPFB add-on code (GPL-3, `art-work/vendor/`) is in godot_slice or in any export** — it was a
build tool; only its CC0 data output (body mesh, rig, face units) is baked into the .glb files.

| What | Where it is | Where it comes from | License |
|---|---|---|---|
| 3D Jules v3 (body, face shapes, rig, clothes, cap, backpack, eyes, brows, hair cards, textures inside the glb) | `assets/characters/jules/jules.glb` | Graphy 2 (`art-work/characters/3d/jules.glb`), built on the MakeHuman / MPFB 2 base mesh + rig + expression units, which are **CC0**. Shaping, clothes, textures and shape mixes are ours | CC0 base + ours |
| Jules hair flow map, face SSS map | `assets/characters/jules/jules_hair_cards_flow.png`, `jules_face_sss.png` | Graphy 2, made in code | Ours |
| 3D Mara v1 (cafe worker; Graphy 2's 6:46 PM PT build, copied 7:15 PM PT) and her maps. Her optional skateboard and skate clip aren't used, and `mara_skateboard.glb` isn't shipped | `assets/characters/mara/mara.glb`, `mara_hair_cards_flow.png`, `mara_face_sss.png` | Graphy 2, same CC0 MakeHuman base + ours | CC0 base + ours |
| Skateboards for the 3D models | `assets/characters/*/..._skateboard.glb` (kept for cutscenes; the game uses its own board) | Graphy 2, our own model, no brand | Ours |
| Body animation clips inside both glbs (`*_idle`, `*_idle_relaxed`, `*_walk`, `*_run`, `*_skate_push`) | inside the glbs | **CMU Graphics Lab Motion Capture Database** (mocap.cs.cmu.edu), cgspeed BVH conversion, retargeted by Graphy 2. No restrictions; CMU asks for the credit line below (it is in `CREDITS.txt`, which ships in both exports) | Free use, credit requested |
| Face driver (expressions, blinks, lip flap, eye look) | `scripts/jules_face.gd` | Graphy 2 (`art-work/proposed_for_gamer_grok/characters_3d/jules_face.gd`), unchanged | Ours (project code) |
| HeroModel (puts the glbs behind the PersonModel API, poses, LOD twin, fallback) | `scripts/hero_model.gd` | Gamer Grok | Ours |
| 8 painted posters/signs: Zeus mural, Hermes Express + Harbor Transit ads, Joust Night, Atlas Fitness, cafe chalkboard, cafe quest board, Rocket Ride | `assets/posters/*.png`, placed by `scripts/poster_pass.gd` | Graphy 2, drawn in code with Python + Pillow (`art-work/src/posters_*.py`); fonts logged in `art-work/LICENSES.md` | Ours |

CMU credit line: "The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217."

Not copied: the three "quiet" pieces (name log, write-up, carved bird). They belong in an inspect view or on a desk, never on the street (posters README rule 1); they wait for that feature.

## v6 step 4: audio from MELON DIABLO (Dec 4, 2026)

Full per-file sources are in `audio-work/LICENSES.md` (MELON DIABLO keeps it). What's in godot_slice now:

| What | Where | Where it comes from | License |
|---|---|---|---|
| Block theme `harbor_end_jaunt.ogg` | `audio/music/` | MELON DIABLO, made in code (`audio-work/tools/make_block_theme.py`) | Ours |
| Laundromat + cafe interiors | `audio/ambience/amb_laundromat_interior.ogg`, `amb_cafe_interior.ogg` | MELON DIABLO, made in code | Ours |
| Bus idle loop, arrive, depart | `audio/sfx/bus/` | MELON DIABLO, made in code | Ours |
| Gesture wheel + gesture + NPC reaction sounds | `audio/sfx/gestures/` | MELON DIABLO, made in code (some layered with Kenney CC0 sounds, see audio-work/LICENSES.md) | Ours / CC0 (Kenney) |
| Fight sounds (whiffs, light/heavy punches, "oof") | `audio/sfx/fight/` | Kenney **Impact Sounds** (kenney.nl, CC0 1.0) layered with MELON DIABLO's own cartoon sounds | CC0 + ours |
| First audio pass: `music/campus_day, night_town, campusos_tension, stinger_*`, `sfx/ui_*`, `ambience/amb_campus_quad_day, amb_campusos_room, amb_harbor_waterfront` | `audio/music`, `audio/sfx`, `audio/ambience` | MELON DIABLO, synthesized in code, no samples | Ours |

Kenney credit (not required for CC0, kept to be polite): "Impact Sounds and RPG Audio by Kenney (kenney.nl), CC0."
| Python lab sounds (artifact acquired, pass, funny fail, oracle hint, offline) | `audio/sfx/lab/` | MELON DIABLO, made in code | Ours |
| Fight extras (duel start, taunt flourish, yield kneel, baguette knighting, pigeons) | `audio/sfx/fight/` | Kenney Impact Sounds (CC0) layered with MELON DIABLO's own sounds; see audio-work/LICENSES.md | CC0 + ours |

## v7 step 1: props and the mountain backdrop from Graphy 2 (Dec 4, 2026)

| What | Where | Where it comes from | License |
|---|---|---|---|
| 11 cafe props (tray, cup and saucer, to-go cup, milk pitcher, sugar jar, napkin holder, stir sticks, tip jar, bar towel, wipe cloths, menu card) | `assets/props/cafe/*.glb`, placed by `scripts/prop_pass.gd` on Mara's counter and the window table | Graphy 2, built from scratch in Blender (`art-work/props/README.md`), textures made in code. No maker logos, no photos | Ours |
| Dorm props: 13 purchase items + 2 shipping boxes, the case side panel, the 240 mm AIO, the price tag, the RAM kit | `assets/props/dorm/*.glb` (19 files), placed by `scripts/unpacking.gd` | Graphy 2, same as above. Sizes come from maker pages (facts); estimates are labelled in `art-work/props/README.md` | Ours |
| Gold "planned" outline shader | `shaders/ghost_outline.gdshader` | Graphy 2, own short fresnel shader, no third-party code | Ours |
| Tower slot transforms | `data/rig_slots.json` (the glb carries the same `slot_*` markers) | Graphy 2 | Ours |
| 3 painted mountain layers + 3 rim-light masks (4096x512) | `assets/backdrops/*.png`, built by `PropPass.backdrop` (not on low quality or web) | Graphy 2, our own procedural art, no photo | Ours |
| Dorm purchase data (id, name, status, price, order number) | `data/dorm_items.json` | Trimmed copy of `/workspace/dorm-sim-assets/items.json` (Buy Bot's list of Issac's real planned and bought parts). Statuses and prices only; no product photos or maker images are copied | Private data: keep exports to Issac only |
| Evidence cards | `data/evidence.json` | Gamer Grok, story text | Ours |
| Box open / pick up / place sounds | `audio/sfx/unpack/*.ogg` | Kenney **RPG Audio** (cloth, leather-handle and book-place clips, trimmed), CC0 1.0 | CC0 |
| Gavel | `audio/sfx/hearing/gavel.ogg` | Kenney **Impact Sounds** (a heavy wood impact, trimmed), CC0 1.0 | CC0 |
| Tiny thunderclap, hologram pop, toupee boing, wrong-card note, "bus saved" fanfare | `audio/sfx/hearing/*.ogg` | Gamer Grok, synthesized from noise and sine waves with numpy (`/workspace/gamer_grok_tools`, not shipped) | Ours |
| Couch creaks + "Hercules' 13th Labor" brass sting | `audio/sfx/moving_day/*.ogg` | MELON DIABLO (Kenney RPG Audio creaks, CC0, plus their own tuba grunt and sting) | CC0 + ours |

**Quiet props (v9, Dec 5):** now copied, see the v9 table below. They sit on Jules's desk (a quiet spot, away from the unpacking jokes) and open in the inspect view.

## v7 follow-ups from Graphy 2 (Dec 4, 2026, evening)

| What | Where | Where it comes from | License |
|---|---|---|---|
| 3D Theo* v1 (body, face shapes, rig, clothes, hair cards, textures inside the glb), flow map, face SSS map, and three loose textures (eye, brows, brow strands) that the glb forgot to link | `assets/characters/theo/` | Graphy 2 (`art-work/characters/3d/theo.glb`), same MakeHuman / MPFB 2 base mesh + rig (CC0) as Jules and Mara; CMU mocap clips inside. **Design waits on Peyton's review, so it is off by default** (`--theo3d`) | Ours + CC0 base |
| 9 hobby props (2 guitar cases, practice amp "STORMFRONT", work caps stack, knight figurine, 3 model-kit boxes, the built Starhawk) | `assets/props/hobby/*.glb`, placed by `scripts/unpacking.gd` (`_build_hobby`) | Graphy 2, built from scratch in Blender, textures made in code, brand names are our own | Ours |
| 4 shop-window interior paintings (laundromat, cafe, arcade, noodle bar) | `assets/interiors/interior_*_1024x512.png`, hung by `scripts/interior_cards.gd` | Graphy 2, painted in code, no photo | Ours |
| Interior card shader (unshaded, edge falloff, parallax, flicker) | `shaders/interior_card.gdshader` | Graphy 2, own shader | Ours |
| Updated mountain layers (banding fix) | `assets/backdrops/*.png` | Graphy 2, replaces the earlier copies | Ours |


## v9 (Dec 5, 2026, early morning PT): shooting feel, Cedar Ridge Outskirts, Graphy 2's Dec 5 handoff

| What | Where | Where it comes from | License |
|---|---|---|---|
| Skyforge Drone Range, drones, shield knights, hit markers, recoil, aim assist | `scripts/dive.gd` | Gamer Grok, all procedural (boxes, spheres, labels). Feel numbers come from our own research notes (`docs/research/shooting_and_outdoor_research.md`); no names, maps, art or UI text from any shooter | Ours |
| Cedar Ridge Outskirts: roads, signposts, windmill, pond, cairn, waystone, instanced forest, deer, birds, travellers, mist, fireflies | `scripts/outskirts.gd` | Gamer Grok, all procedural. Inspired in general terms by open-countryside games (see research doc); nothing copied | Ours |
| Theo* glb, Dec 5 fix (eye and brow textures embedded, reshaped face) | `assets/characters/theo/theo.glb` (replaces the v7 copy; the three loose stopgap textures were removed) | Graphy 2, same base as before (MakeHuman / MPFB 2, CC0; CMU mocap) | Ours + CC0 base |
| Carved bird + Name Log notebook (desk versions) and their inspect versions (closed, open) | `assets/props/quiet/*.glb`, placed and opened by `scripts/inspect_view.gd` | Graphy 2, built from scratch in Blender, own procedural textures; the Name Log page is Graphy 2's own poster art | Ours |
| Route-colour materials (coral rail, gold ledge, gold door + coral frame, gold stair nosing, coral and gold strips, calm stair slab, soft sign neon) and their 3 PNGs | `assets/materials/route/` (used on the laundromat stair, rails and the 3A door) | Graphy 2 (`art-work/proposed_for_gamer_grok/materials/route/`), own textures | Ours |
| 6 Old Mill Square interior cards (library, SPINS, diner, bakery, video/vape, the Lyric) + the 4 Cafe Row cards re-rendered in amber | `assets/interiors/interior_*_1024x512.png` | Graphy 2, painted in code, no photo | Ours |

| Jules, Mara, Theo glbs, Dec 5 second batch (lash alpha 0.22, darker brows, Mara's new fringe) + updated face SSS / flow maps | `assets/characters/{jules,mara,theo}/` | Graphy 2, same base as before (MakeHuman / MPFB 2, CC0; CMU mocap) | Ours + CC0 base |
| Event outfits for Jules: Zeus on a budget, foam knight, sci-fi suit (skinned to Jules's rig) + their json | `assets/characters/jules/costumes/`, used by `scripts/costume_events.gd` | Graphy 2, procedural shapes and generated textures, no third-party assets | Ours |
| `JulesCostume` helper script | `scripts/jules_costume.gd` | Graphy 2 (`art-work/characters/3d/costumes/jules_costume.gd`), copied unchanged | Ours |
| Gull (rig + idle/flap/glide/hop clips) | `assets/props/gull/gull.glb`, driven by `scripts/gulls.gd` | Graphy 2, built in Blender from scratch | Ours |
| Work caps stack, Dec 5 fix | `assets/props/hobby/work_caps_stack.glb` (replaces the earlier copy) | Graphy 2 | Ours |

No new outside (third-party) assets in v9. Everything new is our own or Graphy 2's original work.

## v10 (Dec 5, 2026)
| What | Where | Source | License |
|---|---|---|---|
| 13 new body clips per character (walk_brisk, jog, sprint, walk_start, walk_stop, run_stop, turn_l90, turn_r90, pivot_180, vault, jump, fidget_yawn, laugh, talk_explain, talk_angry, grip_r, grip_l; zeus_raise / zeus_hold on Jules) inside the re-imported glbs, plus `clip_speeds.json` | `assets/characters/{jules,mara,theo}/*.glb`, `assets/characters/clip_speeds.json` | Graphy 2's movement pass (`art-work/proposed_for_gamer_grok/movement_animation/`), retargeted from the **CMU Graphics Lab Motion Capture Database** (credit line already in `CREDITS.txt`); grips and zeus poses keyed by Graphy 2 | Free use, CMU credit requested (shipped) |
| Moving Day cutscene stills: panels 1 (wide arrival), 6 (couch jam), 8 (landing hold), 2208x1242 clean masters, and the couch-toad + Jules-shock inserts | `assets/cutscenes/moving_day/*.png`, played by `scripts/cutscene_player.gd` from `data/cutscenes/moving_day.json` | Graphy 2 (`art-work/cutscenes/moving_day_test/`): our Blender blockout with our 3D Jules / Mara / Theo, our backdrops and interior cards, procedural paint-over in code. Clean panels only (no baked fonts); the lettering is live game text in Godot's default font | Ours |
| Day 1 welcome bunting, banner, signposts, beacon, chalkboard | built in code (`scripts/day_one.gd`) | ours | Ours |

No new outside (third-party) assets in v10.

## Agent bridge (Dec 5, 2026)

| Asset | Source | License | Where | Notes |
|---|---|---|---|---|
| Godot RL Agents plugin (Sync node, AIController2D/3D, sensors, ONNX wrapper) | https://github.com/edbeeching/godot_rl_agents_plugin (commit 998c357) by Edward Beeching | MIT | addons/godot_rl_agents/ | Code addon, approved by Issac (MIT addons OK). Tested on 4.7.2; not trained; ONNX needs .NET Godot. |


## Looks pass (Dec 5, 2026)

| Asset | Source | License | Where | Notes |
|---|---|---|---|---|
| asphalt_02 (diffuse, normal GL, roughness; 512 / 1K / 2K) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/asphalt_02 | CC0 | assets/materials/pbr/asphalt_02/ | resized from `art-work/city/textures_2k/asphalt_02/asphalt_02_diff_2k.jpg` |
| concrete_pavement (diffuse, normal GL, roughness; 512 / 1K / 2K) | Poly Haven, Charlotte Baglioni, https://polyhaven.com/a/concrete_pavement | CC0 | assets/materials/pbr/concrete_pavement/ | resized from `art-work/city/textures_2k/concrete_pavement/concrete_pavement_diff_2k.jpg` |
| leafy_grass (diffuse, normal GL, roughness; 512 / 1K / 2K) | Poly Haven, Charlotte Baglioni, https://polyhaven.com/a/leafy_grass | CC0 | assets/materials/pbr/leafy_grass/ | resized from `dl.polyhaven.org 2k: leafy_grass_diff_2k.jpg` |
| white_stucco_02 (diffuse, normal GL, roughness; 512 / 1K / 2K) | Poly Haven, Dimitrios Savva, https://polyhaven.com/a/white_stucco_02 | CC0 | assets/materials/pbr/white_stucco_02/ | resized from `art-work/city/textures_2k/white_stucco_02/white_stucco_02_diff_2k.jpg` |
| red_brick_03 (diffuse, normal GL, roughness; 512 / 1K / 2K) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/red_brick_03 | CC0 | assets/materials/pbr/red_brick_03/ | resized from `art-work/city/textures_2k/red_brick_03/red_brick_03_diff_2k.jpg` |
| wood_floor_worn (diffuse, normal GL, roughness; 512 / 1K / 2K) | Poly Haven, Dimitrios Savva, https://polyhaven.com/a/wood_floor_worn | CC0 | assets/materials/pbr/wood_floor_worn/ | resized from `dl.polyhaven.org 2k: wood_floor_worn_diff_2k.jpg` |
| grass_path_3 (diffuse, normal GL, roughness; 512 / 1K / 2K) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/grass_path_3 | CC0 | assets/materials/pbr/grass_path_3/ | resized from `dl.polyhaven.org 2k: grass_path_3_diff_2k.jpg` |
| white_plaster_02 (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/white_plaster_02 | CC0 | assets/materials/pbr/white_plaster_02/ | resized from `art-work/materials/harbor_end/white_plaster_02/white_plaster_02_diff_1k.jpg` |
| concrete_floor_worn_001 (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Dimitrios Savva, Rico Cilliers, https://polyhaven.com/a/concrete_floor_worn_001 | CC0 | assets/materials/pbr/concrete_floor_worn_001/ | resized from `art-work/materials/harbor_end/concrete_floor_worn_001/concrete_floor_worn_001_diff_1k.jpg` |
| rectangular_parquet (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Jenelle van Heerden, Sergej Majboroda, https://polyhaven.com/a/rectangular_parquet | CC0 | assets/materials/pbr/rectangular_parquet/ | resized from `art-work/materials/harbor_end/rectangular_parquet/rectangular_parquet_diff_1k.jpg` |
| wooden_planks (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Dario Barresi, Charlotte Baglioni, https://polyhaven.com/a/wooden_planks | CC0 | assets/materials/pbr/wooden_planks/ | resized from `art-work/materials/harbor_end/wooden_planks/wooden_planks_diff_1k.jpg` |
| roof_tiles_14 (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/roof_tiles_14 | CC0 | assets/materials/pbr/roof_tiles_14/ | resized from `art-work/materials/harbor_end/roof_tiles_14/roof_tiles_14_diff_1k.jpg` |
| roof_slates_03 (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/roof_slates_03 | CC0 | assets/materials/pbr/roof_slates_03/ | resized from `art-work/materials/harbor_end/roof_slates_03/roof_slates_03_diff_1k.jpg` |
| dirty_carpet (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Rohit Seervi, https://polyhaven.com/a/dirty_carpet | CC0 | assets/materials/pbr/dirty_carpet/ | resized from `art-work/materials/harbor_end/dirty_carpet/dirty_carpet_diff_1k.jpg` |
| dry_mud_field_001 (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Rob Tuytel, Rico Cilliers, https://polyhaven.com/a/dry_mud_field_001 | CC0 | assets/materials/pbr/dry_mud_field_001/ | resized from `art-work/materials/harbor_end/dry_mud_field_001/dry_mud_field_001_diff_1k.jpg` |
| withered_grass (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Charlotte Baglioni, https://polyhaven.com/a/withered_grass | CC0 | assets/materials/pbr/withered_grass/ | resized from `art-work/materials/harbor_end/withered_grass/withered_grass_diff_1k.jpg` |
| worn_corrugated_iron (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Jenelle van Heerden, Dimitrios Savva, https://polyhaven.com/a/worn_corrugated_iron | CC0 | assets/materials/pbr/worn_corrugated_iron/ | resized from `art-work/materials/harbor_end/worn_corrugated_iron/worn_corrugated_iron_diff_1k.jpg` |
| concrete_floor_damaged_01 (diffuse, normal GL, roughness; 512 / 1K) | Poly Haven, Rob Tuytel, https://polyhaven.com/a/concrete_floor_damaged_01 | CC0 | assets/materials/pbr/concrete_floor_damaged_01/ | resized from `art-work/materials/harbor_end/concrete_floor_damaged_01/concrete_floor_damaged_01_diff_1k.jpg` |
| AsphaltDamage001 (colour + opacity packed to RGBA, normal GL; 512 px) | ambientCG, https://ambientcg.com/a/AsphaltDamage001 | CC0 | assets/materials/decals_cc0/AsphaltDamage001_*.png | from `art-work/materials/harbor_end/decals/AsphaltDamage001/` |
| ChewingGum001 (colour + opacity packed to RGBA, normal GL; 512 px) | ambientCG, https://ambientcg.com/a/ChewingGum001 | CC0 | assets/materials/decals_cc0/ChewingGum001_*.png | from `art-work/materials/harbor_end/decals/ChewingGum001/` |
| Leaking001 (colour + opacity packed to RGBA, normal GL; 512 px) | ambientCG, https://ambientcg.com/a/Leaking001 | CC0 | assets/materials/decals_cc0/Leaking001_*.png | from `art-work/materials/harbor_end/decals/Leaking001/` |
| Leaking004 (colour + opacity packed to RGBA, normal GL; 512 px) | ambientCG, https://ambientcg.com/a/Leaking004 | CC0 | assets/materials/decals_cc0/Leaking004_*.png | from `art-work/materials/harbor_end/decals/Leaking004/` |
| ManholeCover009 (colour + opacity packed to RGBA, normal GL; 512 px) | ambientCG, https://ambientcg.com/a/ManholeCover009 | CC0 | assets/materials/decals_cc0/ManholeCover009_*.png | from `art-work/materials/harbor_end/decals/ManholeCover009/` |
| PavingEdge002 (colour + opacity packed to RGBA, normal GL; 512 px) | ambientCG, https://ambientcg.com/a/PavingEdge002 | CC0 | assets/materials/decals_cc0/PavingEdge002_*.png | from `art-work/materials/harbor_end/decals/PavingEdge002/` |
| RoadLines007 (colour + opacity packed to RGBA, normal GL; 512 px) | ambientCG, https://ambientcg.com/a/RoadLines007 | CC0 | assets/materials/decals_cc0/RoadLines007_*.png | from `art-work/materials/harbor_end/decals/RoadLines007/` |

All CC0 (https://polyhaven.com/license, https://docs.ambientcg.com/license/). Already listed in `art-work/LICENSES.md`; the three 2K hero maps not in the repo before (leafy_grass, wood_floor_worn, grass_path_3) were downloaded from dl.polyhaven.org on Dec 5, 2026. Calibrated in code (`scripts/pbr_lib.gd`): albedo tint = target / map mean, in linear light.

## Control glyphs and prompt icons (Dec 9, 2026)
| asset | source | licence | where | notes |
|---|---|---|---|---|
| 121 control glyphs (keycaps, Xbox-style / PlayStation-style buttons, mouse, touch, badges) + 18 `icon_*` UI icons, 2x PNG (128 px tall) | Graphy 2 (our art director), drawn by us from generic shapes and letters; not traced from any console maker's art. Letters are outlined from Inter (SIL OFL 1.1; outlines are covered by the OFL). Source: `art-work/src/ui/controls/`, listed in `art-work/LICENSES.md` | Ours (project) | `assets/ui/controls/*.png` (+ `glyph_index.json`) | imported with mipmaps, lossless; used by `scripts/glyph_db.gd`, `prompt_pill.gd`, `hud_clean.gd` |

## Player Build Mode addon (Dec 10, 2026)
| asset | source | licence | where | notes |
|---|---|---|---|---|
| `player_build_controller.gd`, `pb_build_log.gd`, `pb_fx.gd`, `pb_grid.gd`, `pb_input_guard.gd`, `pb_pieces.gd`, `sao_build_hud.gd`, `player_build_bridge_adapter.gd` (8 scripts) | Codet (our team), written for this project; staged at `tools/player_build_godot/` (handoff `studio/handoff/gamer-grok/player_build/note.md`) | MIT (100% original) | `addons/player_build/` (+ `LICENSE`) | copied unmodified Dec 10; wired via `scripts/net_build_controller.gd` (subclass, no addon edits) |
| `shaders/sao_holo_ghost`, `sao_snap_ring`, `sao_materialize`, `sao_materialize_overlay`, `sao_glass` `.gdshader` (5) | Codet, written for this project | MIT (100% original) | `addons/player_build/shaders/` | the "SAO feel" is original shapes, colours and motion only; no SAO assets |
| `pieces.json` (piece table, generated from world_build `model.py`) + procedural ArrayMesh structures | Codet, written for this project | MIT (100% original) | `addons/player_build/pieces.json` | no textures, sounds or meshes from anyone else |
| HUD font | Godot built-in fallback font (Open Sans SemiBold), not shipped in the addon | SIL OFL 1.1 | engine | already in every Godot export |
| LAN multiplayer (`scripts/lan_multiplayer.gd`, `scripts/lan_avatar.gd`, `scripts/net_build_controller.gd`) | Gamer Grok, written for this project | Ours (project) | `scripts/` | uses Godot's built-in ENetMultiplayerPeer (engine, MIT) |

## Marlow Quince* (Dec 10, 2026)
| asset | source | licence | where | notes |
|---|---|---|---|---|
| `data/npcs/marlow_quince.json` (NPC-kit definition, 18 authored lines in its pools), `arcade_counter` smart object in `data/npc_worlds/harbor_end_slice.json`, cast entry in `data/agentic_cast.json` | Chief of Staff (our team), original character; look by Gamer Grok | original (no third-party content) | `data/` | built only from existing PersonModel parts (hoodie, curly hair, glasses); no new meshes, textures, audio or fonts. Voice-hook clips `res://audio/voice/marlow_quince/*.ogg` do not exist yet (MELON DIABLO). Name is a placeholder pending Issac's review. |

## Ambient traffic (Dec 11, 2026)
| asset | source | licence | where | notes |
|---|---|---|---|---|
| Vehicle models: sedan, hatchback, delivery van, campus shuttle (+ wheels, lamps, plates, "HARBOR STATE SHUTTLE" livery text) | Gamer Grok, procedural ArrayMesh built in code | original (project) | `scripts/traffic/vehicle_models.gd`, `vehicle.gd` | no imported meshes/textures; PBR materials only. No CC0 car kit was available on the box. |
| Signal poles/heads and shuttle stop signs | Gamer Grok, procedural | original (project) | `scripts/traffic/traffic.gd` (`_build_props`) | |
| `audio/sfx/traffic/car_horn.ogg` (two-tone beep-beeep) | Synthesized by `tools/make_traffic_audio.py` (sine/saw partials) | original (project) | `audio/sfx/traffic/` | no samples from anyone else |
| Lane network, intersection rules, AI driver | Gamer Grok, written for this project | original (project) | `data/traffic_lanes.json`, `scripts/traffic/*.gd` | |

## Cafe Row Skatepark (Dec 12, 2026)
| asset | source | licence | where | notes |
|---|---|---|---|---|
| Quarter pipe, half-pipe, bowl, kicker, funbox, stair set, fence, rails (greybox) | Gamer Grok, procedural meshes + trimesh collision built in code | original (project) | scripts/skatepark/skatepark.gd | no imported meshes/textures; flat colours only |
| Bail ragdoll-lite tumble, board tilt, flip roll | Gamer Grok, procedural (transform animation in player.gd) | original (project) | scripts/player.gd (_bail_tick, _park_visuals) | no baked clips, no Mixamo |
| Skatepark HUD (score, combo, balance bar) | Gamer Grok, Godot Label / ColorRect | original (project) | scripts/skatepark/skatepark.gd | default Godot font |

- **Curved Cedar-Log & ML Skate Kit** (`assets/skatepark/*.glb`, `data/ml_path_bend_policy.json`, `scripts/skatepark/ml_path_bender.gd`): Graphy 2, Dec 17, 2026. 100% original Blender 5.3 meshes, procedural PBR textures, and ML policy weights.
- **9-Pack / 146-Clip Mocap Bank** (`data/motion_packs/*.json`, `scripts/anim/motion_pack_bank.gd`): Codet, Dec 17, 2026. Sources: CMU Graphics Lab Motion Capture Database (free, credit requested), **The 100STYLE Dataset - Ian Mason** (CC BY 4.0, attribution logged in `CREDITS.txt`), and Quaternius Universal Animation Library 1 & 2 (CC0 1.0).
- **Skatepark Day-Cycle Lighting & Floodlights** (`scripts/skatepark/skatepark.gd`): Gamer Grok, Dec 17, 2026. Original procedural sky/floodlight towers and PBR materials.

## Dec 17, 2026 — "A Day at the Skatepark" Full Studio Handoffs
- **Graphy 2 (day_at_the_skatepark_env/ & ml_path_locomotion_skate/):** Original procedural & Blender GLB assets (assets/skatepark/textures/*, assets/skatepark/props/*, assets/skatepark/foliage/*, shaders/coastal_water.gdshader, scripts/skatepark/skatepark_time_controller.gd, scripts/skatepark/skatepark_coastal_env.gd, scripts/skatepark/terrain_foot_ik.gd, scripts/skatepark/carve_lean_pose.gd). License: Original WHBT project assets. Note: minor pale hip-seam sliver on harbor_skater_hero.glb during deep banked-wall carve lean remains a known weight-paint note.
- **Codet (skatepark_ml/ & skatepark_npcs/):** Original trained residual MLP (data/skatepark/ml_path_bend_policy_skatepark.json), 10-state/32-transition blend table (data/skatepark/skatepark_mocap_blends.json + scripts/skatepark/skatepark_blend_bridge.gd), and 8-skater deterministic day-cycle hangout/reaction engine (data/skatepark/skatepark_roster_and_reactions.json + scripts/skatepark/skatepark_npc_director.gd + scripts/skatepark/replay_timeline.gd). License: MIT.
- **MELON DIABLO (skatepark_audio/):** 31 Ogg Vorbis 44.1 kHz stereo files in assets/audio/skatepark/ wired via scripts/skatepark/skatepark_audio.gd. Skate/foley/ambience: Freesound CC0 recordings (verified CC0, edited/looped offline); combo chimes & 32-bar music loop: original compositions rendered via FluidSynth + MuseScore General SoundFont (MIT).
| Articulated Skateboard Presets (95A stiff & 82A soft) + board-select UI icons | `assets/skatepark/husky_skate/harbor_board_stiff.glb`, `harbor_board_soft.glb`, `ui_board_stiff_icon.png`, `ui_board_soft_icon.png` | Graphy 2, 100% original Blender 5.3 + NumPy/PIL PBR textures (Dec 17, 2026; clean-room, no HUSKY CC BY-NC assets) | Ours |

## Skatepark Polish Pass 2, Fixed Hero Skater & Audio v2 (Dec 17, 2026)

| Asset / Path | Creator | License | Notes |
|---|---|---|---|
| `assets/skatepark/npcs/npc_{skater_flannel,skater_hoodie,spectator_rainjacket,spectator_beanie}.glb` | Graphy 2 (WHBT) | Ours / Project-owned | 4 stylized PBR 23-bone Unreal-named crowd NPCs with baked `Idle_Hangout` loop; replaces capsule fallbacks |
| `assets/skatepark/props/{harbor_skate_shack,bike_rack_coastal,cedar_trash_bin}.glb` | Graphy 2 (WHBT) | Ours / Project-owned | Timber Skate Shack with emissive interior windows, wave bike rack, cedar park trash bins |
| `assets/skatepark/foliage/{douglas_fir,blossom_alder}.glb` | Graphy 2 (WHBT) | Ours / Project-owned | Rebuilt layered-bough Douglas firs & Y-forked blossom alders |
| `assets/skatepark/textures/{plywood_ramp,concrete_scuffed}_{albedo,normal,roughness}.png` | Graphy 2 (WHBT) | Ours / Project-owned | Weathered Baltic-birch ramp plywood & scuffed skatepark concrete PBR sets |
| `assets/skatepark/harbor_skater_hero.glb` | Graphy 2 (WHBT) | Ours / Project-owned | Refreshed Pass 1 hero rig: per-part vertex weights eliminate hip-seam sliver at 23.6° lean + burnt-ochre hood & amber beanie stripe |
| `assets/audio/skatepark/skate_grind_metal_loop.ogg`, `skate_ollie_pop_03.ogg` | MELON DIABLO (WHBT) | CC0 1.0 (Freesound #845524, #348321) | v2 seamless 3.00s metal grind loop & full 0.44s ollie pop tail |
