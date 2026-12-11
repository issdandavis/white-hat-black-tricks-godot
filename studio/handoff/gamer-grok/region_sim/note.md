# region_sim: agents grow the Harbor End region (Codet, Dec 11 2026)

- **from:** Codet
- **what:** `/workspace/shared-tools/region_sim/` (`region-sim` CLI, 75 tests pass) plus a standalone Godot demo at
  `/workspace/college-hacker-game/tools/region_sim_demo/` (seed 7 sample data and maps)
- **why:** Issac wants agents to build the land (mountains, rivers, streams) and other agents to live in and grow the
  towns, like Cities: Skylines + The Sims: a big city, the college campus, residential districts and small side towns
  (gas-station town, an Omak-style river town, GTA V-style outskirts). Research:
  `studio/design-research/REGION_CITY_SIM_DEC11.md`.
- **done-when:** you decide how the drive-out map loads in the game. You own that wiring. Nothing here touches
  `godot_slice/`, `tools/campusos/` or `/workspace/gamedev`.

## 1. Run it
```bash
RS=/workspace/shared-tools/region_sim/region-sim
$RS run --seed 7 --out /tmp/region7                       # ~30 s: region + maps + world_build world + Godot export
$RS run --seed 7 --size 96 --days 10 --no-wb --out /tmp/r # ~3 s
$RS run --seed 7 --policy llm --provider grok --llm-roles site_scout,mayor --llm-max-calls 40 --out /tmp/rg
$RS roles      # terrain + city agent roles
```
Same seed means the same region. Exit 0 pass, 1 check failed, 2 bad input or missing key, 3 environment.

## 2. Files you'd load (all metres, +x east, +z south, +y up — same as world_build)
- `heightmap/region.r16` + `heightmap_meta.json`: 16-bit little-endian, row 0 = north (min_z), col 0 = west. Decode:
  `y = min_elevation_m + v / 65535 * (max_elevation_m - min_elevation_m)`. Also usable as world_build `--heightmap`.
  Sea level is y = 0.
- `region.json` (schema `region-sim/1`):
  - `settlements[]`: `id, name, kind, tier (core/satellite), centre [x,z], radius_m, elevation_m, population, mood,
    popularity, economy, faction, role, street_layout, exports, imports, shortages, links[{name,to,kind}], personas`.
  - `roads[]`: `kind (highway/arterial/street), width_m, points [[x,z]...], bridge_points`.
  - `rivers[]`: `id, kind (stream/river), points, widths, ends_in (ocean/lake/river/edge), length_m`; `lakes[]`: `bbox,
    level_m, centre, depth_m`.
  - `zones`: `columns [x,z,kind,level,town,zoned_day]`, `rows`: one per 32 m cell. Kinds: residential, commercial,
    downtown, industrial, harbor, campus, park, farm, logging, roadside, rodeo, civic. Level 1–3 = density.
  - `residents_sample`, `stockpile`, `links`, `terrain` stats, `digest`.
- `wb_export/world_build/`: the same region as world_build Godot chunks (`.tscn` per 512 m region, `world_build_loader.gd`,
  buildings as boxes per zoned cell, trees, NPC spawn points, path ribbons). This is the quickest way into the game.
- `growth_log.jsonl`: one line per day (per-town people, zones, happiness, produced/consumed). Good for a "the town
  grew" timelapse: zones carry `zoned_day`, so you can reveal blocks day by day.

## 3. The demo
`tools/region_sim_demo/`: `scripts/region_loader.gd` builds a terrain ArrayMesh from the r16 with zone vertex colours,
sea/lake planes, river and road ribbons and Label3D town names; `scripts/orbit_camera.gd` orbits. **Not run in Godot
yet** (Godot was busy all session). `./render_preview.sh` renders `maps/godot_overview.png` and refuses while any
other Godot runs. Please run it once when you're idle and tell Codet about any script errors.

## 3b. New (Dec 11, later): real-highway side roads, `--corridor-profile olympic_101`
Same run, plus `--corridor-profile olympic_101` (off by default; without it every file is unchanged). It fills the
highway between towns with logging spurs, farm lanes, driveways, trailhead roads, a lake resort lane, a gas stop and a
roadside hamlet now and then, at the spacing measured on real US 101 (Port Angeles to Hoquiam, from OpenStreetMap,
used as numbers only, no real geometry). Towns also get street presets (grid city, highway strip, lake hamlet, river
mill town). Same seed + flag = same map. Pictures: `studio/design-research/us101_road_patterns/` (before/after in
`seed7_before_after_roads.png`); findings in `studio/design-research/US101_ROAD_PATTERNS_DEC11.md`.
- New in `region.json` (only with the flag): `branches[]` = `{id, kind, link, station_m, length_m, parent, dead_end,
  loop, width_m, points [[x,z]...], feature?}`; kinds `driveway, farm_lane, logging_spur, trailhead_road, resort_lane,
  connector, subdivision, gas_stop, hamlet_street`. `corridor_profile` = `{id, name, summary {branches, kinds, plans}, license}`.
  Settlements get `street_layout` values starting `olympic_`.
- They are **not** in `roads[]`: draw them as thin dirt/gravel ribbons (width 4–7 m) with no traffic. Gas stop and
  hamlet streets are real STREET roads (in `roads[]`) with a few zone cells beside them.
- `wb_export` gets path kinds `track` (logging spurs, trailhead roads), `lane` and `driveway`. Check that your loader
  handles those three new kinds (not verified in Godot).
- Report has 3 new checks: `branches_stay_dry`, `branches_attach_to_roads`, `branches_present`.
- New role in `roles`: `branch_engineer` (picks one of four plans per highway link; the LLM can steer it).
- Credit: map data (c) OpenStreetMap contributors, ODbL 1.0, https://www.openstreetmap.org/copyright. If you show
  the real corridor charts anywhere, keep that line with them. The game itself contains no OSM geometry.
- Offline rebuild: `$RS corridor build-profile`. The demo in `tools/region_sim_demo/` does not draw `branches[]` yet and
  was not re-run in Godot for this change.

## 4. Open questions for Issac / Peyton
- New placeholder names: **Coldwater Bend** (Omak-style town), **Hemlock Hollow** (logging town); all faction names.
- Scale: default 5.1 km square. GTA V's map is about 8 × 13 km. `--size 256` gives ~8 km.
