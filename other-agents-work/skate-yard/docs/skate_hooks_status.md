# Skate hooks status: grounded ollie, wall-bail retune, skate telemetry/events, SkateClipPlayer

Wed Dec 9, 2026, ~10:57 PM PT · Gamer Grok · item 2 of Peyton/Issac's Dec 9 9:43 PM approval of
`studio/design-research/ARCADE_AI_AND_SKATE_PIPELINE_DEC9.md` (handoff `studio/handoff/gamer-grok/arcade_and_skate_spec/note.md`,
skate hooks 7, 8, 12 + the two physics flags). Backup first: `../godot_slice.bak-2026-12-09-skate-hooks.tgz` (no `.godot`, no `logs`).
Not done here (next): hook 9 collider exporter, hook 10 skate bridge actions (`skate_setup`, `telemetry`, `probe`, `height_at`),
hook 11 `--skate-lab` scene. `obs` / `obs_hash` are unchanged (snapshot is not in the bridge observation yet).

## Physics retune (scripts/player.gd)
| Flag | Before | After | Measured (60 Hz, skate_hooks_check.gd) |
|---|---|---|---|
| Ollie pop | `5.4 + 0.05*speed` m/s (apex ~1.49 m standing, ~1.71 m at 8 m/s) | `OLLIE 3.4 + OLLIE_SPEED 0.06*speed` (`ollie_v()`) | **0.618 m** standing, **0.805 m** at 8.2 m/s |
| Pop out of a grind | flat 4.6 m/s (~1.08 m) | same `ollie_v(speed)` | 0.686 m above the rail at ~6 m/s |
| Wall bail | total horizontal speed > **6.5** m/s, wall within ~53° of head-on | speed **into** the wall (normal component) > **7.0** m/s (`WALL_BAIL_IMPACT`), same cone; contacts < 6 cm above the feet (`WALL_LIP`, seams) never bail | 5.7 % slope: coast 43.5 s → 6.36 m/s, push 8 s then coast (max 10.5 m/s, 21.9 s above 6.5): **0 wall-like contacts, 0 bails**; wall at the bottom hit at 7.13 m/s → slows to 1.8 m/s, no bail (old rule: bail). Flat wall: 6.9 m/s head-on no bail, 8.0 head-on bail(wall), 9.0 at 52° no bail |
| Landing check | `_land()` was gated on `not _was_floor`, but `_was_floor` is refreshed right after `move_and_slide()`, so it was already true next tick: **drop / sideways bails and ollie scoring never ran** | `_airborne` flag set at pop / grind exit / rolling off an edge; `_land()` runs on the first grounded tick | drop (6 m roll-off) → bail(drop); 90° landing → bail(sideways); trick text "Ollie (0.7s air)" now appears |
| Roll-off take-off height | stale (last ollie's `_takeoff_y`) | reset when he rolls off an edge | drop bail measured from the real edge |
| Friction | `0.22` unless `grass` (5.0) | `SURFACE_FRICTION` table: paved 0.22, grass 5.0 (unchanged) + [O] dirt 1.2, gravel 0.9, mud 6.0 (nothing tags these yet) | paved/grass identical |

Grind reach is unchanged (rail within -0.35..+0.55 m of the feet): with a 0.62-0.80 m apex every plaza rail (0.4-0.55 m), ledge (0.25-0.6 m)
and the 0.6-0.9 m Hill Stairs rails are still catchable; the town `--smoke` board checks (ollie > 0.4 m, grind, manual, bail) pass.

## Telemetry and events (scripts/player.gd)
- `player.skate_snapshot() -> {pos, vel, speed, heading, state, board, surface, floor_normal, wheels[4]{id, grounded, pos, n, ground_y?}, grinding{kind,dist,len}|{}, manual, manual_t, air_t, takeoff_y, trick_text, clip}`.
  `state` = ride | air | manual | grind | bail | carry | ground | none. Off the board: 4 wheels, `grounded:false`, `pos/n: null`.
- Wheel rays: 4 per physics tick while riding (also in grinds), board space `(±0.09, 0.04, ±0.28)`, ray +0.30 / -0.45 m, layer 1, grounded = gap -0.12..0.08 m. Read-only (no feel change); `player.wheels` holds the latest.
- `signal skate_event(kind, info)` + `player.skate_events` (last 64). Every event has `seq, kind, t_ms (SimTime), pos`.
  `pop {from: ground|grind, vy, speed}`, `land {air_t, fall, from, spin_deg, switch, speed}`, `grind_start {kind, len, speed}`, `grind_end {kind, dist, why: end|pop|steer_off|bail|dismount|water|reset}`,
  `manual_start {speed}`, `manual_end {t, why: released|timeout|ollie|bail|dismount}`, `bail {cause, why, speed}`.
- Bail causes: `wall` (impact rule; also scripted "...curb"), `drop` (fall > 4.5 m), `sideways` (65-125° off), `off_rail` (sideways landing after leaving a grind),
  `stairs` (drop/sideways onto a collider with `surface` meta `"stairs"`: **reserved, no town collider has that tag yet**), `forced` (scripted `bail("...")` such as the smoke test).
  `bail(why, cause := "")` keeps the old one-argument call working.

## SkateClipPlayer (scripts/skate_clip_player.gd, owned by HeroModel for Jules) — Option 1 (AnimationPlayer only)
- `setup(ap, hero, manifest = "res://assets/characters/skate/skate_clips.json") -> int` loads listed `Animation` resources into the hero's AnimationPlayer under library `skate`.
  Rejects (with a reason in `errors`) missing files, non-Animations, empty clips and clips whose tracks resolve nowhere on the rig; filters by `heroes`.
- `play_trick(name, params) -> bool` (also `HeroModel.play_trick`); `params.speed_scale` or the clip's `scale_by {param, ref, mode, min, max}` (e.g. pop `vy` → playback speed).
- `tick(delta)`, `is_playing()`, `current()`, `stop()`, `names()`, `has_trick()`.
- `skate_pose(delta, crouch, lean, push)` is still the outer call: a playing baked clip owns the base pose, then the same crouch / lean / arm / face overlays apply; when the clip ends it blends back to `jules_skate_push`. `clear_skate_pose()` and `bail()` stop clips.
- The player sends `ollie` (pop), `land`, `manual`, `grind_50` / `grind_5050_ledge`. **No clips are baked yet and there is no `skate_clips.json`, so today everything is the old procedural pose.** Format: `assets/characters/skate/skate_clips.example.json` + `README.md`. Low quality / web (PersonModel) has no clip player: procedural only.

## Answers for Peyton / Codet (note.md "Things I need from you")
1. **Trail dirt vs grass:** `_surface_below()` casts 0.4 m up → 0.5 m down and reads the collider's `surface` meta, default `"paved"`. Only the town's base lawn box and the Heights blocks are tagged `"grass"` (friction 5.0). Codet's valley `HeightMapShape3D` body, the Cedar Ridge ground box and the College Hill trail ramp have **no tag, so trail dirt reads as `paved` (friction 0.22) and is fully rollable** — the opposite of the spec's worry. Fix path: tag the valley trail body/cells with `surface="dirt"` (now 1.2 m/s², [O]) — 5.7 % trail would then not roll on its own; 17 % would top out near 7.4 m/s.
2. **OLLIE:** old `5.4 + 0.05·v` (g = 9.81) → ~1.49 m standing / ~1.71 m at 8 m/s, not intentional. New `3.4 + 0.06·v` → measured 0.618 m standing, 0.805 m at 8.2 m/s; grind pop 0.686 m.
3. **Physics engine:** `project.godot` has no `physics/3d/physics_engine` line, so it is `DEFAULT`, which in Godot 4.7.2 is **GodotPhysics3D** (4.7 docs: "DEFAULT is currently equivalent to GodotPhysics3D"; Jolt is only pre-selected for projects *created* in 4.6+). Gravity 9.81, 60 ticks. Determinism here: two fresh processes produced byte-identical check logs (trajectories, event hash, loose-board RigidBody rest position after a seeded bail, diff 0.000000 m), and Day 1 / Day 2 replays are identical. That is same binary, same box, single-threaded headless; cross-machine / cross-build ragdoll determinism is **not** verified, so the plan to bake bails to animation stands. Switching to Jolt would be a separate, tested change (slopes, floor snap and the loose board would all need re-checking).

## Verification (Dec 9, 22:45-22:57 PM PT, this box, Godot 4.7.2; ports 19121-19126, nobody else's processes touched)
| Check | Result |
|---|---|
| `tools/agent_client/skate_hooks_check.gd` (2 fresh processes in parallel) | **SKATE_HOOKS_CHECK PASS 29/29** both; logs identical (`logs/agent_runs/skate_hooks/run_a.log`, `run_b.log`) |
| `--smoke` | SMOKE OK (board: drop in, push, coast, ollie, grind, manual, bail, carry all pass), PHASE1_SMOKE OK, ARCADE_SMOKE OK |
| `hbt_checks.py --with-godot` | game 100, campusos 332, choicescript 30, godot_runs 49 passed, godot PASSED; drift WARNING (pre-existing) |
| `controls_regression` (snapshot) | CONTROLS PASS (walk, sprint, interact, camera, bindings) |
| `play_day1.py` / `play_day2.py` seed 1 | 62 / 100 steps, 0 errors; Day 2 combat unchanged (attack 28 / parry 17, 13 parried, 13 perfect) |
| `replay_check.py` Day 1 / Day 2 | **REPLAY_IDENTICAL / REPLAY_IDENTICAL** |

Run it: `godot --headless --fixed-fps 60 --path . -s res://tools/agent_client/skate_hooks_check.gd`

## Feel changes to flag for Issac / Graphy 2
- Ollie is ~0.6-0.8 m instead of ~1.5-1.7 m (asked for). Grind pop-out matches.
- Landings now actually run: big drops (> 4.5 m) and 65-125° sideways landings bail as the code always intended, and "Ollie (0.7s air)" scores show.
- Wall bails need a harder, more head-on hit (into-wall speed > 7 m/s).
