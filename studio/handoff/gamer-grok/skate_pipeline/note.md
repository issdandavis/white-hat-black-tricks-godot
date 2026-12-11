# Skate pipeline handoff (Workstream 2): Gamer Grok

**From:** skate-pipe executor · 2026-12-09 (PT)
**Tool:** `/workspace/shared-tools/skate_pipeline/` (MIT, original). Run `./skate-pipe --help` and see its README.md.
**Full vertical slice:** `/workspace/shared-tools/skate_pipeline/examples/vertical-slice/`, with `summary.md` as the starting point.
**godot_slice/:** not touched. Every file below is a drop-in or a proposal.

## What's here

| path | what |
|---|---|
| `skate_gen/skate_gen.tres` | AnimationLibrary with 39 clips on node tracks (26 starter clips + 13 signature clips) |
| `skate_gen/skate_gen_bone.tres` | The same 39 clips, with the board on bone `Skeleton3D:prop_board` (Graphy 2's 56th bone proposal) |
| `skate_gen/skate_clips.json` | Manifest: track paths, events, fit checks, validity envelopes, verify oracle |
| `skate_gen/clips/*.tres` | 11 sample standalone Animation clips (all 39 are in the vertical-slice `anim/clips/`) |
| `skate_gen/skate_rig.gd`, `skate_rig_test.tscn`, `verify_clips.gd` | Rig script, minimal test scene, headless verifier |
| `telemetry/*.jsonl` | 3 sample 60 Hz runs: the pink stair rail grind (rev), the Laundromat stairs kickflip, the valley footbridge rail grind. `index.json` lists all 13 showcase runs; the rest are in the vertical-slice `telemetry/` |
| `skate_graph_*.png`, `snags.json`, `vertical_slice_summary.md` | Graph previews, the snag list, and the numbers |

Godot 4.7.2 clean-scratch verification: 39/39 node and 39/39 bone clips loaded, played and seeked to the oracle, and 87/87 method events fired. **0 errors, 0 warnings** (`godot_verify.json`).

## Wiring the library into godot_slice (proposal, your call)

1. Copy `skate_gen/` to `res://skate_gen/`.
2. Under Jules, add the rig from `skate_rig_test.tscn` (you can drop the Skeleton3D unless you adopt `prop_board`):
   `Jules/SkateRig (skate_rig.gd) / RootMotion / {Board / FootSocket_L, FootSocket_R ; Rider}` plus `AnimationPlayer`.
3. Every physics frame in ride mode set `SkateRig.rotation.y = heading`. Clip yaw is relative to heading; +Z is forward.
4. In `_attach_board("ride")`, re-parent the board visual under `SkateRig/RootMotion/Board` with an identity local transform. Stop writing `board.rotation = (pitch, heading, 0)` while a clip drives Board, or blend between the two: the clips already carry the floor pitch on slopes and stairs.
5. AnimationPlayer settings:
   - `root_node = ^".."` (SkateRig)
   - library name `skate_gen`
   - `root_motion_track = ^"RootMotion"`: the mixer extracts root motion, physics keeps moving Jules, and Board/Rider stay rig-local. Read `get_root_motion_position()` only if you want animation-driven translation.
6. Connect `SkateRig.skate_event(name)` to SFX/VFX. Event names: push, crouch, pop, land, grind_start, grind_end, manual_start, manual_end, kickturn/coping_revert, bail:<cause>.
7. `ik_weight` (1 riding, 0.3 flips, 0 bails) and `balance` (−1..1) are animated on SkateRig. Feed them to the foot IK and the grind/manual balance UI.
8. Suggested state → clip mapping:

   | player.gd state | clip(s) |
   |---|---|
   | ride idle | ride_idle / crouch_ride |
   | steer | carve_l / carve_r |
   | push | skate_push_l / skate_push_fast |
   | jump | ollie_charge → ollie_pop → air_hang → air_prep_land |
   | trick keys | kickflip / heelflip / shuvit / grab_* (flips finish ≥ 0.1 s before landing; manifest `level_before_land_s`) |
   | grind | grind_50_balance_l/c/r, blended by `balance` |
   | manual | manual_l/c/r |
   | landing | land_soft / land_heavy (choose by fall speed) |
   | bail | bail_runout → getup_front |
   | board pickup | board_drop_mount (starts at the exact carry pose (0.36, 0.55, 0), rotation x = π/2 from player.gd) |

## Findings from scanning the real data (please review)

1. **Stairs:** all 3 stair sets (Hill Stairs 36 steps, Heights steps 15, Laundromat 12) are collide=false visual steps over one smooth slab. Rolling wheels sit up to one riser below the drawn treads: **0.166 m measured on Hill Stairs**. Either add a visual offset or accept the float/clip look.
2. **Road curbs:** visual-only MultiMesh, 0.11 m tall, no collider. The board rolls straight through them.
3. **Heights terraces are grass** (friction 5.0). 336 of 720 drop runs and the Heights stair runs end STUCK:grass. Decide whether these should be skateable.
4. **5 feature edges are unreachable:**
   - `rail:5` in reverse
   - Heights drops: T2 W edge3, T4 W edge3, T4 E edge0, T4 E edge1
5. **Grinds:** 88 % pass (grind_50). There are 57 MISS:no_grind_lock and 36 STUCK:timeout; see snags.json. `rail:5` has 0 m lateral clearance (an obstacle beside it).
6. **Footbridge:** the deck sits 0.17 m and 0.64 m below the r16 terrain at its two ends, which makes a lip. Valley trail stored y differs from the r16 by up to 3.28 m near the bridge. The trail's max 30 m grade is 0.276 vs the kit's stated 17 %.
7. **Ollie height:** the player.gd ollie (vy 5.4 + 0.05 v) carries about 5 m and peaks about 1.5 m high. Manuals onto 6 m pads only work if you pop around 4 m before the lip. Consider a lower ollie or a pop-timing assist.
8. **Laundromat landing:** only 2.2 × 4 m. Run-ups that start there begin half off the edge (6 CLIP runs).

Suite: 6,864 runs (8 seeds × 3 speed bands), 77.5 % expected-outcome rate. Deterministic: the same seed gives byte-identical telemetry (sha256 `telemetry_hash`).

To regenerate after a level change, run `cd /workspace/shared-tools/skate_pipeline && ./skate-pipe pipeline --out-dir <dir> --k 8 --godot /workspace/gamedev/bin/godot` (about 6 minutes).
