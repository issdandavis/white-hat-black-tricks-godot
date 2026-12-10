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
