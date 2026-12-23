# skate-pipe — seeded skate path testing + deterministic Godot animation

Original, MIT-licensed tooling for *White Hat, Black Tricks* (design doc:
`studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md` §4). It reads the game's real geometry
**read-only** — `godot_slice/scripts/town_data.gd` (+ `town_builder.gd`, `world_builder.gd`,
`art_direction.gd`) for Harbor End, and the world kit (`valley_heightmap.r16`, `heightmap_meta.json`,
`terrain_masks.png`, `features.json`, `props/*.glb` colliders) for the valley — and produces:

| stage | module | output |
|---|---|---|
| S0 scan | `skatepipe/scanner.py` | `scan.json` (`skate_scan/1`): flats, banks/slopes, stair sets, rails, ledges, curbs, drops, cliffs, manual pads, hazards, prop-collider classes, sources + sha256 |
| S1 graph | `skatepipe/graph.py` | `skate_graph.json` (`skate_graph/1`): directed edges `roll / bank / grind / stairs / stairs_roll / gap / drop / curb_hop / manual / bridge / carry` with cost, grades, terminal speed, min speed, clearance; reachability flood fill from spawn; `skate_graph_<domain>.png` previews |
| S2/S3 run | `skatepipe/runner.py` | seeded 60 Hz maneuver suite (`player.gd` constants mirrored, not imported) → `runs.jsonl`, `skate_report.json` (`skate_report/1`), `snags.json`, per-tick telemetry JSONL (`skate_telemetry/1`) |
| S4 anim | `skatepipe/anim_gen.py` | Godot 4.7 `Animation` `.tres` clips, `skate_gen.tres` (node tracks) + `skate_gen_bone.tres` (`prop_board` bone) `AnimationLibrary`, `contacts/*.contacts.json`, `skate_clips.json` manifest with fit checks + verify oracle |

Nothing in `godot_slice/` is modified; outputs go only where `--out` / `--out-dir` point.

## Quick start

```bash
cd /workspace/shared-tools/skate_pipeline
./skate-pipe pipeline --out-dir /tmp/skate --k 8                 # everything (≈5 min, real data)
./skate-pipe pipeline --out-dir /tmp/skate --k 2 --bands med \
    --godot /workspace/gamedev/bin/godot                         # + clean-scratch Godot verification
python3 -m pytest -q tests                                        # 55 tests, ~12 s
```

Stage by stage:

```bash
./skate-pipe scan        --out scan.json [--slice DIR] [--kit DIR] [--thresholds skate_scan_thresholds.yaml]
./skate-pipe graph       --scan scan.json --out skate_graph.json --preview-dir .
./skate-pipe run         --scan scan.json --graph skate_graph.json --out-dir run \
                         --k 8 --bands slow,med,fast [--kinds grind,gap] [--domains harbor_end] [--telemetry showcase|all|none] [--fail-under 0.8]
./skate-pipe export-anim --scan scan.json --telemetry run/telemetry --out-dir run/anim --report run/skate_report.json
./skate-pipe verify-godot --anim run/anim --godot /workspace/gamedev/bin/godot [--scratch /tmp/skate_gen_verify]
```

Exit codes: **0** ok · **1** ran but failed a gate (`--fail-under`, Godot verification failed, no clips) · **2** bad input
(missing paths, unknown band/kind, bad `--k`, unparsable JSON). `verify-godot` refuses to start while another Godot
process is running (shared box) unless `--force`.

Requirements: Python 3.10+, numpy, Pillow (previews / masks); PyYAML optional (flat fallback parser built in); pytest for tests.

## S0 — scanner

* **Harbor End**: oriented-box / slab collision proxy built from `TownData` (platforms, ramps, stairs, buildings,
  depot pillars, ledges, rails, quarter pipes, containers) plus literal `route.add(...)` edges in `town_builder.gd`
  and the laundromat stairs in `world_builder.gd`. Platform edges are classified by step height against the ground
  beneath (`curb` 0.08–0.25 m, `ledge` 0.30–0.65 m, `drop` above, `cliff` beyond the bail height). Road curbs are
  reported as `collide: false` (`town_builder.gd` builds them as a visual-only MultiMesh).
* **Stairs**: the visible steps are `collide=false`; the collider is one smooth slab. Each `stair_set` carries
  `collision_profile: smooth_slab` and `visual_vs_collision_max_gap` (= one riser).
* **Valley**: r16 decoded per `heightmap_meta.json` (bilinear `height_at`, central-difference `normal_at`, grade +
  curvature grids), terrain masks for surface class, trail/road polylines cut into segments with 2 m / 6 m / 30 m
  window grades (rollability uses the 30 m window — the 2 m r16 noise would otherwise flag the whole trail), the
  footbridge `.glb` collider nodes placed exactly as `harbor_valley_world.gd` does (deck = manual pad, rails = grind
  rails), lamp poles as hazards, and every prop's `_col-convcolonly` nodes classified (rail / ledge / box / wall).
* Thresholds live in `skate_scan_thresholds.yaml` (flat keys).

## S1 — graph

Nodes: waypoints from `GRAPH_NODES` (doors into buildings skipped), spawn, spots, feature entry/exit pairs.
Edges are sampled every metre against the proxy (climb tolerance 0.7·step on slabs, seam allowance on boxes),
an unrollable path with a drop ≤ 4.5 m becomes `carry`. Grinds get both directions when |slope| ≤ 0.15; gaps get
`min_speed` from the ollie arc (`vy = 5.4 + 0.05 v`); every edge gets `terminal_speed = √((g sinθ − 0.22)/0.008)`
and `clearance` (`lateral_left_m / lateral_right_m / lateral_min_m`, ladder-probed to 3 m, plus the feature's
`end_clearance_m` / `landing_clearance_m`). `reachability` floods from `spawn` and lists unreachable feature edges.

## S2/S3 — runner + telemetry

`seed = sha256(world_version | edge | maneuver | band | k)`; `world_version` hashes the source file names + sha256
(content-addressed, path-independent). Jitter per design doc: lateral ±0.3 m, speed ±10 %, heading ±5°, pop ±60 ms.
Bands slow / med / fast = 0.75 / 1.0 / 1.25 × the edge's base speed. Maneuvers by edge kind:
grind → `grind_50`, `grind_board` · gap → `stair_gap`, `kickflip` · drop → `curb_drop`, `ollie`, `bail_forced` ·
`curb_hop` · `manual` · quarter pipe → `bank_ride` · ramps → `cruise` · valley banks → `carve` · bridge → `cruise`, `manual` ·
stairs → `stair_roll`.

Outcomes: `PASS`, `SLOW`, `SNAG`, `CLIP`, `FLOAT`, `BAIL(cause)`, `STUCK(grass|wall|no_progress|timeout)`, `MISS`, `SHORT`.
`pass_rate` counts PASS plus BAIL on `bail_forced` (its designed outcome).

Telemetry: one JSON object per tick (60 Hz), keys include `t, tick, location, velocity, speed, heading,
surface_normal (unit), grade, surface, surface_tag, contact_points {wheel_fl, wheel_fr, wheel_rl, wheel_rr,
truck_front, truck_rear, deck, foot_l, foot_r}, wheels [{id, grounded, pos, n, gap}], feet, pelvis_y,
state (ride|air|grind|bail), phase, board {yaw, pitch, roll, flip, quat}, rider {lean, ...}, ik_weight, input,
events, clearance, obs_hash`; the run result carries `telemetry_hash` (same seed ⇒ byte-identical telemetry).

## S4 — animation (AnimationPlayer-first)

Rig convention (also in `godot/skate_rig_test.tscn`):

```
SkateRig (skate_rig.gd: ik_weight, balance, _on_skate_event(name))
└─ RootMotion                position_3d + rotation_3d: root path relative to clip start (+Z = start heading)
    ├─ Board                 position_3d (pivot lift) + rotation_3d (pitch, roll, flip, yaw vs heading)
    │   ├─ FootSocket_L      position_3d (front foot, regular stance; +12 cm during flips)
    │   └─ FootSocket_R      position_3d (rear foot)
    ├─ Rider                 position_3d (pelvis offset) + rotation_3d (lean)
    └─ Skeleton3D            bone "prop_board" (bone library only)
tracks on "." : value ik_weight, value balance, method _on_skate_event
```

| target | node library `skate_gen` | bone library `skate_gen_bone` |
|---|---|---|
| root | `RootMotion` | `RootMotion` |
| board | `RootMotion/Board` | `RootMotion/Skeleton3D:prop_board` |
| feet | `RootMotion/Board/FootSocket_L` / `_R` | same |
| rider | `RootMotion/Rider` | same |
| rig values / events | `.:ik_weight`, `.:balance`, `.` (method) | same |

Clips: the 26 starter names from WORLD_ART §3.5 (`ride_idle … board_drop_mount`, built from real run telemetry
plus authored offsets) and one `sig_<feature>_<maneuver>_<band>` signature clip per showcase run (full run, root
motion, validity envelope). 30 Hz keys plus both ticks around every discontinuity (grind snap, landing, manual
pivot, bail) so linear interpolation never smears a snap. Loop clips are blended into their first key over the last
25 %. Coincident method keys are spread 1 ms apart (Godot keeps one method key per time). Numbers are written with
5 decimals, never scientific notation; files are byte-deterministic.

Fit check (§4.7) replays each root-motion clip at 60 Hz against the proxy: float > 3 cm for > 0.3 s, clip > 2 cm,
foot-socket error > 2 cm, pelvis-floor, event timing ≤ 2 ticks, plus the visual-stairs gap on slab stairs.

In game: set `AnimationPlayer.root_motion_track = ^"RootMotion"` so the mixer extracts root motion (physics keeps
driving the player) and Board / Rider stay rig-local. See the hand-off note in
`studio/handoff/gamer-grok/skate_pipeline/note.md`.

## Tests

`tests/` (pytest): scanner classes (flat, curb, ledge, drop, stair slab, rail, visual curb, synthetic r16 slope,
real r16 decode), graph connectivity / costs / gap physics / previews / real reachability, seeding and
determinism (in-process and fresh interpreter with a different `PYTHONHASHSEED`), telemetry invariants, `.tres`
structure / parsing / determinism / loop seams / method keys / library structure / 26 starter clips, CLI stages
and exit codes. `tests/fixtures/mini_slice` is a synthetic town in the `town_data.gd` layout.

## License

MIT — see `LICENSE`. All code and generated data are original.
