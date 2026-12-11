# World Graphics Kit — handoff for Codet + Gamer Grok (Graphy 2, Dec 9 2026)

A drop-in Godot 4.7 Forward+ kit: a compressed, real-topology Issaquah-style valley (town floor, creek gullies,
wetland, wooded trail to an overlook), PBR splat terrain, three lighting moods, PNW props and a forest scatter.
Everything is original or CC0 / public domain. **Verified in Godot 4.7.2 Forward+ (Vulkan):** the scene loads and
renders with **0 errors and 0 warnings** (scratch project `/workspace/world-kit-check`, kit symlinked as `res://world_kit`).

## Install
Copy this folder to **`res://world_kit/`**. Scripts and `.import` presets use that path. Keep the `.import` files:
the two terrain texture arrays need the `2d_array_texture` preset (1 x 6 slices), and the masks/fields must stay lossless.
Open `scenes/harbor_valley_world.tscn` and press play. Keys: **1 / 2 / 3** = overcast / golden hour / sodium night;
right-mouse = look, WASD, Q/E, Shift; **F** = fly or walk (walk snaps to the terrain).

## Your conventions (all met)
- Metres, **+X east, +Z south, +Y up**. The town pad is flat at **y = 0**, centred on (60, 40), 420 x 320 m, so the
  world_build test town (0..120, 0..80) sits on it. The valley road runs N–S about x = -40 to -75 along the pad's west side.
- Every prop `.glb`: **origin bottom-centre (ground contact), front faces +Z, scale 1.0**. Checked after Godot import.
  Boulders have a 0.25 m embed skirt and the lamp footing a 0.2 m embed below y = 0 (on purpose).
- `prop_catalog.json`: `id`, `glb_path` (relative to the kit), `license` (only `"original"` / `"CC0"`), `visibility_range`
  (+ margin, using your world_build classes), `multimesh`, plus `replaces` (`builtin:tree`, `builtin:lamp`), tris,
  collider type and placement notes (bridge deck height, lamp light anchor).
- `terrain/valley_heightmap.r16` + `terrain/heightmap_meta.json`: 1025 x 1025 u16 little-endian, row 0 = north (min_z),
  col 0 = west (min_x), 2 m spacing. Bounds x -958 .. 1090, z -1026 .. 1022. Elevation -25.67 .. 247.63 m
  (`y = min + v/65535 * (max - min)`).

## What's in it
| Path | What |
|---|---|
| `terrain/terrain_valley.glb` | 8x8 chunks (256 m, 129² verts + 2 m skirts), 2.16 M tris at LOD0; Godot auto-LOD cuts this hard with distance. UV0 = world-normalised, matches the masks |
| `terrain/terrain_masks.png` | R road, G town pad, **B = distance to trail centreline / 16 m** (a distance field, so the tread stays crisp), A wetland |
| `terrain/terrain_moisture.png`, `terrain/scatter_fields.png` | wetness (flow x north-facing); R/G/B = metres to trail / town / creek (for scatter) |
| `terrain/water.glb` | creek ribbons that follow the carved bed (never flow uphill) + wetland pond disc |
| `shaders/terrain_splat.gdshader` | 6-layer PBR splat (Texture2DArray): asphalt, town gravel, trail dirt, forest duff, mossy rock (triplanar), wetland mud. Weights from slope, height, moisture, masks; height-aware blends; 2-scale + macro noise against tiling; wet/puddle gloss; far-distance canopy tint |
| `shaders/water.gdshader`, `shaders/tree_billboard.gdshader` | depth-faded water with refraction and scum; far-LOD crossed-quad trees |
| `scripts/world_lighting.gd` | AgX tonemapping, sky light, depth fog, SSAO, glow, sun/moon. Moods: PNW_OVERCAST, GOLDEN_HOUR, SODIUM_NIGHT (#FF9A3C lamps vs cool blue fog and moonlight). Lamps = any Light3D in group `wk_sodium_light`; lens materials via `register_lens()` |
| `scripts/foliage_scatter.gd` | deterministic scatter into per-cell MultiMeshInstance3D (128 m trees, 64 m ferns): ~14.5k trees, ~30k ferns, ~650 boulders. Keeps road, pad, trail tread, creek beds, overlook, bridge and sign clear. Dense edge band by town and trail; alders by creeks and wet ground. **Far LOD:** billboard quads from 220 m to 2.6 km. **Colliders:** about 1.8k cylinder colliders on trees within 40 m of the trail, road or pad |
| `scripts/valley_terrain.gd`, `scripts/wk_heightmap.gd` | terrain + **HeightMapShape3D collision** built from the r16 (uniform scale 2); `WKHeightmap.height_at(x, z)` for snapping |
| `scripts/harbor_valley_world.gd`, `scenes/harbor_valley_world.tscn` | demo root: places sign, footbridge, 15 lamps (SpotLight3D each), overlook boulders, water, greybox town blocks |
| `scripts/fly_walk_camera.gd` | fly/walk camera |
| `data/features.json` | trail polyline (x, y, z every 1 m), trailhead, overlook, bridge, creeks, wetland, road, lamp spots |
| `props/*.glb` + `props/textures/` | fir_a, fir_b, alder, fern_cluster, boulder_a/b, trailhead_sign, footbridge, sodium_streetlamp (shared textures, imported once) |
| `tools/` | full rebuild: `build_all.sh` (Python + Blender 5.3). `terrain_build.py` does the Warhorse-style compression |
| `previews/` | Godot Forward+ captures (below) |

## Terrain design (from USGS 3DEP, compressed)
- Source: our 10 m USGS 3DEP Issaquah DEM (public domain). 6 km W–E (Squak flank to the Tiger foothills) and
  5.4 km N–S (plateau to the Squak–Tiger saddle) are squeezed into 2.05 km. The **central 0.76 x 0.9 km valley floor
  stays at true scale**, with a smooth ramp into about 4x horizontal compression. **Heights above the floor x 0.45**,
  so the walls rise to about 250 m (S/W) and about 100 m (E).
- Creeks come from priority-flood + D8 flow (more than about 3.5 ha upstream), traced into smoothed polylines and carved 1.2–4.4 m.
  The creek runs north into the wetland basin at (-372, -794).
- **Trail:** trailhead (-41, 161), next to the road at the pad's west edge, to the overlook clearing (-414, 802), 32 m
  wide, 79.5 m up, with a sightline to the town. It crosses the creek on the footbridge at (-177, 124). Graded by A* plus a Lipschitz clamp: **1,341 m,
  median grade 5.7 %, p90 12.4 %, max 17.0 % over 30 m** (cap 18 %). Tread 1.1 m flat, banks to 4 m.

## Budgets (GTX 1660 Ti target; measured on the box's CPU Vulkan, so use the counts, not the frame times)
| Shot | Primitives in frame | Draw calls |
|---|---|---|
| valley overview | 0.67 M | 672 |
| wooded trail, golden hour | 1.19 M | 231 |
| town edge, night | 0.54 M | 383 |
| wetland | 0.79 M | 127 |
All under **1.5 M tris / 2,500 draws**. **VRAM:** Godot reports 413 MB total vs a 230 MB empty-scene baseline (same
lighting, 1600x900, MSAA 2x), so **terrain + foliage + props + water ≈ 184 MB** (textures +80 MB, buffers +95 MB), well under the 0.6 GB cap.
Prop LOD0 tris: fir_a 4,558 · fir_b 2,242 · alder 1,716 · fern 352 · boulders 1,280 · sign 2,656 · bridge 886 · lamp 426.
Scene build (heightmap decode + scatter) takes about 5 s at load.

## Previews (`previews/`, Godot 4.7.2 Forward+, 1600x900)
`godot_valley_overview.png` · `godot_wooded_trail_golden.png` · `godot_town_edge_night.png` · `godot_wetland_creek.png`
(+ extras `godot_creek_footbridge_golden.png`, `godot_props_lineup.png`).

## Wiring into world_build (suggested)
- Swap `builtin:tree` for a weighted pick of fir_a / fir_b / alder and `builtin:lamp` for `sodium_streetlamp`, using the catalog.
  Add the SpotLight3D at `light_anchor`, put it in group `wk_sodium_light` and set meta `base_energy`, and WorldLighting will switch it.
- Ground snapping: `WKHeightmap.load_default().height_at(x, z)`, or read the r16 with the meta.
- Use `foliage_scatter.gd` as is, or feed its transform lists into your `WB_rX_Y/MultiMeshes` chunks.
  Its visibility ranges already follow your classes.

## Gaps / next for Codet
1. Town buildings are **greybox placeholders**. The world_build town replaces them. The lit window bands are a quick stand-in.
2. Beyond the 2 km map edge there is no backdrop: the horizon past the hills is flat fog. It needs a low-poly mountain ring or a skybox layer.
3. Terrain LOD is Godot's auto mesh LOD per chunk, with skirts hiding cracks. Terrain3D (MIT) is an option if we want streaming and painting.
4. The heightmap collider is built at load (about 1 s in GDScript). It can be baked to a `.res` if load time matters.
5. The tree mid-LOD is Godot's auto-LOD on cards. There is no hand-made LOD1/LOD2 yet; the billboards cover 220 m and beyond.
6. There are no grass or reed cards yet: the wetland edge and pad edges are bare mud and duff. The next prop pass should add grass, reeds, skunk cabbage and a bench for the overlook.
7. No volumetric fog: depth fog only, to stay cheap. Volumetric fog at night would sell the sodium cones on a real GPU.
8. Wind sway is not in the foliage shaders yet. A vertex-shader sway on the card materials is easy to add.
9. `features.json` is read with FileAccess. Add `*.json, *.r16` to the export filter's non-resource includes.
10. Real-GPU frame times are not measured. Everything here was checked on lavapipe.

---
# Districts update (Dec 9, 2026, evening): one landscape, six districts
Method write-up with sources: `art-work/research/SINGLE_LANDSCAPE_DISTRICTS_DEC9.md` (Night City's district and
style-era methods, Lynch edges and landmarks, Disney weenies, lamp colour temperatures). Everything below is in this
kit and is **on by default** in `harbor_valley_world.tscn`. Set `use_districts = false` on the root to get the
pre-district kit back exactly: no new nodes, and terrain, foliage and lighting behave as before.

| # | id | District | Lamps | Landmark |
|---|---|---|---|---|
| 1 | `campus_hill` | Harbor State Campus Hill (east bench) | warm-white `#FFD9A8` banner lanterns | 34 m bell tower at the end of the banner path |
| 2 | `main_st` | Harbor End Main St (town pad) | sodium `#FF9A3C` | "HARBOR END" marquee pylon |
| 3 | `industrial_flats` | Creek & Industrial Flats (north) | mercury `#D9F2E6` work lights | 32 m water tower with a red beacon; rail spur edge; road gantry |
| 4 | `wooded_gully` | Wet-Side Wooded Trails & Gully (west) | none (on purpose) | none on purpose; footbridge and trailhead are the thresholds |
| 5 | `wetland_basin` | Wetland / Swamp Basin (north-west pond) | none | heron blind at the end of a 38-segment (152 m) cedar boardwalk |
| 6 | `high_ridge` | High Ridge / Aethermoor Threshold (overlook) | brass `#FFC870` | lantern cairn on the overlook lip |
| 0 | `valley_floor` | fallback between districts | sodium | none |

## Querying districts (Codet)
`districts/district_map.json` holds the data. Each district has:
- an ellipse (`centre_xz`, `radii_xz`, `rot_deg`) and a `blend_m` soft edge;
- `atmosphere` (tints and multipliers relative to the mood);
- `mood_overrides` and `lamps`;
- `ground_tags` and `foliage_tags` (plus `foliage` density multipliers);
- `landmarks`, `thresholds`, `climbables`, `buildings` and `props` (placements).

The query maths is written out in `query.algorithm`:
```gdscript
var dm := WKDistrictMap.load_default()            # res://world_kit/scripts/wk_district_map.gd (class_name)
dm.district_at(x, z)                              # "industrial_flats"
var q := dm.query(x, z)                           # {id, name, weight, weights: {id: w, ...}, district: {...}}
q.district.lamps.color                            # "#D9F2E6"
q.district.ground_tags                            # ["compacted_gravel", "worn_asphalt", ...] -> footstep sounds, decals
dm.weights_at(x, z)                               # blended weights (sum 1, fallback "valley_floor" included)
```
Python (for world_build tools): `tools/district_query.py X Z` or `from district_query import query`. It uses the same maths.

## Hooking DistrictZoneManager
`scripts/district_zone_manager.gd` is a sibling of `WorldLighting` in the scene.
- **Inputs.** `lighting_path` (default `../WorldLighting`) and `target_path`. With `target_path` empty it follows the current Camera3D; point it at the player instead if you like.
- **Blending.** Every frame it blends the active mood toward the district look: fog colour, density and distance; ambient colour and energy; a colour-grade tint (Environment colour correction, an HDR 1D gradient); saturation; contrast; glow; and a little sun tint. Weights are smoothed exponentially (`blend_speed` 1.2/s).
- **Moods.** `world_lighting.gd` now emits `mood_applied(mood)`. The manager re-captures that mood as its baseline and re-applies the district tint in the same frame, so the 1/2/3 mood keys never flash an un-tinted frame.
- **API:**
  - `district_changed(id, display_name)` signal, for UI, music or ambience;
  - `current_district()`, `weights()`, `district_info(id)`;
  - `snap_to_target()`, to call after a teleport or cutscene cut.
- **Lamps.** Any Light3D in group `wk_sodium_light` gets meta `lamp_color` from its district (more than 0.5 weight, else sodium). `world_lighting.gd` now uses `get_meta("lamp_color", SODIUM)` for lights and lens materials (lens energy via meta `lens_energy`). To keep a lamp's own colour, set meta `lamp_color_fixed`.
- **Ground.** It gives `terrain_splat.gdshader` a 256² RGBA district-weight texture (`use_district_ground`):
  - campus: mown lawn;
  - industrial: gravel yards and worn-asphalt patches;
  - wetland: more mud;
  - ridge: granite and heather.

  If the texture is unset, the shader is unchanged.
- **Foliage.** `foliage_scatter.gd` takes `district_map` and `extra_keep_out`, both set by the root:
  - per-district tree and fern density and alder bias;
  - clearings around district buildings and props.

**DistrictDressing** (`scripts/district_dressing.gd`) builds the identity layer from the JSON. It is a stand-in until world_build places the real buildings:
- greybox buildings with real PBR surfaces (brick, sandstone, corrugated steel);
- the 4 new props with their lamps;
- procedural landmarks: bell tower, water tower, marquee pylon, heron blind, rail spur, road gantry.

**RouteGlint** (`scripts/route_glint.gd`, `shaders/glint.gdshader`) is one MultiMeshInstance3D, so one draw call. Its glints spin, bob, pulse and fade out over 70–130 m:
- gold `#FFCC40` gems every 30 m along the trail ("this is the route");
- coral `#FF3D6B` gems on climbables from the JSON ("you can climb this"): cairn top, water-tower ladder, heron-blind ladder, bell-tower door.

Add more with `add_glint(pos, true)`.

## New props (prop_catalog.json, all `license: "original"`, textures ours in `props/textures/`, sources in `textures/district/` + `tools/gen_district_textures.py`)
- `campus_banner_post` (236 tris, light anchor (0, 4.79, 0))
- `industrial_utility_shed` (230 tris, anchor (0, 2.66, 1.38))
- `wetland_boardwalk_reeds` (350 tris, 4 m segment along +Z, deck at 0.55 m)
- `ridge_lantern_cairn` (572 tris, anchor (0, 1.66, 0), climbable)

All are bottom-centre, front +Z, scale 1.0, with convex `-convcolonly` colliders. Rebuild with:
`blender -b -P tools/props_build.py -- campus_banner_post industrial_utility_shed wetland_boardwalk_reeds ridge_lantern_cairn`.
`tools/district_map_build.py` regenerates the JSON.

## Districts: verification
Scratch project `/workspace/world-kit-check` (kit symlinked), Godot 4.7.2 Forward+ (Vulkan, lavapipe):
- **0 errors and 0 warnings** in the runtime log for every render and test below. GDScript editor-only static warnings were reviewed by hand; the editor itself was not opened.
- **Fly-through test** (`wk_district_test.gd`, `--fixed-fps 60`, 25 m/s through all six districts, 8,875 frames per mood):
  - largest per-frame change of any blended value: overcast 0.0055, golden 0.0063, night 0.0019. That is fog end ≈ 5–6 m per frame on a 2.6 km fog; every other value changes by less than 0.0012 per frame, so nothing snaps.
  - Switching mood inside a district re-bases in the same frame (industrial night fog 0.7 × 1.35 = 0.945, as expected).
  - `district_changed` fired for all 7 ids.
  - Lamps: 19 warm-white, 6 mercury, 15 sodium, 1 brass, plus 1 red beacon.
  - Glints: 42 gold, 7 coral.
- **Opt-out** (`use_districts = false`): no district nodes, terrain shader flag off, foliage identical to the old kit (14,498 trees / 30,324 ferns / 653 boulders / 1,781 colliders), all lamps sodium.
- **With districts:** about 12.8k trees (thinned on campus, industrial and wetland ground; cleared around buildings, props and the rail spur). Scatter build is about 3 s.
- **VRAM** at 1600x900: 446.9 MB vs 413.4 MB for the pre-district kit (**+33.5 MB**), against the 229.6 MB empty baseline. The whole kit adds about 217 MB, well under 0.6 GB.
- **District shots** (1200x675): 0.30–1.15 M primitives and 150–1,160 draw calls. The ridge view over the whole valley is the heaviest, with 1.15 M primitives and 1,157 draws.
- Props after import: bottom-centre origins, front +Z, anchors where listed.
- Previews:
  - `previews/godot_districts_comparison.png`: 6 districts at golden hour, plus campus, Main St and industrial at night for lamp temperatures;
  - `previews/godot_district_props_lineup.png`.

### Gaps (districts)
1. The district buildings are greybox with real PBR surfaces. The Main St tile still reads as a sparse pad until world_build places the town.
2. District ground uses a 256² weight texture, so edges are soft at about 8 m per pixel. That is fine for identity, but it is not a decal system for exact yard outlines.
3. Glints are visual only. Codet still has to wire climb or ride interactions (use `climbables` in the JSON).
4. The wetland pond is not visible from the boardwalk shot, because a bank sits in between. The boardwalk ends at the shore by the heron blind.
5. No district audio beds yet: hook `district_changed` for ambience (MELON DIABLO).
6. Nothing was measured on a real GPU.

## Town: Main St shells + five PNW micro-paths (Dec 10, Graphy 2)
Design study: `art-work/research/PA_SEATTLE_TOWN_MICROPATHS_DEC10.md` and the reference sheet
`research/pa_seattle_micropaths/pa_seattle_micropaths_sheet.png`. OpenStreetMap was used for reference only: nothing
from OSM ships.

**How it plugs in**
- The new root child `TownBuilder` (`scripts/town_builder.gd`) reads `districts/town_layout.json`, which is generated
  by `tools/town_layout_build.py` from `data/features.json` (road and bridge).
- Root toggle `use_town_kit` (default true):
  - `false`: TownBuilder frees itself and the grey placeholder blocks come back, exactly as on Dec 9.
  - `placeholder_town = false`: no buildings at all (kit or grey), but the micro-paths stay. Use this when world_build
    places the real town.
  - `use_districts` is independent of both.
- Foliage keep-outs for the stairs, the dead end, the creek steps and the buildings west of the road are appended to
  `Foliage.extra_keep_out`.
- Main St runs E–W at z 104–120 (asphalt), with 4 m curbed sidewalks at z 100–104 and 120–124, from the valley road
  east to x 172.
  - South row fronts are at z 124 (rot 180); north row fronts are at z 100 (rot 0).
  - Codet's world_build test town box (x 0..120, z 0..80) stays clear: the nearest building back is at z 86.
- Window glow: every `win_*` surface gets a shared material whose emission is its own texture (multiply). The energy
  follows `WorldLighting.mood_applied`: 0.08 overcast, 0.25 golden, 1.1 sodium night. Atlas cells mix lit, blind,
  dark and TV-glow windows.
- Shop lights: warm OmniLights at the catalog `light_anchor`, no shadows. Alley lamps are SpotLights. Main St lamps
  reuse `sodium_streetlamp`. All of them join `wk_sodium_light`, so they are on only at night (30 lights).
- Per-instance variety: the `sign_row` swaps the painted sign (`sign_boards` atlas: uv1_offset.y += 0.25 per row),
  and the awning can be green or red.

**New props** (all license "original", bottom-centre origin, front +Z, scale 1.0, metres, convex `-convcolonly`
colliders):

| id | what | tris |
|---|---|---|
| `town_storefront_brick` | 2-storey brick storefront, 10 x 14 m, recessed entry, awning, sign band, parapet | 504 |
| `town_corner_shop_clapboard` | clapboard corner café, 9 x 11 m, false front, gable roof, wrap awning | 327 |
| `town_walkup_apartments` | 3-storey brick + concrete walk-up, 14 x 12 m, stoop, fire escapes | 1608 |
| `town_utility_shopfront` | corrugated utility shopfront, 13 x 10 m, roll-up door, mercury wall light | 188 |
| `hillside_stair_flight` | concrete public-stair module: 12 risers + landing, 4.8 m run / 2.16 m rise, pipe rails; ramp collider | 482 |
| `timber_path_steps` | log steps with gravel treads, 2.0 m run / 1.0 m rise | 294 |
| `alley_lane_segment` | 6 x 10 m patched asphalt slab + gutter (alley / street stub) | 22 |
| `alley_dumpster`, `utility_box_pair` | alley dressing | 148 / 154 |
| `alley_lamp` | 6.4 m pole, RLM shade, lens `lens_alley_FFB46B` | 110 |
| `dead_end_barrier` | chevron barricade + DEAD END diamond + NO OUTLET plate | 198 |
| `sidewalk_segment`, `sidewalk_end_ramp` | 2 x 6 m sidewalk; curb ramp + dome pad + gravel shoulder | 22 / 52 |

The scene places 40 building instances (about 30k tris), 37 micro-path props, 10 decals (`textures/town_decals`) and
30 lights.

**Micro-paths in the scene**

| Name | Where | Borrowed from |
|---|---|---|
| Marquee Alley | x 58, z 124–164 | the Port Angeles alley grid |
| Bench Street Stairs | 9 flights from (612, 135) up to the campus banner path at (649, 113), +19.4 m | Seattle street-end stairs |
| Ravine Street dead end | stub off the road at z 236, barrier, desire path into the creek gully | Port Angeles E 3rd, Beacon Hill S Walker |
| Flats Road sidewalk that ends | road east edge, z −16 → −106, past 3 utility shopfronts | Port Angeles sidewalk gaps |
| Creek Cut-Through | Main St continues west between 2 buildings, then timber steps down to the footbridge | the Peabody Creek ravine |

Snap modes in the JSON:
- `max_ground`: slab sits on the highest ground under it.
- `tilt`: slab follows the slope along local Z.
- `chains`: stair modules stack by rise and run.

**Verified** (Dec 10, ~2:50 AM PT; Godot 4.7.2 Forward+ Vulkan on llvmpipe)
- Errors and warnings: 0 ERROR and 0 WARNING lines across import, `wk_backcompat`, `wk_town_test` and `wk_district_test`.
  The district test ran headless, since it only reads Environment values.
- Catalog: 26 props, all original or CC0.
- Toggles:
  - `use_town_kit = false` gives the Dec 9 greybox (24 blocks).
  - `placeholder_town = false` gives 0 buildings and keeps the micro-paths.
  - `use_districts = false` still builds the town.
- Mood checks:
  - window energy is 0.08 / 0.25 / 1.10 across the three moods;
  - 72 night lights are on at night and none by day;
  - district blends are still smooth: the largest change per frame is ≤ 0.0047.
- Colliders: 112 town static bodies. Rays hit the stair (y 15.24), the alley, the sidewalk and Main St.
- Handoff copy: loads with 72 lamps.
- VRAM:
  - 398.8 MB at 1200x675 (golden Main St), against 367.0 MB before the town (+32 MB);
  - 0.70 M primitives and about 1,314 draws in that view.

**Known gaps**
- The stair top lands about 2.6 m short of the banner post.
- Decals also project onto props on layer 1.
- Window glow is per material (no per-room flicker).
- The shells have no interiors, and the single box collider blocks the recessed entries.
- The desire paths cross trees; only the stubs are cleared.
- Nothing has been measured on a real GPU yet.
- The Port Angeles "Underground" level change is not built.

## Academy update (Dec 10, Graphy 2): news screens, Godfather backroom, seeded origins

Research: `art-work/research/ACADEMY_GODFATHER_ORIGINS_ART_DEC10.md` (V/R/U/O tags, MLA Works Cited). Issac's direction [pt60u]: a 007 First Light academy story where the spy stuff happens outside town (on the news, in Spirewater, in the arcade), Godfather (2006) interactions and cutscenes, and SWTOR / Dragon Age: Origins seeded origins.

**New props** (Blender 5.3 `tools/props_build.py`; `prop_catalog.json` now 30 entries, all original or CC0). Origin is bottom-centre, front +Z, scale 1.0, with convex `-convcolonly` colliders:
| Prop | Tris | Notes |
|---|---|---|
| `tv_news_monitor` | 74 | HARBOR NEWS 7 TV (1.27 x 0.88 m). Use it on a foot, a shelf or a wall bracket. Material `screen_news` |
| `arcade_cabinet_spy` | 246 | Upright cabinet for our original game "Dead Drop: Daybreak": emissive marquee, CRT, side art. Material `screen_arcade` |
| `backroom_booth_lamp` | 1,008 | Round walnut table, two curved tufted booth seats, banker's-green pendant from a 2.7 m ceiling. `light_anchor` [0, 1.38, 0], `sit_points` (±1.0, 0.46, 0) |
| `origin_locker_trunk` | 228 | Footlocker. One atlas `textures/academy/origin_trims.png`, 3 rows: 0 Flats Local, 1 Campus Scholar, 2 Arcade Runner |

**Screen shader** `shaders/news_screen.gdshader`:
- `mode 0`: news frame + scrolling ticker + blinking LIVE bug.
- `mode 1`: arcade CRT attract screen with barrel distortion, a sweep bar and an INSERT COIN blink.
- The picture goes to EMISSION. Two texture taps, no loops. `power` = 0 turns the screen off.

**`scripts/academy_setpiece.gd`** (`WKAcademySetpiece`, the `AcademySetpiece` node in `harbor_valley_world.tscn`):
- Static helpers:
  - `dress_screens(node)` swaps `screen_news` / `screen_arcade` for the shader;
  - `set_origin_variant(node, 0|1|2 or origin id)` shifts the trim atlas;
  - `add_booth_light(node)` adds a warm top SpotLight (#FFB25E, shadowed) plus a shade-spill omni.
- Builds:
  - a café-corner TV on the Main St café flank (x≈60.9, z≈133.6) facing Marquee Alley. It is placed only when the town shells exist;
  - the backroom nook off Marquee Alley (x 46..54.5, z 139..147.5): a brick and walnut room with a venetian-blind window, the booth, the arcade cabinet, a news TV and a Runner trunk. Markers are `SpeakerA`, `SpeakerB` and `DoorwayCam`. It also holds a `GodfatherCutsceneRig`;
  - the Flats and Scholar origin trunks, placed from the seeds.
- Toggle: the root export `use_academy_kit` (default on). Off frees the node and gives the exact Dec 10 town kit.
- Foliage is unchanged with it on: 12,742 trees either way.

**Seeded origins** `districts/origin_seeds.json` (from `tools/origin_seeds_build.py`). Each origin has a spawn (checked against the heightmap and district), yaw, mood, camera_open, clothing accent, opening room, trunk position and callbacks in all 6 districts:

| Origin | Spawn (x, y, z) | District | Mood |
|---|---|---|---|
| `harbor_flats_local` | (-14, -2.37, -431) | industrial_flats | overcast |
| `campus_hill_scholar` | (708, 42.67, 85) | campus_hill | golden |
| `arcade_backroom_runner` | (52.6, 0.05, 145.4) | main_st (the nook) | sodium night |

**Cutscene rig** `scripts/godfather_cutscene_rig.gd` (`WKGodfatherCutsceneRig`):
- API: `play_shot(preset, speaker_a, speaker_b, blend=-1.0) -> bool` and `stop()`. `stop()` restores the previous camera and the practical's energy. Signal: `shot_started`.
- Presets:
  - `over_shoulder_a` / `over_shoulder_b`: fov 38, shot from the open side;
  - `table_two_shot`: fov 40;
  - `doorway_reveal`: from outside the door, fov 50→42 with a 0.9 m push over 4 s.
- Lighting is the Willis look: a warm amber top key (the pendant practical, boosted x1.25) and a cool blind-striped window fill (#8FB0FF). There is a small handheld sway.

**Verification** (Godot 4.7.2 Forward+, Vulkan on lavapipe, scratch project `/workspace/world-kit-check`):
- 0 ERROR / 0 WARNING lines across import, `wk_academy_test`, `wk_town_test`, `wk_backcompat` and `wk_district_test` (headless).
- The catalog has 30 props, none with a bad license. All 4 props have min_y 0, scale 1 and convex colliders.
- The rig handles all 4 presets and faces the pair. A bad preset returns false. `stop()` restores the camera and energy.
- Rays hit the booth table (y 0.81), the seat back top (y 1.21) and the nook floor (y 0.05).
- Toggles:
  - `use_academy_kit=false` removes the node;
  - `use_town_kit=false` or `placeholder_town=false` gives no café TV, but the nook stays;
  - `use_districts=false` is fine.
- Town checks are unchanged: 40 buildings, 112 town colliders, window energy 0.08 / 0.25 / 1.10.
- VRAM (sodium night): 527.4 MB with the academy vs 478.7 MB without, so **+48.7 MB**. That stays under 0.6 GB for the whole kit.
- Draw calls: town view 856 vs 662; nook view 1,327 vs 1,244.

**Previews:** `previews/godot_academy_news_arcade_props.png` (labelled lineup) and `previews/godot_godfather_backroom_cutscene.png` (table two-shot plus the 3 other presets and the café TV). The actors are our own Jules and Mara sit poses, used for the render only.

**Gaps (academy):**
- Spirewater is not on the horizon yet (it needs a skyline card).
- Faction territory-tell props and the callback decals are designed but not modelled.
- The nook is a stand-in until a real Pixel Arcade interior exists.
- Respect tiers are a design hook, not code.
- The doorway-reveal jamb is slightly asymmetric.
- No real-GPU timing yet.

## Harbor build status - paused Dec 11 (1:50 PM PST, Graphy 2)
**State:** art-work/world_kit is MID-CHANGE. Its terrain and data now carry the bay. It imports in /workspace/world-kit-check with no errors in the import log, but harbor_valley_world.tscn has NOT been run or rendered with the new HarborBuilder yet. studio/handoff/codet/world_graphics_kit has NOT been synced, so it is still the pre-harbor kit and loads as before.
**Done (in art-work/world_kit/):**
- tools/harbor_build.py: carves the bay at sea y = -3. Lays out organic roads from our heightmap using rules R1-R8:
  - R1: shore arterial
  - R1c: a bluff road cut into the west shore's toe, running to the spit root
  - R2: flat grid with cross streets and alleys
  - R3: east contour streets plus connectors
  - the wharf road
  - a bridge over the tidal inlet
- Placements from harbor_build.py: pier, plaza, ferry, marina, lots, and mixed-bulb lamps. It writes terrain/valley_heightmap.r16, heightmap_meta.json, terrain_masks.png, data/features.json and districts/harbor_layout.json. There are 0 test-box violations.
- The old carved mill terrace is replaced by the east wharf fill.
- Rebuilt: terrain_valley.glb, water.glb (creek points below sea are skipped) and scatter_fields.png.
- tools/harbor_districts.py writes district_map.json:
  - industrial_flats becomes East Wharf & Works
  - wetland_basin becomes Inlet Marsh, with the boardwalk regenerated
  - new districts harbor_front and strait_spit
- tools/gen_harbor_textures.py writes textures/harbor/ (signs: Gull & Grind, Hookline Auto; menu board, ferry name, floors).
- tools/harbor_props_build.py builds 16 props in props/ with stats: pier_deck_segment, gull_tower, plaza_skate_ledge, promenade_rail, harbor_bench, pier_lamp, ferry_terminal, ferry_slip, strait_ferry, marina_float, small_boat, driftwood_log_a/b, hookline_light, job_corner_cafe, job_auto_shop.
  - The two job buildings are walk-in: door gaps, per-wall colliders, interiors, interior-light anchors and work-station anchors.
  - Their .import files use light_baking=2 (UV2 on import).
- tools/harbor_catalog.py logs those props in prop_catalog.json (46 props, licenses only original or CC0) and appends 42 harbor shells to districts/town_layout.json (harbor: true).
- shaders/harbor_water.gdshader: grey-green water, chop, depth fade, shore foam. Cheap enough for a GTX 1660 Ti.
- scripts/harbor_builder.gd (new): water, road ribbons with colliders, sidewalks, bridges, pier, plaza, ferry, marina, spit, jobs (Marker3D in group wk_job_station), lamps by bulb, skyline, LightmapGI.
- Wired into harbor_valley_world.gd (use_harbor_kit) and scenes/harbor_valley_world.tscn.
- world_lighting.gd night: moon is yellow-white Color(1.0,0.94,0.80) and fog is neutral, no blue.
- foliage_scatter.gd: no foliage below sea + 1.2 m.
- tools/harbor_preview.py makes the top-down eye-check previews/harbor_layout_topdown_v2.png.
**Half-done / unverified:**
- harbor_builder.gd has never run, so expect GDScript fixes.
- Gaps:
  - The marina dir is [0,0] in the layout (the builder works around it).
  - Hookline Light has no ladder; the heron-blind ladder sits slightly in the water.
  - There are no R5 stairs (the terrain is too steep or too far from the grid).
  - There is no LICENSES.md yet; licenses are logged in prop_catalog.json only.
  - The six renders, the VRAM numbers and the handoff sync are not done.
  - PA_SCALE_MAP_DEC11.md still needs its "how roads work" principles section.
**Rebuild order:**
1. harbor_build.py
2. harbor_districts.py
3. terrain_glb.py
4. water_glb.py
5. scatter_fields.py
6. gen_harbor_textures.py
7. blender -b -P harbor_props_build.py
8. harbor_catalog.py
**Rollback:** copy terrain/backup_pre_harbor_dec11/* back (heightmap, masks, glbs, features, district_map, town_layout, prop_catalog).
**Next step to resume:**
1. In world-kit-check, load the scene headless and fix any errors in harbor_builder.gd.
2. Do the renders (harbor aerial golden, pier plaza, spit sunset at skate height, cafe interior, auto shop interior, downtown night) and eye-check each.
3. Collect the VRAM numbers.
4. Sync to the handoff kit without --delete, keeping night_lighting_p2_proposal.md.
