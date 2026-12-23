# Skatepark status: Cafe Row Skatepark + skateboard physics pass 1

Sat Dec 12, 2026 · Gamer Grok · Issac's new top priority ("moving around town"). Backup first: `../godot_slice.bak-2026-12-12-skatepark.tgz`. Nothing pushed or published.
Research used (Peyton): `docs/research/SKATEPARK_MECHANICS_BULLY_THPS_DEC12.md` (in the repo root `docs/`), handoff `studio/handoff/gamer-grok/SKATEPARK_RESEARCH_HANDOFF_DEC12.md`.

## What's built
- **The park** (`scripts/skatepark/skatepark.gd`, `scenes/skatepark/skatepark.tscn`): a separately loaded area on the Interiors system. Door "Cafe Row Skatepark" on Front St at x 40 (gap east of Harbor Pawn), always open, **keeps your board on** (new `keep_board` / `always` / `exit_hint` door fields in `interiors.gd`). Exit gate at the south end of the lot.
- Greybox features, all with real collision (closed prisms with trimesh collision; the bowl is a height-grid trimesh in a hole in the slab): kicker (2 m long, 0.6 m high), funbox (0.7 m), quarter pipe (R 3 m, 82°, 2.6 m high, 2.5 m deck), half-pipe (two quarter pipes, 8 m flat), bowl (14 x 10 m at the lip, 2 m deep, R 2.5 m transitions), 12 m flat rail (0.55 m), stair set (5 steps, tagged "stairs") with a down rail, a low manual pad, fence, 4 lamps.
- **Skate physics** (`scripts/player.gd`, only when `park_mode` is on, so the town ride is untouched): floor_max_angle 86° while riding, velocity along the surface tangent, slope gravity along the real tangent, board + rider aligned to the surface normal, a **revert** (turn round) when you stall facing up a transition, ollie pops along the surface normal, ground speed carries into the landing slope, walls bail by speed into the wall (> 6 m/s) but transitions never count as walls.
- **Landing check:** the board's nose pitch eases to the surface under it (4 rad/s); forward/back in the air tilts it off. Land within 38° of the surface or bail (`landing`). A flip still running at touchdown bails (`unfinished_trick`). Ollie pressed up to 120 ms before touchdown fires on touchdown (buffer).
- **Tricks:** Z in the air = kickflip (heelflip with right held), 0.5 s, 200/220 pts. A/D in the air spins 180s. X (hold, release before landing) = Indy grab, 60 + 100/s. Combo list + multiplier (x number of tricks), banks after 1.6 s rolling; a bail clears it. Grinds add to the combo.
- **Grind + balance:** snap needs the rail within 0.45 m, approach within 35°, speed ≥ 2.5 m/s, not mid-flip. Balance meter (-1..1, bar on the HUD) drifts away from centre (0.5/s, 1.0/s after 1.5 s, seeded noise); counter with A/D (stronger than 0.85 steers off the rail, so lean gently). |b| ≥ 1 bails (`balance`).
- **Bails:** new causes `landing`, `unfinished_trick`, `balance` (+ the old ones). Rider drops off in a procedural ragdoll-lite tumble (launch with flips scaled by speed, impact bounce, lie, push up), 1.8 s, then in the park he is **back on the board** automatically. Outside the park the old "[E] grab your board" flow stays (same timing, new tumble).
- HUD (park only): score, current combo with multiplier, grind balance bar.

## Controls
Existing: W/S push-brake, A/D carve, Space ollie, Ctrl manual, Q board on/off, E door. New: **Z flip trick (air)**, **X grab (air, hold)**; gamepad RT = flip, LT = grab (added to `InputConfig.DEFAULTS` and `main.setup_input`, rebindable). Touch controls do not have the new buttons yet.

## Results (Dec 12, 4:10-4:24 PM PT, Godot 4.7.2, this box)
| Check | Result |
|---|---|
| `tools/skatepark_check.gd` (headless, 3 runs) | **PASS 24/24**, SKATEPARK_HASH `c2086da2bfada28d32f18b6e54a75383` identical every run (30 events) |
| `tools/skatepark_door_check.gd` (real main scene: gate prompt, enter with board, exit) | **PASS 7/7** |
| `tools/loop_check.gd -- --loop` | **PASS 71/71, LOOP_HASH e3ebedc6a62d512496a9c32718a8a3fe (unchanged)**; `--day1` guard 4/4 |
| traffic_check | PASS 54/54 (hash 5c827df5eae94bfdde301d03dec885b6) |
| pedestrian_check | PASS 15/15 (hash 0cc85b2533904b6906153397daea0b7e) |
| touch_controls_check | PASS 57/57 |
| controls_regression | PASS (walk, sprint, interact, camera, bindings) |
| skate_hooks_check (Dec 9 town skate) | PASS 29/29 |
| play_day1 / play_day2 (seed 1) | 62 steps / 100 steps, 0 errors |
| replay_check Day 1 / Day 2 (2 copies each) | REPLAY_IDENTICAL / REPLAY_IDENTICAL |
Not re-run this pass: `hbt_checks.py --with-godot`, Marlow/Dez character tests.

skatepark_check covers: bowl ride (peak 1.7 m up the wall, board vs normal dot ≥ 0.93, revert, no bail), quarter pipe air (peak 2.9 m, clean land), ollie (apex 0.73 m), ollie + kickflip + grab combo (banks, score 300), 180, forced bad landing (bail landing), unfinished flip (bail unfinished_trick), wall hit at 9 m/s (bail wall) and a 2.5 m/s bump (no bail), rail grind held with the balance countered (118 ticks, max |b| 0.11) and with no input (bail balance), every bail ends with the rider back on the board and the combo cleared.

## Stills
`renders/skatepark/skatepark_01_overview.png` … `_07_bail_lying.png` (JPEG copies in `/workspace/loop_share/`). Re-render: `xvfb-run -a godot --path . --fixed-fps 60 -s res://tools/skatepark_stills.gd`.

## Known limits / next
- Greybox only; the bail tumble moves the whole body (no limb flail, no `PhysicalBoneSimulator3D` ragdoll yet), grab has no pose, flips don't roll the rider's feet.
- Not in this pass (from Peyton's build order): **ollie charge** (crouch-release up to 400 ms), **manuals in the park + revert-to-manual links**, **lip stalls / coping**, **vert-air camera pull-back / skate camera**, `skate_gen` clips, pumping, touch buttons for flip/grab, trick tree beyond flip/heelflip/grab (shuvit, varials), late-ollie assist, the bowl has no coping rail, collectibles/secrets.
- The balance meter needs gentle taps (full stick steers off); tune the drift 0.5/1.0 and 2.2 counter by feel.
- Landing assist: the rider auto-levels to the surface, so most bad landings come from tilting the board, a spin that isn't finished, or a flip that isn't finished. Tolerance `LAND_TOL_DEG` 38 is a first guess.
- The scripted walk in loop_check and the town ride are unchanged; park_mode off means the Dec 9 skate numbers still apply in town.

---
# Pass 2 (Dec 12, ~4:30 PM PT on): charge, manuals + reverts, lip stalls, camera
Backup first: `../godot_slice.bak-2026-12-12-skatepark2.tgz`. Order: 1 ollie charge, 2 manuals + reverts, 3 lip stalls, 4 camera.

## 1. Ollie charge (done) - skatepark_check 29/29, hash 65675e19752fa287656382c662dc7ad1 (2 runs)
- In the park, hold Space = crouch, the pop fires **on release**. Charge caps at 0.4 s. Pop = `ollie_v(speed) x lerp(0.8, 1.1, charge/0.4)` along the surface normal. At 5 m/s: tap apex 0.50 m, 0.2 s hold 0.66 m, full 0.87 m (measured). The rider crouches deeper while charging. The pop event carries `charge`.
- The 120 ms landing buffer stays: Space pressed in the last 120 ms of a fall pops on touchdown (a tap-sized pop; the held button is ignored until released so it doesn't double fire). Checked: pops == 2 with a land between.
- Town ride unchanged (press = pop, same as Dec 9).

## 2. Manuals and reverts in the park (done) - skatepark_check 36/36, hash 398627c8df0efc13501977eb0387a8bd (2 runs)
- **Manual (Ctrl)** now has its own balance meter (forward/back; counter with W/S, a W/S tap is enough, braking is off during a manual). It leans away from centre at 0.6/s (1.1/s after 2 s), |b| >= 1 bails (cause `balance`), runs up to 10 s. The HUD bar shows MANUAL / GRIND with the right meter. A manual longer than 0.6 s joins the combo as "Manual" (40 pts/s) and **keeps the combo alive** while it lasts (checked: Ollie then a 2.3 s manual, no bank in between, banks after).
- **Revert:** land on a transition (floor tilted more than ~25 deg) and tap Ctrl within 150 ms (or just before): the rider pivots 180, keeps 92 % of the speed, adds "Revert" (40 pts) to the combo; holding Ctrl through it rolls into a manual after 0.4 s. A stall on a transition (rolling back in) is a free revert (25 pts if a combo is running). Riding a transition keeps the combo alive too.

## 3. Lip stalls (done) - skatepark_check 47/47 at this point, hash b2af32d71e0a39669fba01f015f3988c
- Coping is registered as route edges of kind "lip" (with a "down" direction) on the quarter pipe, both half-pipe walls and the four straight sides of the bowl (7 edges). A visible steel coping bar sits on each, which is the bowl coping rail.
- **X (grab)** while the board is within 0.5 m (flat) of a lip edge and within -0.4..+0.5 m of its height, facing the lip within ~20 deg, with vertical speed between -0.6 and +3.2 m/s: the rider catches the lip. Hold limit 1.5 s (bail cause `lip_overhold`). Balance meter (LIP bar) drifts at 0.5/s, then 1.0/s after 0.8 s, with +/-0.25 noise; W/S counters at 2.2/s; |b| >= 1 bails (cause `balance`).
- Release X (or press Space) to drop in: the rider turns to face down the transition and rolls in at 2.5 m/s; the landing check reads the slope below (diagonal ray). "Lip stall" (100 + 120 per second held) joins the combo, and the combo stays alive during the stall. 0.8 s lip cooldown after.
- Sweeps over entry speed showed catches succeed over a wide band on all three (test speeds: quarter 8.2, half-pipe 7.8, bowl 7.4 m/s); the exact band was not tabulated.

## 4. Skate camera (done) - skatepark_check 51/51, hash b1a99fdadc5b07956d3e2454e53a93fe (2 identical runs)
- Park only (`player.gd _update_cam`): arm length 4.5 -> 5.4 m and fov 60 -> 68 with speed (measured standing 60.0 / 4.50, 9 m/s 66.5 / 5.24). In the air (after 0.12 s) the arm pulls back another 0.9 m (1.6 m after 0.6 s), +0.2 m height, +2 fov, tilt up 0.16 rad (measured arm 4.92 -> 5.70, tilt 0.13). Look-ahead up to 1.5 m along the velocity, smoothed over 0.3 s. Yaw eases to the heading at 2.5/s once the camera stick has been idle 0.25 s. Below y=-0.5 (pit) it is 0.45 m higher and 0.3 m longer.
- Walls: the existing SpringArm3D hit logic (same idea as agent_views.gd: pull in at once on a hit, ease back out). New: when a wall or the pit rim squeezes the arm, the pivot lifts over it (0.3 x squeeze, smoothed) instead of crowding Jules.
- Checked: zero frames with the camera inside geometry in the scripted bowl run, half-pipe run and quarter-pipe air run.
- The rider now leans into transitions (55 % of the surface tilt) instead of standing square on a wall; the board still follows the exact normal.

## Pass 2 results (Dec 12, 2026, 16:37-16:49 PT)
| check | result |
|---|---|
| skatepark_check | PASS 51/51, SKATEPARK_HASH b1a99fdadc5b07956d3e2454e53a93fe (2 identical runs) |
| skatepark_door_check | PASS 7/7 (edges0 + 9) |
| loop_check | PASS 71/71, LOOP_HASH e3ebedc6a62d512496a9c32718a8a3fe (unchanged) |
| loop_check day1 | PASS 4/4 |
| traffic | PASS 54/54 |
| pedestrians | PASS 15/15 |
| touch | PASS 57/57 |
| skate_hooks | PASS 29/29 |
| controls | PASS (walk, sprint, interact, camera, bindings) |
| day1 agent run | 62 steps, replay REPLAY_IDENTICAL |
| day2 agent run | 100 steps, 0 errors, replay REPLAY_IDENTICAL |

## Controls (park)
- Space: tap = normal ollie; hold up to 0.4 s = charge, the pop fires on release, height x0.8..x1.1 with charge. 120 ms landing buffer kept (a buffered pop is a tap).
- Ctrl: manual (own balance meter, W/S counters). Tap Ctrl within 0.15 s of landing off a transition = revert (combo continues).
- X: grab in air / lip stall near coping (W/S balance). Z: flip. A/D: grind balance.
- Gamepad: RT = flip, LT = grab.

## Stills
renders/skatepark/skatepark_08_lip_stall.png, _09_cam_bowl.png, _10_cam_air.png, _11_manual.png (JPEG copies in /workspace/loop_share/).

## Known limits
- Greybox rider: whole-body tumble, no limb ragdoll; no grab pose.
- Touch buttons for flip / grab / lip are missing.
- No shuvit or varial.
- No vert-air camera special case beyond the air pull-back; the camera sits fairly high in the bowl pit and the rider reads small there.
- Balance numbers are first-guess tuning.
- Ctrl tap = revert is my own mapping, not a separate button.
- hbt_checks not re-run.
