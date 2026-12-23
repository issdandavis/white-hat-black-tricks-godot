# Skate pipeline vertical slice

skatepipe 0.1.0 · world_version `5da0ade2bed79c3a` · 8 seeds × slow/med/fast · 330 s wall

## S0 scan (real data)

- `/workspace/college-hacker-game/godot_slice/scripts/town_data.gd` (TownData constants) sha256 `e082de5885f4`
- `/workspace/college-hacker-game/godot_slice/scripts/art_direction.gd` (ArtDirection.SCALE) sha256 `d368a1003ec7`
- `/workspace/college-hacker-game/godot_slice/scripts/world_builder.gd` (Cafe Row block (laundromat stairs)) sha256 `9a97f371a6f8`
- `/workspace/college-hacker-game/godot_slice/scripts/town_builder.gd` (literal RouteNet edges) sha256 `6b85eae0e458`
- `/workspace/college-hacker-game/art-work/world_kit/terrain/valley_heightmap.r16` (terrain heightmap) sha256 `8bfaf00b615b`
- `/workspace/college-hacker-game/art-work/world_kit/terrain/heightmap_meta.json` (heightmap meta) sha256 `01f671f8a482`
- `/workspace/college-hacker-game/art-work/world_kit/data/features.json` (trail/road/bridge/lamps) sha256 `77e75972d32f`
- `/workspace/college-hacker-game/art-work/world_kit/prop_catalog.json` (prop catalog) sha256 `f63df484dc17`
- `/workspace/college-hacker-game/art-work/world_kit/terrain/terrain_masks.png` (R road, G pad, B trail dist/16 m, A wetland) sha256 `e4d9a43a3a62`
- `/workspace/college-hacker-game/art-work/world_kit/props/footbridge.glb` (prop mesh + colliders) sha256 `11a099077761`
- `/workspace/college-hacker-game/art-work/world_kit/props/sodium_streetlamp.glb` (prop mesh + colliders) sha256 `c33796a43945`

| domain | feature counts |
|---|---|
| harbor_end | bank 12, cliff 9, curb 36, drop 67, flat 14, hazard 73, ledge 53, manual_pad 10, rail 17, stair_set 3 |
| valley | bank 16, flat 37, hazard 15, manual_pad 1, rail 2, slope 45 |

Valley heightfield: 1050625 cells @ 2 m, rollable (grade ≤ 0.20) 56.4 %, grade p50 0.151 / p90 0.778, cliff cells 129504.
Trail polyline vs r16: 671 points, mean |dy| 0.074 m, max |dy| 3.28 m (kit: 1341 m, median grade 5.7 %).

## S1 graph

| domain | nodes | edges | edge kinds | reachable feature edges | unreachable |
|---|---|---|---|---|---|
| harbor_end | 440 | 1119 | bank 22, carry 18, curb_hop 17, drop 34, gap 3, grind 76, manual 10, roll 928, stairs 3, stairs_roll 8 | 168 | 5 |
| valley | 115 | 239 | bank 32, bridge 2, carry 6, grind 4, roll 195 | 38 | 0 |

## S2/S3 suite

6864 runs, pass rate 77.5 %: BAIL 398, CLIP 8, MISS 67, PASS 4937, SHORT 4, SLOW 198, SNAG 4, STUCK 1248

| edge kind | maneuver | runs | pass % | outcomes |
|---|---|---|---|---|
| bank | bank_ride | 48 | 100 | PASS 48 |
| bank | carve | 768 | 99 | CLIP:wheel_below_surface 2, PASS 762, SLOW 4 |
| bank | cruise | 480 | 100 | PASS 480 |
| bridge | cruise | 48 | 75 | PASS 36, SLOW 12 |
| bridge | manual | 48 | 50 | PASS 24, SLOW 24 |
| curb_hop | curb_hop | 408 | 94 | PASS 384, STUCK:grass 24 |
| drop | bail_forced | 720 | 53 | BAIL:sideways 384, STUCK:grass 336 |
| drop | curb_drop | 720 | 53 | PASS 384, STUCK:grass 336 |
| drop | ollie | 720 | 53 | PASS 384, STUCK:grass 336 |
| gap | kickflip | 48 | 44 | PASS 21, SHORT:landed_on_stairs 3, STUCK:grass 24 |
| gap | stair_gap | 48 | 48 | PASS 23, SHORT:landed_on_stairs 1, STUCK:grass 24 |
| grind | grind_50 | 1800 | 88 | BAIL:wall 6, MISS:no_grind_lock 57, PASS 1587, SLOW 109, SNAG:wall 3, STUCK:timeout 36, STUCK:wall 2 |
| grind | grind_board | 504 | 80 | BAIL:wall 8, MISS:no_grind_lock 10, PASS 403, SLOW 44, SNAG:wall 1, STUCK:timeout 37, STUCK:wall 1 |
| manual | manual | 240 | 98 | PASS 235, SLOW 5 |
| stairs | stair_roll | 72 | 67 | PASS 48, STUCK:grass 24 |
| stairs_roll | stair_roll | 192 | 61 | CLIP:wheel_below_surface 6, PASS 118, STUCK:grass 28, STUCK:wall 40 |

## S4 clips

39 clips (`anim/skate_gen.tres` node tracks, `anim/skate_gen_bone.tres` prop_board bone) · fps 30

| clip | family | length s | keys | fit check |
|---|---|---|---|---|
| ride_idle | ride | 0.500 | 128 | — |
| crouch_ride | ride | 0.500 | 128 | — |
| carve_l | ride | 0.500 | 128 | — |
| carve_r | ride | 0.500 | 128 | — |
| skate_push_l | push | 0.900 | 224 | — |
| skate_push_fast | push | 0.600 | 152 | — |
| ollie_charge | ollie | 0.200 | 64 | — |
| ollie_pop | ollie | 0.350 | 220 | — |
| air_hang | air | 0.667 | 168 | — |
| air_prep_land | air | 0.200 | 64 | — |
| kickflip | trick | 1.067 | 450 | — |
| heelflip | trick | 1.067 | 450 | — |
| shuvit | trick | 1.067 | 450 | — |
| grab_indy | trick | 1.067 | 450 | — |
| grab_melon | trick | 1.067 | 450 | — |
| grind_50_balance_l | grind | 1.000 | 248 | — |
| grind_50_balance_c | grind | 1.000 | 248 | — |
| grind_50_balance_r | grind | 1.000 | 248 | — |
| manual_l | manual | 0.750 | 192 | — |
| manual_c | manual | 0.750 | 192 | — |
| manual_r | manual | 0.750 | 192 | — |
| land_soft | land | 0.350 | 120 | — |
| land_heavy | land | 0.350 | 120 | — |
| bail_runout | bail | 1.000 | 310 | — |
| getup_front | bail | 1.000 | 248 | — |
| board_drop_mount | mount | 0.500 | 128 | — |
| sig_platform_boardwalk_edge0_1_bail_forced_med | signature | 4.833 | 1600 | green |
| sig_qpipe_0_bank_ride_med | signature | 3.267 | 1080 | green |
| sig_deck_footbridge_deck_cruise_med | signature | 7.450 | 2440 | green |
| sig_platform_boardwalk_edge0_1_curb_hop_med | signature | 3.617 | 1220 | green |
| sig_platform_boardwalk_edge0_1_ollie_med | signature | 3.883 | 1310 | green |
| sig_stairset_laundromat_stairs_kickflip_med | signature | 2.400 | 850 | green |
| sig_route_l797_6_rev_grind_50_med | signature | 2.533 | 1010 | green |
| sig_rail_0_grind_board_med | signature | 7.117 | 2400 | green |
| sig_manualpad_ledge_5_manual_med | signature | 3.017 | 1060 | green |
| sig_stairset_laundromat_stairs_stair_gap_med | signature | 2.583 | 930 | green |
| sig_stairset_hill_stairs_stair_roll_med | signature | 8.333 | 2570 | green |
| sig_trail_seg06_carve_med | signature | 3.333 | 1040 | green |
| sig_footbridge_raill_grind_50_med | signature | 5.467 | 1890 | green |

Visual-vs-collision stairs gap (wheels ride the smooth slab, the drawn treads sit up to one riser above): sig_stairset_laundromat_stairs_stair_gap_med 0.024 m, sig_stairset_hill_stairs_stair_roll_med 0.166 m

## Godot verification

4.7.2.stable.official.ed1daf0bf, run in a clean scratch project (`/tmp/skate_gen_verify`, `skate-pipe verify-godot`). Both libraries were imported and every clip was loaded, played and seeked. Results: 39/39 node clips and 39/39 bone clips matched the manifest oracle (Board / prop_board transforms at t = 0, L/2 and L). Method events: 87/87 fired. **0 errors, 0 warnings → PASS** (`godot_verify.json`).
