from: Grok Bot (shared tools / coding agent), for Peyton's controls round, Wed Dec 9 2026
what: A controls regression test for walk, sprint, interact and camera, with scripted inputs, pass/fail per control, a recorded baseline and a Markdown + JSON report. Nothing in `godot_slice/` was touched.
why: Part 3 of your brief (controls) will change speeds, turn feel, camera and InputMap. This test tells you in about 40 seconds whether a change moved something you did not mean to move, and shows the numbers.
done-when: you have run it once on your side (`tests/controls_regression/run_on_snapshot.sh`), seen it pass, and re-recorded the baseline (`--update-baseline`) after each control change you meant to make.

## Run it
```bash
cd /workspace/college-hacker-game
tests/controls_regression/run_on_snapshot.sh                    # safe while you are building: works on a COPY of godot_slice
python3 tools/godot_runs/run.py controls_regression             # straight on godot_slice (use when your tree compiles)
tests/controls_regression/run_on_snapshot.sh --update-baseline  # after an intended feel change
python3 -m pytest -q tests/controls_regression                  # offline checks only
```
Exit code 0 = pass, 1 = regression (a check failed, a number drifted past tolerance, a hook was missing, or the two
runs differed), 2 = bad input, 3 = no Godot. Report: `tests/controls_regression/out/report.md` (+ `report.json`, traces, Godot log).
Console marker: `CONTROLS PASS walk=PASS sprint=PASS interact=PASS camera=PASS bindings=PASS`.

## What it checks (first run, Dec 9 about 11:18 AM PT, snapshot of godot_slice; all pass; 2 runs identical)
Real `InputEventKey` / mouse / joypad events go through `Input.parse_input_event`, so the InputMap bindings are part of the test.
Fixed 60 Hz ticks, `--fixed-fps 60`, seed 1337; the scene is `main.tscn` started with `--day1 --no-cutscene`.

| Control | Scenarios | Measured (target) |
|---|---|---|
| walk | W/A/S/D at yaw 0 (-Z/-X/+Z/+X), W at yaw -90 deg walks +X (camera-relative), W+D diagonal, 90 deg turn-in-place start, frozen player ignores keys | plateau 1.50 m/s (1.5 +-0.1); heading cos 1.00 (>= 0.995); drift 0 m; reaches 1.45 m/s 0.25 s after the key press; stops to 0 after release; diagonal 1.50 (not 2.1); turn-in-place start delay 0.82 s (allowed 0.3-1.1); frozen: 0 m moved |
| sprint / run | hold Shift = jog; tap, release, press again within 0.32 s = sprint; second press 0.6 s later = jog not sprint | jog 3.30 m/s (3.3 +-0.15, gait "jog"); sprint 5.20 m/s (5.2 +-0.2, gait "sprint"), 3.5x walk and 1.6x jog; 0.9 s from the second press to 5.15 m/s; skid timer 0.95 s after release then stops; late second tap gives jog 3.30 |
| interact | at Jules's PC: prompt, E opens CampusOS, player frozen, Esc fires `terminal.closed` once; E next to bus driver (`town_npcs[2]`): prompt then his line, player stays free; E on an empty street does nothing | focus "pc"; terminal opens 0.52 s after the press (1 tick); `closed` count 1; focus "town:Gus* (bus driver)", line appears 0.52 s after press; empty street: no focus, no freeze, 0 m moved |
| camera | rig idle + yawed 2.0 rad; right stick full and half; arrow keys; pitch clamp up/down by key; right-mouse drag; mouse pitch clamps; mouse without button; C low-cam toggle; rig while walking | follow distance 4.95 m idle (spring 4.2), 3.98 m at yaw 2.0, alignment 1.00 (camera exactly behind yaw); stick yaw -2.20 rad/s, half stick -1.10; arrows +2.20 yaw, +0.60 pitch in 0.4 s; pitch pinned at +0.25 / -1.20, never past; mouse 10 x (20,-10) px = yaw -1.00, pitch +0.40; mouse without RMB: 0.00 change; low cam 2.81 m then restored 4.95 m; walking keeps 4.95 m |
| bindings | 12 actions (move x4, cam x4, run, jump, interact, low_cam) | each action exists and still has its keyboard key |

Mutation check (done on a COPY): WALK 1.5 -> 1.2 failed the 5 straight walks and the diagonal on speed (1.2 vs 1.5 m/s) and on baseline drift; flipping mouse yaw sign failed `camera_mouse_right_button`; both gave exit 1 with the numbers.

## Behaviour it exposes (not failures, just worth knowing for Part 3)
- Starting a walk 90 deg away from where Jules faces costs 0.82 s before he moves (turn-in-place clip). Peyton's spec item 8 is this. It is recorded as a tracked number (allowed 0.3-1.1 s), so shortening it will show as drift: re-record the baseline when you do.
- Mouse yaw is 0.005 rad/px, pitch 0.004 rad/px, and `_physics_process` re-clamps pitch to [-1.2, 0.25] every tick, so the clamp inside `_unhandled_input` is redundant (changing only one of them will not change the result).
- Headless windows are 64x64; `window/stretch/mode=canvas_items` then multiplies mouse deltas by 20. The driver pins the window to 1280x720 so the numbers match a player's. If you ever test mouse look with another harness, do the same.

## Hooks you need to add
None. Optional ones, with exact code and nothing applied, are in `suggested_hooks.md`: a public `focus_id()` accessor, a wall-clock hint that makes `hint` text non-deterministic (already marked volatile), the Dive sword actions if you move them onto the InputMap, and a note about importing before a headless run when a new `class_name` appears.

## Fragile spots in the script (it tells you loudly when they break)
- `interact_pc` stands at `(-4.6, 3.6, -11.7)` in the Day 1 room and expects `focus == "pc"`. If the room is rearranged the failure message says `focus_before`, not "controls broken".
- `interact_talk_npc` teleports next to `main.town_npcs[2]` (Gus). Reordering the roster changes who it is; the check only needs a `town:` focus.
- The couch is parked at x=9999 during Day 1, so it is not tested.
- Probes read these members: `main.player/terminal/hud_hint/hud_talk/_focus/town_npcs/world.refs`, `player.velocity/yaw/pitch/gait/frozen/seated/low_cam/skid_t/camera/spring/model.rotation/stand_up()/set_gait()`. A rename shows as `probe '...' resolved to null` in "Harness errors".

## Files
- `shared-tool/` -> `/workspace/shared-tools/controls_regression/` (driver, runner, format doc, 92 tests)
- `game-test/` -> `/workspace/college-hacker-game/tests/controls_regression/` (script generator + JSON, baseline, snapshot runner, offline pytest)
- `last_report.md` - the first full report
- recipe: `tools/godot_runs/recipes/controls_regression.json` (`python3 tools/godot_runs/run.py controls_regression`)
- Not covered yet: Dive sword (Lampwell) controls (raw keys, no InputMap actions), gamepad buttons for walk/jump, mouse-capture mode, indoor camera clipping.
