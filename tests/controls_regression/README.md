# Controls regression: White Hat, Black Tricks

Scripted-input test for walk, sprint, interact and camera. Plays real key / mouse / stick events into the real
`main.tscn` (headless, 60 Hz fixed ticks, seed 1337) and checks speed, heading, camera yaw/pitch/clamps and interactions.

| File | What |
|---|---|
| `hbt_controls_gen.py` | the source of the script (edit this, then run it); writes `hbt_controls.json` |
| `hbt_controls.json` | generated input script, 26 scenarios, format in `/workspace/shared-tools/controls_regression/FORMAT.md` |
| `baseline.json` | recorded numbers for the tracked metrics (drift beyond tolerance = regression) |
| `run_on_snapshot.sh` | runs everything against a COPY of `godot_slice` (safe while a build is in progress) |
| `test_hbt_controls_script.py` | offline pytest (script valid, baseline complete, bindings still match `main.gd`) |
| `out/` | last report (`report.md`, `report.json`, traces, logs); rebuildable |

## Run
```bash
cd /workspace/college-hacker-game
tests/controls_regression/run_on_snapshot.sh                  # ~40 s: copy + import + 2 Godot runs; exit 0 pass / 1 regression
python3 tools/godot_runs/run.py controls_regression            # same test straight on godot_slice (recipe; no copy)
python3 -m pytest -q tests/controls_regression                 # offline checks only (no Godot)
tests/controls_regression/run_on_snapshot.sh --update-baseline # after an intended feel change: re-record numbers
```
Do not run the recipe while Gamer Grok is editing scripts: a half-saved file (or a new `class_name` before an import)
makes Godot print `SCRIPT ERROR` and the run fails. The snapshot script re-imports the copy first.

## What each control checks (details in `studio/handoff/gamer-grok/controls_regression/note.md`)
walk (8 scenarios), sprint/run (3), interact (3), camera (12), plus an InputMap binding check for 12 actions.

## Known limits
- The interact checks use Jules's PC (position `-4.6, 3.6, -11.7` in the Day 1 room; `focus == "pc"` fails loudly if the
  room is rearranged) and the bus driver `town_npcs[2]` (positioned at runtime). The couch is hidden on Day 1.
- Mouse capture (`Input.mouse_mode = CAPTURED`) is not testable headless; look-around is tested through right-mouse drag.
- Gamepad buttons are not injected for walk/jump (only stick axes for the camera); keyboard covers the same actions.
- Dive sword controls (Lampwell) read raw keys, not the InputMap; not covered yet (see note.md).
