# region_sim report: PASS

Seed **7**, 160x160 cells of 32 m (5.1 km square), 30 days, digest `5251315184b4b407`. Policy: `{"policy": "rule"}`.

## Terrain

Ridges **cascade**, erosion **medium**, lakes **some**, rivers **normal**, forest **normal**. Peak 824.6 m. 56 river reaches, 32 streams, 2 lakes.

## Settlements

| town | kind | people | happy | layout | exports | imports |
|---|---|---|---|---|---|---|
| Harbor End | college_town | 243 | 83 | organic | goods, knowledge | food, fuel |
| Spirewater | big_city | 384 | 65 | organic | goods, knowledge, stone | food, fuel |
| Gantry Ridge | crossroads | 63 | 65 | strip | fuel, goods, stone | food |
| Coldwater Bend | river_highway_town | 48 | 81 | main_street | food, fuel | - |
| Hemlock Hollow | logging_town | 52 | 83 | main_street | goods, stone, wood | food, fuel |
| Saltgrass Landing | fishing_hamlet | 48 | 83 | main_street | food, goods | fuel |

## Links

| road | from | to | km | minutes at 70 km/h |
|---|---|---|---|---|
| Route 9 | harbor_end | spirewater | 1.6 | 1.3 |
| Route 10 | gantry_ridge | harbor_end | 3.0 | 2.6 |
| Route 11 | coldwater_bend | gantry_ridge | 2.8 | 2.4 |
| Route 12 | hemlock_hollow | gantry_ridge | 1.7 | 1.5 |
| Route 13 | saltgrass_landing | harbor_end | 1.3 | 1.1 |
| Interstate 5X (to the outside world) | gantry_ridge | outside | 2.4 | 2.1 |

## Checks

- PASS `rivers_flow_downhill`: 0 uphill steps in 88 waterways
- PASS `rivers_reach_an_outlet`: 0 waterways end on dry land (ocean/lake/river/edge are fine)
- PASS `some_river_reaches_the_sea`: 14 waterways reach the ocean
- PASS `every_town_linked_by_road`: unlinked: none
- PASS `no_zones_on_water`: 0 zoned water cells
- PASS `zones_have_street_frontage`: 0 zoned cells without a street/arterial next to them (0 roadside homesteads allowed)
- PASS `satellites_2_to_4_distinct`: 4 satellites: Gantry Ridge, Coldwater Bend, Hemlock Hollow, Saltgrass Landing
- PASS `every_town_has_people`: empty: none
- PASS `highways_link_satellites`: 6 highway links

## world_build export

- world: /workspace/shared-tools/region_sim/examples/seed7/wb_world
- regions: 10x10 of 512 m
- ops_submitted: 3819
- ops_refused: 0
- counts: {'paths': 388, 'buildings': 365, 'trees': 1500, 'npc_spawns': 24, 'zone_rects': 1542}
- refused_examples: []
- validate: {'exit': 0, 'errors': 0, 'warnings': 6, 'by_rule': {'warning:path_kind': 6}, 'error_examples': []}
- preview_exit: 0
- export_exit: 0
- export_dir: /workspace/shared-tools/region_sim/examples/seed7/wb_export/world_build
- ok: True

## Files

- decisions: `/workspace/shared-tools/region_sim/examples/seed7/decisions.jsonl`
- growth_log_jsonl: `/workspace/shared-tools/region_sim/examples/seed7/growth_log.jsonl`
- growth_log_md: `/workspace/shared-tools/region_sim/examples/seed7/growth_log.md`
- heightmap_meta: `/workspace/shared-tools/region_sim/examples/seed7/heightmap/heightmap_meta.json`
- heightmap_r16: `/workspace/shared-tools/region_sim/examples/seed7/heightmap/region.r16`
- map_height: `/workspace/shared-tools/region_sim/examples/seed7/maps/height.png`
- map_overview: `/workspace/shared-tools/region_sim/examples/seed7/maps/overview.png`
- map_rivers: `/workspace/shared-tools/region_sim/examples/seed7/maps/rivers.png`
- map_roads: `/workspace/shared-tools/region_sim/examples/seed7/maps/roads.png`
- map_wb_preview: `/workspace/shared-tools/region_sim/examples/seed7/maps/wb_preview.png`
- map_zones: `/workspace/shared-tools/region_sim/examples/seed7/maps/zones.png`
- region_json: `/workspace/shared-tools/region_sim/examples/seed7/region.json`
- wb_world: `/workspace/shared-tools/region_sim/examples/seed7/wb_world`

Timing (s): {"days_s": 1.46, "founding_s": 0.84, "maps_s": 1.01, "terrain_s": 1.43, "total_s": 3.73, "wb_s": 23.15}
