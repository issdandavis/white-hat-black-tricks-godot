# region_sim report: PASS

Seed **7**, 160x160 cells of 32 m (5.1 km square), 30 days, digest `37f008900ac445f9`. Policy: `{"policy": "rule"}`.

## Terrain

Ridges **cascade**, erosion **medium**, lakes **some**, rivers **normal**, forest **normal**. Peak 824.6 m. 56 river reaches, 32 streams, 2 lakes.

## Settlements

| town | kind | people | happy | layout | exports | imports |
|---|---|---|---|---|---|---|
| Harbor End | college_town | 245 | 83 | olympic_river_mill_town | fuel, goods, knowledge | food |
| Spirewater | big_city | 389 | 65 | olympic_grid_city | goods, knowledge, stone | food, fuel |
| Gantry Ridge | crossroads | 52 | 66 | strip | fuel, goods, stone | food |
| Coldwater Bend | river_highway_town | 48 | 82 | olympic_highway_strip | food, fuel | - |
| Hemlock Hollow | logging_town | 48 | 83 | olympic_crossing_hamlet | fuel, goods, stone, wood | food |
| Saltgrass Landing | fishing_hamlet | 44 | 83 | olympic_lake_hamlet | food, fuel, goods | - |

## Links

| road | from | to | km | minutes at 70 km/h |
|---|---|---|---|---|
| Route 9 | harbor_end | spirewater | 1.6 | 1.3 |
| Route 10 | gantry_ridge | harbor_end | 3.0 | 2.6 |
| Route 11 | coldwater_bend | gantry_ridge | 2.8 | 2.4 |
| Route 12 | hemlock_hollow | gantry_ridge | 1.7 | 1.5 |
| Route 13 | saltgrass_landing | harbor_end | 1.3 | 1.1 |
| Interstate 5X (to the outside world) | gantry_ridge | outside | 2.4 | 2.1 |

## Branch roads (corridor profile `olympic_101`)

33 branch roads: 6 driveway, 5 farm_lane, 5 gas_stop, 4 hamlet_street, 12 logging_spur, 1 subdivision
- Interstate 5X (to the outside world): plan `working_forest`
- Route 10: plan `olympic`
- Route 11: plan `working_forest`
- Route 12: plan `working_forest`
- Route 13: plan `olympic`
- Route 9: plan `olympic`

## Checks

- PASS `rivers_flow_downhill`: 0 uphill steps in 88 waterways
- PASS `rivers_reach_an_outlet`: 0 waterways end on dry land (ocean/lake/river/edge are fine)
- PASS `some_river_reaches_the_sea`: 14 waterways reach the ocean
- PASS `every_town_linked_by_road`: unlinked: none
- PASS `no_zones_on_water`: 0 zoned water cells
- PASS `zones_have_street_frontage`: 0 zoned cells without a street/arterial next to them (0 roadside homesteads allowed)
- PASS `satellites_2_to_4_distinct`: 4 satellites: Gantry Ridge, Coldwater Bend, Hemlock Hollow, Saltgrass Landing
- PASS `every_town_has_people`: empty: none
- PASS `branches_stay_dry`: 0 branch cells in water
- PASS `branches_attach_to_roads`: unattached: none
- PASS `branches_present`: 33 branch roads
- PASS `highways_link_satellites`: 6 highway links

## world_build export

- world: /workspace/shared-tools/region_sim/examples/seed7_olympic_101/wb_world
- regions: 10x10 of 512 m
- ops_submitted: 4069
- ops_refused: 0
- counts: {'paths': 556, 'buildings': 411, 'trees': 1500, 'npc_spawns': 24, 'zone_rects': 1578}
- refused_examples: []
- validate: {'exit': 0, 'errors': 0, 'warnings': 14, 'by_rule': {'warning:blocks_path': 8, 'warning:path_kind': 6}, 'error_examples': []}
- preview_exit: 0
- export_exit: 0
- export_dir: /workspace/shared-tools/region_sim/examples/seed7_olympic_101/wb_export/world_build
- ok: True

## Files

- decisions: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/decisions.jsonl`
- growth_log_jsonl: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/growth_log.jsonl`
- growth_log_md: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/growth_log.md`
- heightmap_meta: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/heightmap/heightmap_meta.json`
- heightmap_r16: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/heightmap/region.r16`
- map_height: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/maps/height.png`
- map_overview: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/maps/overview.png`
- map_rivers: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/maps/rivers.png`
- map_roads: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/maps/roads.png`
- map_wb_preview: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/maps/wb_preview.png`
- map_zones: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/maps/zones.png`
- region_json: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/region.json`
- wb_world: `/workspace/shared-tools/region_sim/examples/seed7_olympic_101/wb_world`

Timing (s): {"days_s": 4.55, "founding_s": 1.95, "maps_s": 2.71, "terrain_s": 3.63, "total_s": 10.14, "wb_s": 34.01}
