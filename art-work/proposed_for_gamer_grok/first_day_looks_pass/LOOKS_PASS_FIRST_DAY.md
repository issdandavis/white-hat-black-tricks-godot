# First-day looks pass: realistic, GTX 1660 Ti target

By Graphy 2, Sat Dec 5, 2026 (PT). For Gamer Grok, to apply in `godot_slice/` after the countryside speed fix.
Direction from Issac (via Peyton): **realistic, "GTX-era open-world good or better", not toon.** All outline/toon advice is dropped.
Everything below is **original or CC0** (Poly Haven, ambientCG), every source is logged in `art-work/LICENSES.md`. Nothing from GTA or any other game. Game copy stays PG; coral `#FF3D6B` stays route-only; heavy beats change lighting, not Jules's outfit.

Pictures: `previews/today_vs_proposed.png` (today's game next to a mock of this brief) and `previews/palette_swatches.png`.
**The mock is NOT the game.** It is a scratch Godot 4.7.2 scene (`/workspace/jules-godot-check/looks_mock.gd`) built from the same Environment values written here. The game will look close, not identical.

---

## 0. What the game has today (read from `godot_slice`, so you can trust the "before")

| Fact | Where | Why it matters |
|---|---|---|
| Surfaces are flat colours plus procedural `TexGen` noise. **The Poly Haven sets in `art-work/city/textures_2k/` were never imported into the game.** | `world_builder.gd`, `town_art.gd` | This is the single biggest "not realistic" cause. Fix 2 below. |
| `env.tonemap_white = 6.0` does **nothing** under AgX. AgX reads `tonemap_agx_white` (default 16.29) and `tonemap_agx_contrast` (default 1.25). | `day_night.gd:51` | The tonemap is running on defaults. |
| Contrast is applied with `adjustment_contrast` (1.03 to 1.10 per mood). That is the "inferior" contrast: hues shift, highlights clip. | `day_night.gd:252` | Move it to `tonemap_agx_contrast`. |
| Lamps: pale-peach `OmniLight3D`, energy `2.2 * night`, range 9 or 16. Poles are emissive MultiMesh heads. Only about 8 real lights town-wide. | `world_builder.gd:129`, `town_builder.gd:737`, `day_night.gd` end | No sodium look, no pools of light on the road. |
| Outskirts ground = one flat `#6BAE5C` box with flat patch boxes. No grass, no rocks. | `outskirts.gd` | Fix 4. |
| Bedroom: wall-to-wall flat blue rug, no baseboard. Lab: 12 identical desks on a 3.2 m x 2.6 m grid. | `unpacking.gd`, `academy_rooms.gd:80,153` | Fix 3. |
| **All 70 character/prop/poster PNGs are imported `compress/mode=0` (Lossless).** That is uncompressed RGBA8 in VRAM, about 4x what it needs. About 241 MB per hero (Jules), 694 MB for all three heroes, about 1.0 GB for all authored art if everything is resident. (Estimate from file sizes x 4 bytes x 1.33 mips.) | every `*.png.import` | One bulk `.import` edit fixes it. See section 8. |
| Existing quality tiers work: SSAO medium+high, SSIL / SDFGI / volumetric fog / SSR high only and never on software GPUs, 2 vs 4 shadow splits, atlas 2048 vs 4096. | `day_night.gd set_quality` | Keep this structure. Add rows to it, do not replace it. |

---

## 1. Grade and time of day (Environment, tonemap, lights)

### 1A. Base Environment block (all times, replaces the lines in `day_night.gd` ~49-65)

```gdscript
env.tonemap_mode = Environment.TONE_MAPPER_AGX
env.tonemap_white = 6.0                 # DELETE (ignored by AgX)
env.tonemap_agx_white = 8.0             # was 16.29 default. Lower = punchier, 8.0 keeps highlights from blowing out
env.tonemap_agx_contrast = 1.15 + 0.10 * night   # NEW: 1.15 day, 1.25 night (this replaces the old adjustment contrast)
env.adjustment_enabled = true
env.adjustment_contrast = 1.0           # was md["contrast"] 1.03-1.10. Stop using it; remove the line at day_night.gd:252
env.adjustment_saturation = maxf(md["sat"], 1.08)   # mood table sat already 1.03-1.12; floor at 1.08
env.adjustment_brightness = 1.0
env.adjustment_color_correction = ArtDirection.grade_lut()   # but see 1D: halve its strength
```
Why these numbers: I rendered grey and colour patches through the game's Environment (`game_now`) and through this block (`prop_B`) with `looks_chart.gd`. The new block keeps blue-violet shadows without crushing blacks and keeps warm mids. Grey 0.18 maps to about 118/255 in both; grey 0.03 goes 28 to 39 (lifted toe), grey 8.0 stays 255. The old block is not wrong in the mids, it just clips and shifts hue in the highlights.

Keep: exposure per mood from `ArtDirection.MOODS` (1.0 by day, 1.03 to 1.12 at dusk and night), `ambient_light_sky_contribution = 0.7` (note: that leaves the mood ambient colour only 30% weight; the sky shader supplies the rest, so always judge ambient by looking, not by the number), glow `hdr_threshold = 1.0`, `fog_*` block as is.

### 1B. Per-time table (hours are the game clock; MOODS rows in brackets)

Only values that change are listed. Everything else stays as in `ArtDirection.MOODS`.

| Time | Sun colour / energy / elevation | Ambient colour / energy | Sky top / horizon | Exposure / AgX contrast / sat | Fog colour |
|---|---|---|---|---|---|
| **Morning 07:30** [7.3] | `#FFD6A8` / 1.25 / about 20 deg | `#ADBDEB` / 0.56 | `#3D7AEB` / `#DBD6DB` | 1.00 / 1.15 / 1.08 | `#DBDBEB` |
| **Day 13:00** [13.0] | `#FFF7E6` / 1.6 / 60+ deg | `#CCDEFF` / 0.50 | `#3080FF` / `#A8DEFF` | 1.00 / 1.15 / 1.08 | `#C7DEFC` |
| **Golden hour 19.4** [19.4] | **`#FFB366`** (was `#FFC27A`) / **1.9** (was 1.45) / **12 to 15 deg** | `#A3A3EB` / 0.58 | `#4780E6` / `#FFD69E` | **0.95** / **1.20** / 1.10 | `#FFD6A8` |
| **Dusk 20.6** [20.6] | `#FF8F5C` / 0.8 / 3 to 6 deg | `#8F8ADB` / 0.62 | `#384C99` / `#FF9E75` | 1.03 / 1.20 / 1.10 | `#F5AD8A` |
| **Blue hour 21.7** [21.7] | `#8F99FF` / 0.22 / below horizon fill | `#61669E` / 0.72 | `#121742` / `#524080` | 1.08 / 1.25 / 1.10 | `#4C477A` |
| **Night 23:00 to 04:00** [0.0] | moon `#9EADFF` / 0.16 / 30 deg | `#4C5485` / 0.78 (game) | `#090B21` / `#2B294F` | 1.12 / 1.25 / 1.10 | `#2B304F` |

Golden-hour shadow rule: at 19.4 the sun elevation must be 12 to 15 deg (shadow length 3.7 to 4.7x object height). Today's formula `elev = lerpf(25, maxf(68*arc, 4), ...)` is fine; just check the value at 19.4 and clamp it.
`glow_intensity = 0.45 + 0.45*night` stays; at night set `glow_bloom = 0.16` (the mock's value).
Heavy-beat block (`heavy`): keep as is. It already changes lighting only.

**Chart numbers for sanity (sRGB 0-255 after AgX + LUT, `prop_B`)**: day sun on grass 131,165,101; day shade on asphalt 27,37,53; golden sun on brick 194,87,54; golden shade on wall 116,122,166; sodium on asphalt 74,37,22; sodium on wall 219,155,112; night with no lamps on asphalt 4,13,37. If your in-game swatches are far from these, check the ambient first.

### 1C. Lights per time

| Light | Day / Morning | Golden hour | Dusk | Night |
|---|---|---|---|---|
| Sun (`DirectionalLight3D`) | see 1B | see 1B | see 1B | moon, see 1B |
| **Street lamp** (`SpotLight3D`, pointing straight down, 4.9 m up) | off | off | ramp `smoothstep(20.3, 21.2, hour)` | **colour `#FF9A3C`, energy 14, `spot_range` 12, `spot_angle` 62, `spot_angle_attenuation` 1.3**, `shadow_enabled` only on the 2 nearest lamps at High |
| Lamp head mesh emission | off | off | ramp | **`#FF9A3C` x 5 to 6** (bloom threshold 1.0 turns it into a glow, not a white blob) |
| Spill decal under each lamp | off | off | ramp | soft `#FF9A3C` radial, alpha 0.25, 6 m across (ours, 10-line Pillow job) |
| Shop windows (emission box) | off | off | ramp | colour `#FFA040`, **energy 1.0 to 1.3** (see mock lesson below); plus a no-shadow `OmniLight3D` `#FFA45A`, energy 0.8, range 4 per lit shop |
| Interior fill (bedroom lamp) | off | on | on | `OmniLight3D` `#FFC58A`, energy 1.2, range 3.5, no shadow |

**About #FF9A3C and 1900 to 2200 K.** `#FF9A3C` sits at roughly 2350 K on the blackbody curve, a touch warmer than a classic high-pressure sodium lamp (2000 to 2200 K, about `#FF8912` to `#FF9329`). Use `#FF9A3C` for light colour (what Issac asked for) and `#FF8A26` for the bare bulb emission if you want the hot 2000 K core. `Light3D.light_temperature` exists in 4.7.2 (I checked the class), but I did **not** test how it stacks with `light_color`, so leave it at 0 and use the hex values. Lamp-pool trick for the 1660 Ti: keep a pool of real lights (High 16, Medium 8, Low 4) and re-park them every 0.5 s on the nearest lamp poles; the other poles get emissive head only.

**Mock lessons (rendered in `previews/mock_street_night_sodium.png`):**
1. Window emission `#FFA45A` x 2.0 blew out to white. Use `#FFA040` x 1.0 to 1.3.
2. A roughness-0.06 "wet" quad with no reflection source reads as a **black hole**. Puddle decals need SSR (High) or a reflection probe. On Medium/Low use wet darkening instead: albedo x 0.55, roughness 0.35, no puddle shape.
3. Sodium light makes skin run hot (chart: Jules skin 173,67,18 under sodium). Keep the existing skin fill (`emission` 0.06) and the LUT toe lift; do not remove either at night.
4. Brick and asphalt under sodium look right out of the box (warm red brick, brown asphalt). No extra tinting needed.

### 1D. LUT
`ArtDirection.grade()` is the right idea (cool shadows, warm highlights, vibrance) but too strong for realism. At the end of `grade()` add `return c.lerp(o, 0.5)` (LUT at **50% strength**). Keep it 17^3. Already costs about +6% in my relative test (section 8).

---

## 2. PBR material list (CC0 only)

All sets are Poly Haven (CC0, https://polyhaven.com/license) unless noted. Maps: diffuse, `nor_gl` (OpenGL normal, what Godot wants), rough, ao. 2K URL pattern (tested, HTTP 200): `https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/<id>/<id>_<map>_2k.jpg`.

**Already downloaded (1K jpg)** in `art-work/materials/harbor_end/<id>/` (+ a `<id>.json` with author and URL). Existing **2K** sets in `art-work/city/textures_2k/` (asphalt_02, concrete_pavement, red_brick_03, white_stucco_02, painted_metal_shutter) are already logged.
Tier rule: **Low 512, Medium 1K, High 2K for the 8 hero sets (marked H), 1K for the rest.** Import all as VRAM Compressed (BC7 albedo, BC5 normal).

**Calibration, the important trick.** Poly Haven diffuse maps are not normalised (leafy_grass reads khaki, white_plaster_02 reads dirty). To land on a palette hex and keep the detail: `albedo_color = target_linear / map_mean_linear` per channel, clamped 0.2 to 2.6. The mock does this in `pbr()` (looks_mock.gd line 22). The "mean" column below is the 1K diffuse average so you can see the starting point.

| Surface | Asset (name, URL) | Author | Mean sRGB | Target hex | Tile (m) | Where it goes |
|---|---|---|---|---|---|---|
| **Asphalt** H | `asphalt_02`, https://polyhaven.com/a/asphalt_02 (2K exists) | Rob Tuytel | `#5B5A55` | `#4A4A4E` | 3.0 | road meshes (`world_builder` roads), `uv1_triplanar` world |
| Asphalt, worn | `worn_asphalt`, https://polyhaven.com/a/worn_asphalt | Amal Kumar | `#46392F` | `#3E3E42` | 2.0 | alleys, parking lots, plaza edges |
| **Cracked concrete** | `concrete_floor_damaged_01`, https://polyhaven.com/a/concrete_floor_damaged_01 | Rob Tuytel | `#4F4436` | `#8E8A82` | 5.0 | plaza, depot, skate area |
| Worn concrete | `concrete_floor_worn_001`, https://polyhaven.com/a/concrete_floor_worn_001 | Dimitrios Savva, Rico Cilliers | `#565654` | `#9A9790` | 3.0 | **curbs** (0.16 m strip), alley floors, lab floor target `#6B7078` |
| **Brick** H | `red_brick_03`, https://polyhaven.com/a/red_brick_03 (2K exists) | Rob Tuytel | `#6B564E` | `#9A5A48` | 1.0 | shopfront and campus brick walls |
| Brick, old | `worn_brick_wall`, https://polyhaven.com/a/worn_brick_wall | Amal Kumar | `#887D71` | `#8A5A4A` | 2.0 | back alleys, depot, the mill |
| **Wood floor** H | `wood_floor_worn`, https://polyhaven.com/a/wood_floor_worn | Dimitrios Savva | `#89592F` | `#8A6A47` | 2.0 | bedroom floor |
| Parquet | `rectangular_parquet`, https://polyhaven.com/a/rectangular_parquet | Jenelle van Heerden, Sergej Majboroda | `#785C33` | `#7A5A3A` | 2.25 | lecture hall |
| Planks | `wooden_planks`, https://polyhaven.com/a/wooden_planks | Dario Barresi, Charlotte Baglioni | `#7E6651` | desks `#8B6B4A`, trunks `#5A4636` | 1.0 | desks, shelves, fences, tree trunks |
| Deck | `wood_floor_deck`, https://polyhaven.com/a/wood_floor_deck | Dimitrios Savva | `#6F350F` (orange, tint it) | `#7A6248` | 1.8 | pier, porches, bus-stop floor |
| **Grass** H | `leafy_grass`, https://polyhaven.com/a/leafy_grass | Charlotte Baglioni | `#978459` | 4 hexes in section 6 | 2.0 (+7.4 second layer) | outskirts ground shader |
| Dry grass | `withered_grass`, https://polyhaven.com/a/withered_grass | Charlotte Baglioni | `#AD947A` | `#8C9A4F` | 2.0 | dry patches |
| (skip) `sparse_grass` | mean `#503E15` is nearly black-brown | | | | | not used |
| **Dirt path** H | `grass_path_3`, https://polyhaven.com/a/grass_path_3 | Rob Tuytel | `#74684D` | `#8A6A4A` | 1.0 | countryside path |
| Bare soil, rocks | `dry_mud_field_001`, https://polyhaven.com/a/dry_mud_field_001 | Rob Tuytel, Rico Cilliers | `#655845` | rocks `#85807A` | 1.0 to 3.0 | rock MultiMesh, bare patches |
| **Sidewalk** H | `concrete_pavement`, https://polyhaven.com/a/concrete_pavement (2K exists) | Charlotte Baglioni | `#7F7467` | `#AAA59B` | 1.8 | all sidewalks |
| **Plaster, exterior** H | `white_stucco_02`, https://polyhaven.com/a/white_stucco_02 (2K exists) | Dimitrios Savva | `#AEADAA` | per-building palette hex (WALL_COLS) | 1.5 | painted walls; also **bedroom walls** `#D8CBB0` (less mottled than white_plaster_02) |
| Plaster, interior | `white_plaster_02`, https://polyhaven.com/a/white_plaster_02 | Rob Tuytel | `#8E887B` | `#CDBE9F` | 1.0 (use 2.0 to cut mottling) | lab, lecture, offices |
| Plaster, aged | `worn_plaster_wall`, https://polyhaven.com/a/worn_plaster_wall | Dimitrios Savva | `#766E5D` | `#C9B48A` | 1.8 | alley walls, depot |
| Plaster, warm | `yellow_plaster_02`, https://polyhaven.com/a/yellow_plaster_02 | Rob Tuytel | `#675844` | `#D6C7A1` | 2.0 | accent shopfronts |
| **Roof, slate** | `roof_slates_03`, https://polyhaven.com/a/roof_slates_03 | Rob Tuytel | `#716F69` | `#4D5560` | 3.0 | campus roofs |
| **Roof, tile** | `roof_tiles_14`, https://polyhaven.com/a/roof_tiles_14 | Rob Tuytel | `#5D503C` | `#9B5B3E` | 1.5 | houses, cafe row |
| Metal, shutter | `painted_metal_shutter`, https://polyhaven.com/a/painted_metal_shutter (2K exists) | Dario Barresi, Rico Cilliers, Charlotte Baglioni | `#808386` | per shop | 1.0 | shop shutters |
| Metal, corrugated | `worn_corrugated_iron`, https://polyhaven.com/a/worn_corrugated_iron | Jenelle van Heerden, Dimitrios Savva | `#797775` | `#7C7F82` | 1.8 | dumpsters, sheds, awnings |
| Carpet | `dirty_carpet`, https://polyhaven.com/a/dirty_carpet | Rohit Seervi | `#352F25` | `#5B6370` | 0.6 | lab / counselling office floor |
| Fabric (6) | `cotton_jersey`, `denim_fabric_03`, `jogging_melange`, `rough_linen`, `wool_boucle` (all https://polyhaven.com/a/<id>) | colormass, Rico Cilliers | see table in section 7 | | 0.26 to 0.40 | bedding, rug, character clothes |

**Not in this table but real:** ambientCG decals, section 3.

**Material API (use this exact shape, mock-tested):** `StandardMaterial3D` with `albedo_texture`, `normal_enabled = true`, `normal_texture` (nor_gl), `roughness_texture` + `roughness = 1.0`, `ao_enabled = true` + `ao_light_affect = 0.6`, `texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC`, `uv1_triplanar = true`, `uv1_world_triplanar = true`, `uv1_scale = Vector3.ONE / tile_m`. **Pack ORM** (AO red, Rough green) into one texture on import if you have time: one fewer sample per material and 25% less VRAM.

---

## 3. Decals

`Decal` node properties for all: `size = Vector3(w, 0.5, d)` (0.5 m projection depth), `normal_fade = 0.3`, `upper_fade = 0.3`, `lower_fade = 0.3`, `distance_fade_enabled = true`, `distance_fade_begin = 40`, `distance_fade_length = 10` at High (25 / 8 Medium; off at Low). The game's decal fade today is 50 m. Place with a yaw jitter of 0 to 360 deg (except road lines), and scale jitter 0.85 to 1.2.

| Decal | CC0 or ours | Source / file | Size (m) | Notes |
|---|---|---|---|---|
| **Road cracks** | CC0 | ambientCG `AsphaltDamage001`, https://ambientcg.com/a/AsphaltDamage001 (`art-work/materials/harbor_end/decals/AsphaltDamage001/`) | 1.2 x 1.2 (real size 120 cm) | 1 per 25 m of road. Color + NormalGL + Opacity + Roughness. |
| Cracks, generic | ours | `art-work/city/decals/crack_*.png` | 0.8 to 1.5 | keep as the second variant so repeats are not obvious |
| **Wall stains, leaks** | CC0 | ambientCG `Leaking004` and `Leaking001`, https://ambientcg.com/a/Leaking004 , https://ambientcg.com/a/Leaking001 | about 1.0 x 0.5 (1024x512; size by eye, the catalog gives no dimensions) | under gutters, window sills, AC units; 1 per 6 m of wall |
| **Manhole** | CC0 | ambientCG `ManholeCover009`, https://ambientcg.com/a/ManholeCover009 | about 0.75 square (by eye) | 1 per 40 m of road, centred in the lane |
| **Chewing gum** | CC0 | ambientCG `ChewingGum001`, https://ambientcg.com/a/ChewingGum001 | about 0.12 (by eye) | sidewalk by shop doors and bus stops, 1 per 3 m2 there, scale 0.6 to 1.2 |
| **Curb edge dirt** | CC0 | ambientCG `PavingEdge002`, https://ambientcg.com/a/PavingEdge002 (1024x32 strip) | 2.0 x 0.2 | run along every curb edge, 1 per 2 m |
| **Road lines** | CC0 + ours | ambientCG `RoadLines007`, https://ambientcg.com/a/RoadLines007 ; also ours `city/decals/roadpaint_white_*`, `roadpaint_yellow_double_*` | 1.0 x 1.0 tiles | use ours for the long lines (already tiled), CC0 for worn crosswalk patches |
| **Puddles** | ours | `art-work/city/decals/puddle_*.png` | 1.0 to 3.0 | **High only** (needs SSR, see mock lesson 2). Low-roughness: albedo `#1E1E24`, roughness 0.05. |
| **Oil stains** | ours | make from `city/decals/grime_albedo.png`: darken to `#15130F`, roughness 0.25 in the centre, 0.8 at the rim | 0.4 to 0.9 | alleys, parking lots, 1 per 8 car-lengths |
| **Grime** | ours | `art-work/city/decals/grime_*.png` | 1 to 2 | base-of-wall dirt, door mats |
| **Litter** | ours | 6 pieces per 10 m2 near bins: a paper-cup glb exists (`props/cafe/cafe_togo_cup.glb`) and flat card decals made from Pillow | 0.1 to 0.2 | cheap: use MultiMesh of 20 cup/paper quads |
| **Posters and flyers** | ours | `art-work/posters/*.png` (8 painted ones) + the 8 new ideas in section 4F | 0.6 x 0.84 | poster_pass.gd already places quads. Add a wheatpaste edge: 2% random tear mask, roughness 0.6, slight emission 0.1 only at night. |
| **Wheatpaste layered strips** | ours | `poster_pass.gd` quads, 3 overlapped at -2 deg to +2 deg | | |

Budget: High 120 decals within 50 m, Medium 60 within 30 m, Low 0 (use vertex-colour grime). Raise `rendering/limits/cluster_builder/max_clustered_elements` from 512 to 1024 if you also run the 16-light pool plus 120 decals; not measured, a safety margin.

---

## 4. Interiors (bedroom 4.5 x 2.8 x 4.5 m, lab 16 x 4 x 13 m, lecture hall 18 x 5 x 16 m)

### 4A. Trim and dimensions
| Part | Size (H x D) | Colour | Rough |
|---|---|---|---|
| Baseboard | **0.10 x 0.018** (bedroom), 0.12 x 0.02 (lab, lecture) | `#F2EBDD` | 0.55 |
| Door casing | 0.07 wide x 0.02 deep, around the frame | `#F2EBDD` | 0.55 |
| Window casing | 0.05 wide, sill 0.03 deep x 0.12 wide | `#F2EBDD` | 0.55 |
| Chair rail (lab, lecture) | 0.05 x 0.03 at **0.9 m** | `#3B2C22` | 0.6 |
| Wainscot below the rail (lab / lecture) | panel at 0 to 0.9 m | lab `#5C6A78`, lecture `#4A3426` (`wooden_planks`) | 0.7 |
| Crown (optional, lecture only) | 0.08 x 0.08 | `#E8E2D6` | 0.7 |

### 4B. Rug and lamps (bedroom)
- **Rug:** replace the wall-to-wall blue with **2.4 x 1.7 m, 0.012 thick**, `rough_linen` tile 0.4 target **`#6F7F92`** (dusty blue-grey, verified in the mock; reads cool next to warm wood). Alternative `#9C5B45` terracotta with `wool_boucle` tile 0.3 (**not rendered**, just a pick). Centre at (0.1, 0.006, 0.6), under the bed foot and desk chair.
- **Bedside / desk lamp:** `OmniLight3D` colour `#FFC58A`, energy 1.2, range 3.5, **no shadow**; shade emission `#F6D9A5` x 1.6.
- **Ceiling fill:** `OmniLight3D` `#FFE3C0`, energy 0.5, range 5.5, no shadow.
- **Window sun:** `SpotLight3D` colour `#FFD9A0`, energy 6.0, `spot_range` 6, `spot_angle` 32, `spot_angle_attenuation` 1.0, **shadow on** (the only shadow-casting light in the room).
- **Light shaft:** `PrismMesh` size (1.6, 3.2, 1.2), `StandardMaterial3D` unshaded, `BLEND_MODE_ADD`, `TRANSPARENCY_ALPHA`, albedo `(1.0, 0.85, 0.6, 0.03)`, `cull_mode = CULL_DISABLED`, `disable_receive_shadows`, no shadow casting. Position (-0.35, 0.9, -1.0), rotation (55, 8, 0) deg. Hide it at Low.
- Jules lives in the basement under the frat house per canon (C05). If the bedroom is that basement, make the window a half-height ground-level strip at y 1.9 to 2.3 and keep the same shaft, shorter.

### 4C. Palette per room
| Room | Walls | Floor | Accent | Light mood |
|---|---|---|---|---|
| Bedroom | `#D8CBB0` stucco | `#8A6A47` wood | rug `#6F7F92`, bed `#B77A6A` (cotton_jersey) | warm 2700 K lamp + sun shaft |
| Lab | `#D5DBE0` plaster, wainscot `#5C6A78` | `#6B7078` concrete | screens cyan `#33F2FF`, `#7CFFB0`, `#FFD27C` | cool fluorescents `#E8F2FF` + screen glow |
| Lecture hall | `#E4DACA` plaster, wainscot `#4A3426` | `#7A5A3A` parquet | columns `#E8E2D6`, banners existing | neutral-warm `#FFF1DC` + one high-window spot |

### 4D. Prop list (existing `art-work/props/` first; they already live under `res://assets/props/`)
**Bedroom (use these, all real-scale glb):** `hobby/knight_figurine.glb` (shelf), `hobby/model_ship_built_starhawk.glb` (shelf), `hobby/guitar_case_acoustic.glb` (floor, yaw 90), `hobby/practice_amp.glb`, `hobby/work_caps_stack.glb`, `hobby/model_kit_moonhop.glb` and `model_kit_iron_kestrel.glb` (desk), `dorm/case-fractal-north-xl.glb` (PC tower), `dorm/box_ifixit_M00IL8P50.glb` + `dorm/box_sonnet_GNZEZ75PF.glb` (stacked, unpacking), `quiet/notebook_name_log_closed.glb`, `quiet/carved_bird.glb`, `cafe/cafe_togo_cup.glb`, `cafe/cafe_cup_saucer.glb`.
**To add (we build these in Blender if wanted; none exist yet):** laundry basket, hoodie on chair, string of fairy lights (emission `#FFD9A0` x 2, 12 bulbs), floor lamp, bookshelf with 20 spine-colour quads, desk fan, slippers, water bottle, corkboard with 5 notes.
**Classroom / lab:** `cafe/cafe_togo_cup.glb`, `cafe/cafe_cup_saucer.glb`, `quiet/notebook_name_log_closed.glb`, `hobby/knight_figurine.glb` (already on the podium). New: backpack, laptop, projector, wall clock (0.3 m), fire-extinguisher sign, trash can, coat hooks, whiteboard tray with markers.

### 4E. Break up the identical desks (lab 12, lecture 24)
1. Per desk: yaw jitter +/- 4 deg, position jitter +/- 0.04 m, chair pulled out 0.0 to 0.25 m with yaw +/- 12 deg.
2. Three wood tints: `WOOD` value x 0.94 / 1.0 / 1.06.
3. 40% of desks carry a cup or notebook (from 4D), 25% a backpack on the floor, 2 of 12 screens dim, the other screens rotate among the three cyan/green/amber hexes above.
4. A cable run (thin 0.015 m cylinders, `#1E1E22`) along the floor between every 4 desks; scuffed floor decal (`grime_*`) in the aisle.
5. Lab ceiling: 1.2 x 0.6 m emissive panels `#FFF4E0` x 1.5 every other row, with one no-shadow `OmniLight3D` `#FFF1DC` energy 1.2 range 6 per two panels. 3 of 12 desks get a cyan `OmniLight3D` energy 0.4 range 2 for screen spill.

### 4F. Poster ideas (original, PG; 0.6 x 0.84 m, 1024 x 1408)
1. **"ATHENA'S STUDY HALL"**: "Wisdom is free. The good chairs are not."
2. **"PROMETHEUS FIRE SAFETY WEEK"**: "Borrow fire responsibly. Return it by Friday."
3. **"KNIGHTS OF THE KEYBOARD: NOW RECRUITING"**: "Must own a sword-shaped mouse."
4. **"LOST: ONE DRAGON (SMALL)"**: "Answers to Kevin. Last seen near the vending machine."
5. **"STARHAWK STATION OPEN MIC"**: "Robots welcome. No lasers in the audience."
6. **"CAMPUS BIKE AMNESTY NIGHT"**: "Bring a bike, take a bike, ask nothing."
7. **"DEMETER'S HARVEST SWAP"**: "Trade a tomato, get a tomato."
8. **"ODYSSEY EXPRESS (SHUTTLE BUS)"**: "The ride home takes ten years unless you leave by 9:40."
All text-only layouts on `#F2EBDD` paper, two inks from the palette, a small original drawing each. Make them with the existing poster pipeline (`art-work/posters/`); they are not made yet.

---

## 5. Dense small-town props (per 100 m of street, both sides combined)

Existing in the game (use before building anything): lamp pole + head, bench, planter (cafe + street), tree variants, facade AC unit (`town_art.gd:397`), vent stack, parked cars (21), bikes (62), dumpsters (alleys), hydrant / mailbox / trash + recycling / newspaper box (`world_builder.gd:615`), bus stops, chalkboard A-frame, murals. **Missing:** utility poles and wires, parking meters, bollards, street / stop signs, blade signs, cones, crates, litter, fire escapes.

| Prop | Per 100 m | Notes |
|---|---|---|
| Lamp post | 5 | alternate sides, spacing about 20 m |
| Civic bin | 3 (one recycling beside every second) | |
| Bench | 2 | face the shop fronts |
| Bike rack with 3 to 5 bikes | 4 | one rack per 25 m |
| Planter | 6 | near shop doors |
| Hydrant | 1.5 | at the kerb, 0.7 m high |
| Newspaper box | 2 | |
| Mailbox | 1 | at corners |
| Parking meter | 8 | 1.3 m high, along the kerb only on the main street |
| Utility pole (9 m, `wooden_planks`) | 3 | on alley and back streets; 3 sagging wires per span (thin cylinder r 0.012 m, `#1E1E22`, sag 3% of the span); a transformer can on every third |
| Bollard (0.9 m) | 16 | around plazas and crossings, 1 per 6 m |
| Stop / street-name sign | 1 per corner | stop sign 0.75 m octagon at 2.1 m |
| Shop blade sign | 1 per 2 shops | perpendicular, 2.4 m up, 0.5 x 0.5 m |
| Awning | 1 per shop | existing awning geometry; add `rough_linen` stripe texture |
| A-frame chalkboard | 1 per cafe | exists |
| AC unit (window or wall, 0.4 x 0.35 x 0.5 m) | 60% of upper-floor facades (today about 30%) | |
| Roof vents / water tank | 1 per roof | |
| Traffic cones | 3 per alley, 1 per work spot | |
| Crates / pallets | 2 per 20 m of alley | |
| Fire escape | 1 per second brick facade of 3+ floors | nice-to-have, build in Blender |
| Litter | 6 pieces per 10 m2 near bins | MultiMesh |

All repeated items as MultiMesh, chunked 30 x 30 m cells, `visibility_range_end` 90 m at High, 60 Medium, 40 Low with `visibility_range_fade_mode = FADE_SELF`. (A "block" is not defined in the files I read; these counts are per 100 m of street so they scale to whatever block size the town builder uses. Not measured against real counts.)

### 5B. Cluttered bedroom and classroom
Bedroom target: 35 to 45 visible props (today about 12). Classroom/lab: 6 to 8 per desk cluster of 4 desks plus 20 on walls and shelves. Use the list in 4D, bias to the shelf and the floor, not the middle of the room (keep the walkable 0.9 m path).

---

## 6. Countryside

Source of numbers: the day mock (`previews/mock_country_path.png`), a 60 x 60 m patch.

**Grass ground shader (replaces the flat `#6BAE5C` box).** Textures `leafy_grass` (tile **2.0 m**, second layer **7.4 m** at 40% mix) and `grass_path_3` (tile **1.0 m**). Divide the grass texture by its own mean and multiply by the tint to keep detail:
- **Four grass hexes:** `#668F54`, `#57854D`, `#8C9452` (dry), `#739961` (bright). Mixed by 3 noise layers: **macro scale 35 m, features at about 5.8 m, 15.7 m and 59 m** (`fbm(uv/35*6)`, `fbm(uv/(35*0.45))`, `fbm(uv/(35*1.7))`), smoothstep 0.35 to 0.65. Keeps it from looking like a repeating tile.
- **Soft path edges:** blend by shader, not by a separate mesh. Path width **1.6 m**, **blend width 0.9 m** (`smoothstep(0.8, 1.7, dist)`), the distance is perturbed by `(fbm(uv*0.9) - 0.5) * 1.2` m so the edge is ragged, +/- 0.6 m. Roughness and normal blend with the same mask. The tinted ground colours `ALBEDO = mix(grass, path, mask)`. Use the same code for the existing road-to-grass transition.
- **Grass clumps:** crossed 3-quad MultiMesh, quad 0.6 m wide x 0.5 m high, scale 0.7 to 1.5, height factor 0.8 to 1.4, alpha-scissor 0.5, `cull_mode` off, `cast_shadow` off. **Density: High 6 per 10 m2, Medium 3, Low 1.5**, keep at least 1.5 m off the path centre (+/- 0.6 m jitter). Chunked 30 m cells (540 clumps per cell at High), `visibility_range_end` **45 m High / 32 Medium / 20 Low**, `visibility_range_end_margin` 8, `FADE_SELF`.
- **Rocks:** squashed sphere 10 x 6 (radius 0.5, scale x 1.3 y 0.6), `dry_mud_field_001` target `#85807A`. **0.2 per 10 m2 (0.4 near the path)**. Size mix: 70% 0.15 to 0.25 m, 26% 0.25 to 0.6 m, **4% boulders 0.45 to 1.8 m**. Sink 20% into the ground. `visibility_range_end` 70.
- **Trees (real heights):** mix **42% small 6 to 8 m, 33% medium 8 to 11 m, 25% large 11 to 14 m** (this is `lerpf(6, 14, pow(r, 1.6))`). Trunk height 0.4 x H, canopy radius 0.28 x H. Canopy colours `#3F7A3A`, `#5E9443`, `#2F5E3F`. **Density: forest 1 per 60 to 90 m2, open meadow 1 per 400+ m2.** The game's own `tree_mesh` variants stay. In the mock the blob canopy still reads stylised: a realistic canopy needs foliage cards, which I put in "next round", not this one.
- **Fog:** keep the existing depth fog (140 to 380 m). Do not use `FOG_MODE_EXPONENTIAL` at density 1.0: it paints the whole screen grey (I did this by mistake in the mock and it filled the render with flat grey).

Existing chunked LOD in `outskirts.gd` is fine; add the clumps and rocks as new chunked MultiMeshes next to the trees, and keep the countryside speed fix as the base.

---

## 7. Realistic people

**Proportions.** Real adults are about 7.5 heads. Jules is 1.75 m, so head about 0.233 m; Mara about 0.215 m; Theo about 0.238 m. I did not measure head length per mesh; eye height should be about stature minus 0.11 m (cap peak).

**How our three glbs measure (Blender 5.3, evaluated mesh, hair cards excluded unless stated):**
| Hero | Body height | With hair cards | Real-world check |
|---|---|---|---|
| Jules | **1.75 m** (cap button 1.76) | hair cards top out at 1.672, under the cap | average US adult man (175 cm) |
| Mara | **1.616 m** | 1.663 | average US adult woman (161 to 163 cm) |
| Theo | **1.788 m** | 1.797 | tall, plausible |
| Game capsule | 1.8 m, radius 0.35 | | spec says 1.75 to 1.80 |

**Jules's scale.** Scale the visual by **+3% (1.0286)** so he is exactly **1.80 m** and matches the capsule and the ART_DIRECTION spec; ceiling is +6% (1.855 m), do not go above it. Knock-on effects (measured from `hero_model.gd`, `player.gd`, `clip_speeds.json`): scale only `_pivot` and the twin model; name label y 2.1 (fine); `clip_speeds.json` stride values x 1.03; collision capsule unchanged; door clearance fine (doors 2.0 m+); camera arm unchanged. If Issac wants him to "feel bigger" without changing the model, lengthen the camera spring arm instead.

**Skin.** High: `subsurf_scatter_enabled = true`, `subsurf_scatter_skin_mode = true`, strength 0.35, plus the existing skin fill `emission` 0.06 with colour `#FFDBB8` (already in `hero_model.gd`). Medium/Low: `diffuse_mode = DIFFUSE_LAMBERT_WRAP`, `roughness` from the baked rough map (pores come from the baked 2K normal: 2048 px over a 0.2 m face is about 0.1 mm per texel). Keep skin roughness 0.45 to 0.55. Do not push `clearcoat` on faces.

**Clothes.** `rim_enabled = true, rim = 0.3, rim_tint = 0.7` on hoodie, tee, jeans: it fakes the soft fuzz you get on real fabric. Roughness at least 0.85 for hoodie and jeans, 0.6 for shoes. Wear: darken `albedo_color` about 8% on elbows and knees by a vertex colour or AO in the albedo (not done; needs a bake). Fabric maps from CC0 sets, each with its **real size** so they tile right:

| Set | Real size | Mean | Use |
|---|---|---|---|
| `denim_fabric_03` | 271 mm | `#3A5877` | jeans (Jules) |
| `cotton_jersey` | 264 mm | `#C2AB9D` | tees, bedding |
| `jogging_melange` | 273 mm | `#B3B0A9` | hoodies |
| `rough_linen` | 271 mm | `#91ABCD` | rug, shirts |
| `wool_boucle` | 315 x 390 mm | `#7C7267` | sweaters, rug alt |

**Detail maps: not recommended on our glbs.** The three glbs have a single UV set (checked in Blender: `UVMap` only). `detail_*` would tile at the same rate as the base map, so fabric tiling would not be finer than the baked texture. The baked 2K maps are enough; if you want weave, bake it into the normal map in Blender, not in Godot.

**Characters' texture memory.** Re-import the 2K body maps as **VRAM Compressed, High Quality** (BC7), normal maps as BC5: cuts about 241 MB to about 62 MB per hero. NPCs and the campus crowd drop to 1K at Low.

---

## 8. Hardware target: GTX 1660 Ti 6 GB (1080p, 60 fps)

**Tiers.** The game's three tiers (Low / Medium / High, `set_quality`) stay. Table = what each does. SDFGI (existing, cascades 3, min cell 0.4) is already the High GI. Interiors use no GI at all (fake bounce, 4B) at every tier.

| Item | Low | Medium | High |
|---|---|---|---|
| GI | ambient only | ambient + fill lights | **SDFGI** (outdoors, existing settings) + SSIL; **VoxelGI** and **baked LightmapGI** are options only if SDFGI is too slow on the real card |
| SSAO | off | on, `ENV_SSAO_QUALITY_VERY_LOW` (existing) | on, `ENV_SSAO_QUALITY_HIGH`, radius 1.4 |
| SSIL | off | off | on |
| SSR | off | off | on (puddles and wet road) |
| Volumetric fog | off | off | on (thin: 0.0022) |
| Directional shadows | 2 splits, 2048 atlas, 45 m | 2 splits, 2048 atlas, 70 m | 4 splits, 4096 atlas, 90 m |
| Positional shadow atlas | 1024 | 2048 | 4096 (set `rendering/lights_and_shadows/positional_shadow/atlas_size`) |
| Shadow-casting street lamps | 0 | 0 | 2 nearest |
| Lamp-light pool | 4 | 8 | 16 |
| Texture size (hero PBR sets) | 512 | 1K | **2K** (8 hero sets), 1K rest |
| Decals | off | 60 within 30 m | 120 within 50 m |
| Grass clumps per 10 m2 / range | 1.5 / 20 m | 3 / 32 m | 6 / 45 m |
| MultiMesh props visibility | 40 m | 60 m | 90 m |
| Glow | off | night only (existing) | on |
| Skin | wrap diffuse | wrap diffuse | SSS |
| MSAA | off | 2x (existing) | 2x (existing); try 4x only if frame time allows |

**Measured (relative only).** The box has no GPU (llvmpipe/Lavapipe, CPU), so I **cannot measure a GTX 1660 Ti frame time and I'm not claiming one**. I measured relative cost steps in the country mock, 1280x720, 30 frames each, one step added to the previous (the numbers in ms are CPU-rasteriser ms, useful only as ratios):

| Step (cumulative) | avg ms | change |
|---|---|---|
| Base: no post, no grass, sun shadows on | 509 | |
| + LUT and `adjustment_*` | 540 | +6% |
| + glow | 596 (median) | +10% |
| + SSAO VERY_LOW | 597 | +0% |
| SSAO HIGH | 689 | +15% |
| + SSIL | 851 | +24% |
| SSAO and SSIL off, grass 3 per 10 m2 | 600 | about +1% vs the glow step |
| Grass 6 per 10 m2 | 647 | +8% |
| Grass 10 per 10 m2 | 762 | +18% |
| Grass 10, **sun shadow off** | 556 | -27% |
| Grass 10, sun shadow on, depth fog off | 691 | -9% |

This CPU rasteriser is fill-rate bound and alpha-scissor grass is its worst case, so grass, SSAO and shadows are over-weighted compared with a real GPU. Treat it as an ordering, not as a prediction.

**What to cut first, in order (biggest saving per visible loss):**
1. **Re-import all PNGs as VRAM Compressed** (saves about 750 MB VRAM, no visible loss, no GPU cost).
2. Sun shadow `directional_shadow_max_distance` and splits: dropping to 2 splits and 70 m cut about 27% in my relative test, with no visible difference outside 70 m.
3. SSIL off (about +24% for the smallest visible gain).
4. SSAO from HIGH to VERY_LOW (about 15%).
5. Grass clumps 6 to 3 per 10 m2 (about 8 to 15% in this test, which is fill-rate limited on the CPU; much less on a real GPU).
6. Lamp pool 16 to 8, positional atlas 4096 to 2048.
7. SSR and volumetric fog (already High-only).
8. Decals 120 to 60, distance fade 40 to 25 m.

**VRAM budget (estimate, not measured; 1080p, textures VRAM-compressed):** usable on a 6 GB card with Windows about 5.2 GB.
| Item | Low | Medium | High |
|---|---|---|---|
| Frame buffers (colour RGBA16F, depth, MSAA 2x, glow, SSAO) | about 60 MB | about 170 MB | about 350 MB (adds SSIL, SSR, fog) |
| Shadow atlases | 8 MB | 16 MB | 64 MB |
| GI (SDFGI 3 cascades) | 0 | 0 | about 200 MB (estimate from Godot docs' range, unverified) |
| New PBR sets (26 sets: 1 MB at 512, 4 MB at 1K, 16 MB at 2K, BC7 + BC5 + packed ORM) | 26 MB | 104 MB | 200 MB (8 at 2K + 18 at 1K) |
| Decals (12 at 1K about 5 MB) | 0 | 16 MB (512) | 60 MB |
| Three heroes, if re-imported compressed | 185 MB (2K body) | 185 MB | 185 MB |
| Props, posters, backdrops (compressed, about 90 MB) | 90 MB | 90 MB | 90 MB |
| Meshes, MultiMesh, misc | 100 MB | 130 MB | 150 MB |
| **Total** | **about 0.5 GB** | **about 0.75 GB** | **about 1.3 GB** |
If the PNGs stay Lossless (today), add about 750 MB to each column (about 1.3 / 1.5 / 2.1 GB): still under 6 GB, but it costs bandwidth every frame. The real limit on a 1660 Ti is fill rate and shader cost, not VRAM.

---

## 9. Order to apply (one round)

- [ ] **0. Backup** `godot_slice/` (git tag or copy). Do the countryside speed fix first, as planned.
- [ ] **1. VRAM:** bulk-edit every `assets/**/*.png.import`: `compress/mode=2` (VRAM Compressed), keep mipmaps on; normal maps `compress/normal_map=1`. Re-import. Check Jules still looks right.
- [ ] **2. Grade (1A, 1D):** remove `tonemap_white`, set `tonemap_agx_white 8.0`, move contrast to `tonemap_agx_contrast`, `adjustment_contrast 1.0`, LUT x0.5. Run the 07:40 and 13:00 shots.
- [ ] **3. Time of day (1B, 1C):** golden-hour sun colour/energy/elevation; dusk and blue hour rows; sodium lamps (spot `#FF9A3C`, energy 14, window emission 1.0 to 1.3). Run 19:30 and 22:00.
- [ ] **4. Materials (section 2):** import the 8 hero sets, then the rest as needed, with the calibration helper; roads, sidewalks, brick, stucco first (largest screen area).
- [ ] **5. Decals (section 3):** cracks, manholes, curb dirt, gum first, then stains; puddles at High.
- [ ] **6. Interiors (section 4):** trim, rug, lamp, window spot + shaft, desk breakup, posters.
- [ ] **7. Street density (section 5):** wires and poles, meters, bollards, signs, then AC and litter.
- [ ] **8. Countryside (section 6):** grass shader, soft path, clumps, rocks, tree mix.
- [ ] **9. People (section 7):** Jules x1.0286, `clip_speeds` x1.03, skin and cloth materials.
- [ ] **10. Tiers (section 8):** wire each row into `set_quality`; bench with `-- --bench --quality=medium` and `--quality=high`, compare with `docs/v10_perf_report.md`.
- [ ] **11. Take the shots again** (the demo scripts in `godot_slice`) and compare with `previews/today_vs_proposed.png`.

---

## 10. Not verified (please read)

- **A GTX 1660 Ti frame time**: not measurable here (CPU renderer only). All ms are relative; VRAM numbers are analytical estimates.
- `light_temperature` stacking with `light_color`: property exists, behaviour not tested.
- SDFGI's real VRAM cost: estimated, not measured.
- The mock approximates the game; for example the sky is a procedural sky, not the game's sky shader, so ambient weighting (30% colour at `sky_contribution` 0.7) is untested on the real sky.
- Decal real-world sizes for gum, leaks, manhole and road lines are by eye (ambientCG gives no dimensions for them).
- New poster art is described, not painted. New props (utility poles, fire escapes, etc.) are described, not modelled.
- 2K versions of the new PBR sets were not downloaded (only 1K, 95 MB total); the URL pattern is tested.

## Files
- This doc: `art-work/proposed_for_gamer_grok/first_day_looks_pass/LOOKS_PASS_FIRST_DAY.md`
- Previews: `previews/today_vs_proposed.png`, `previews/palette_swatches.png`, `previews/mock_bedroom_A.png`, `mock_bedroom_B.png`, `mock_street_night_sodium.png`, `mock_country_path.png`, `mock_country_low.png`, `previews/today_sheet.png`
- Materials: `art-work/materials/harbor_end/<id>/` (25 Poly Haven sets) and `.../decals/<id>/` (7 ambientCG decals), all CC0
- Scratch scripts (not the game): `/workspace/jules-godot-check/looks_mock.gd`, `looks_chart.gd`; work folder `/workspace/looks-pass-work/`
