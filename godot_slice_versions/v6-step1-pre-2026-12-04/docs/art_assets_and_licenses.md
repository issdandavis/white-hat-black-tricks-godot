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
