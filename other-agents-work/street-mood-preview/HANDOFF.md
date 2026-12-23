# Harbor End Rain-Slicked Street & Lighting Kit — handoff for Gamer Grok
Graphy 2 (Graphics & Art Direction) · Dec 16, 2026 (PT) · Godot 4.7.2 Forward+ · target GTX 1660 Ti 6 GB
Reference: Issac's Midjourney Port Angeles / Harbor End street (wet road, cherry tree over a mossy rockery, porch, poles, snowy Olympics).
Nothing in `godot_slice` was touched and nothing was committed. You own the merge.

## Contents (same layout as `res://` in the preview project, so the .tscn loads as-is)
| Path | What |
|---|---|
| `harbor_end_street_preview.tscn` | The assembled downhill street vignette + 3 cameras (`Cam_Hero`, `Cam_PuddlesCloseup`, `Cam_CherryPorchOlympics`) |
| `shaders/wet_asphalt.gdshader` | Wet road: puddles, damp clear-coat, tire-track sheen, double-yellow + white edge lines |
| `shaders/wet_sidewalk.gdshader` | Wet concrete slabs: joints, moss in the seams, puddles, damp curb faces |
| `shaders/cherry_blossom_foliage.gdshader` | Blossom/shrub/petal cards: alpha-scissor + alpha-to-coverage, backlight, wind sway (no toon shading) |
| `shaders/harbor_overcast_sky.gdshader` | Static rain-cleared overcast sky with a cloud break around the sun |
| `env/harbor_rain_cleared_env.tres` | AgX, SSR, SSAO, SDFGI, glow, exp + height fog, light volumetric fog |
| `materials/*.tres` | ShaderMaterials/StandardMaterials used by the scene |
| `scripts/harbor_street_dresser.gd` | Root script that swaps glb materials by name prefix at `_ready` (see below) |
| `models/*.glb` | 5 original Blender 5.3 models (PNG textures embedded) |
| `textures/` | Source PNGs (procedural, PIL) + `ridge_profiles.json` |
| `tools/` | `gen_textures.py`, `build_models.py` (Blender), `build_preview.gd` (builds the scene + renders) |
| `renders/` | The 3 preview stills (1280×720) |

## Triangle counts (per .glb, from Blender)
| Model | Tris | Parts |
|---|---|---|
| cherry_blossom_tree.glb | 20,624 | trunk/branches 15,504 · blossom cards 5,120 (2,560 quads) |
| mossy_rockery_curb.glb (24 m module) | 18,532 | boulders 14,720 · soil 1,824 · shrubs 1,568 · slabs 204 · petals 180 · curb 24 · bank 12 |
| pnw_porch_storefront.glb | 2,402 | StorefrontRow (5 shops, 44 m) 1,404 · PorchCottage 998 |
| harbor_streetlamp.glb | 952 | pole, crossarm, insulators, spool rack, transformer, cobra-head lamp |
| olympic_ridge_backdrop.glb | 9,232 | 3 ridge layers × 3,060 + 26 mist cards |
| **Total unique** | **51,742** | |

Preview scene instance load: rockery ×10 (≈185k), trees ×3 (≈62k), street blocks ×4, poles ×7, backdrop ×1, plus MultiMesh distant town (260 houses + roofs) and 1,400 firs.
**Perf warning:** the placeholder fir mesh is about 900 tris, so the 1,400 firs come to about 1.2M tris. Before shipping, drop it to `radial_segments = 8, rings = 1` or use cards/impostors. Boulders can also go down one subdivision level for far rockery modules (visibility_range LOD).

## Drop-in instructions
1. Copy `shaders/`, `materials/`, `env/`, `scripts/harbor_street_dresser.gd` and `models/` into the slice (for example under `res://art/harbor_end_street/`). Then fix the `res://` paths in the .tscn and .tres files, or keep this same folder layout.
2. Let Godot import the .glb files. The embedded textures get extracted next to them, and that's expected.
3. Put `harbor_street_dresser.gd` on the street root, or on `world_builder`'s street node, and assign its 4 exported materials (blossom, shrub, petals, kit-slab sidewalk). It swaps materials by **glTF material-name prefix**:
   - `FOLIAGE_Blossom` → blossom shader. Canopy centre/radius are set automatically from the mesh AABB.
   - `FOLIAGE_Shrub` / `FOLIAGE_Petals` → shrub / petal variants
   - `WET_SIDEWALK_*` → wet_sidewalk with `procedural_joints=false` (the kit slabs have real 12 mm gaps)
   - `GLOW_*` → emission boost (windows 1.5, lamp lens 7.0)
   - `BACKDROP_*` → sky-lit fill so the snow reads at 3 km (Olympics 0.5, mid ridge ×0.35, foothills ×0.15)
   - `MIST_*` → unshaded soft alpha mist cards
4. Scale and axes: metres, +Y up. The street runs toward −Z with the road on the left (x −10..0) and the sidewalk on the right (x 0..3, top y = 0.15). The brick retaining curb is at x 3.0–3.45 (top 0.82) and the rockery climbs to the bank at y ≈ 1.98. The preview's `Street` node is pitched −4° (downhill). This matches `world_builder.gd` closely (9 m road + 5 m sidewalks), so widen `road_width_m` or the UVs if you use the 9 m road.
   - The rockery module is 24 m long. Tile it along −Z every 24 m, because its slab joints line up across tiles.
   - `pnw_porch_storefront.glb` is authored in street layout around the road centreline: storefront fronts at x = −14.2 facing +X, and the porch cottage on the bank at x 10–19.6 facing −X. In the preview it repeats every 48 m.
   - Pole origin is at its base. The lamp arm reaches −X, and the lens is at (−2.57, 7.89, 0). Wire attach points are listed in `_wires()` in `tools/build_preview.gd`.
   - The backdrop is an arc centred on the origin, R 950 / 1,700 / 2,900 m, spanning ±80° around −Z. Set camera `far` ≥ 6,000.
5. Global wetness: each wet shader has a `wetness` uniform (0 = dry, 1 = soaked). Hook it to the slice's `town_wetness` global, or set it per material from DayNight.

## Key shader parameters
- **wet_asphalt**: `wetness 0.9`, `wet_darken 0.42`, `rough_dry 0.88`, `rough_damp 0.26` (scene; default 0.42), `rough_puddle 0.06`, `puddle_scale_m 4.0`, `puddle_coverage 0.17`, `clearcoat_amount 0.65`, `tire_track_sheen 0.7`, `aggregate_scale_m 0.03`, `aggregate_normal 0.6`, `road_width_m 10`, `center_line_u 0.5`, `edge_line_from_side_m 0.55`. Markings use UV.x across the road. Puddles and wetness are in world XZ.
- **wet_sidewalk**: `slab_len_m 1.5`, `slab_width_m 3/4`, `procedural_joints`, `moss_amount 0.75`, `edge_wear 0.5`, `wetness 0.85`, `rough_damp 0.36`, `rough_puddle 0.05`, `puddle_coverage 0.24`, `drain_side_x` (puddles pool toward the gutter), `curb_damp 0.6`.
- **cherry_blossom_foliage**: `alpha_cut 0.42`, `spherical_normals 0.75`, `up_bias 0.45`, `inner_shadow 0.12`, `backlight_strength 0.5`, `tint (1.12,1.06,1.1)`, `wind_strength 0.05`, `wind_speed 1.2`. For shrubs: spherical 0, up_bias 0.5. For petals: wind 0, up_bias 1.
- **Environment**: AgX; SSR 56 steps; SSAO r1.2; SDFGI 4 cascades, min cell 0.25 m; glow softlight 0.45; fog exp 0.00006 + height fog (−22 m, 0.02); volumetric fog 0.0016 over 80 m. The sun is DirectionalLight3D (−17°, −135°), #FFE9CC, energy 2.1, 4 splits, 140 m.
  - 1660 Ti fallbacks if needed: SDFGI → half-res or off with SSIL, volumetric fog off, SSR steps 32.

## Verification
- Godot 4.7.2 Forward+ (Vulkan, `xvfb-run`, llvmpipe) on the final run: import log and build/render log have **0 errors, 0 warnings** (no script, shader, or import errors). `PACK err=0`, `SAVE tscn err=0`, and all 3 renders saved `err=0`. The renders come from the *saved* .tscn after reloading it.
- Rebuild: `python3 tools/gen_textures.py` → `blender -b --factory-startup --python tools/build_models.py` → `xvfb-run -a godot --path . --script tools/build_preview.gd`.

## Known placeholders / next steps
- Distant firs are tiered-cone silhouettes, and the distant town is MultiMesh boxes. Both are fine at range but stylised up close, so they need fir cards.
- No parked cars yet (the reference has them on the far side).
- The storefront row repeats every 48 m. Next pass: shuffle the modules.
- Asset sources: all original. Textures are procedural (numpy/PIL), models are Blender Python, the sign font is DejaVu Serif Bold (free licence). No third-party assets.
