# controls_regression

Scripted-input regression tests for the controls of any Godot 4 game: walk, sprint, interact, camera (or whatever
you script). You describe key presses, mouse motion and stick deflection on a fixed physics-tick timeline in a JSON
file; a generic Godot driver plays them into the game's real main scene, headless, and records probes every tick;
Python then measures things (speed, heading, camera yaw/pitch, clamps, interaction results), checks them, compares
tracked numbers with a stored baseline, and writes a Markdown + JSON report with PASS/FAIL per control.

Stdlib-only Python 3.9+. Godot 4.x. Never edits the game project. License: MIT (original work, no third-party code).
Built for White Hat, Black Tricks (Godot 4.7); the game-specific script and baseline live in
`/workspace/college-hacker-game/tests/controls_regression/`.

## Files
| File | What |
|---|---|
| `controls_regression.py` | CLI: `validate`, `compile`, `run`, `evaluate`; reports; baseline; determinism check |
| `input_script.py` | the `controls-regression/1` format: load, validate, compile (seconds -> ticks, `repeat` expansion) |
| `evaluate.py` | metric functions, assert ops, baseline drift, InputMap binding checks (pure, pytest-covered) |
| `godot/controls_driver.gd` | generic `SceneTree` driver (`--script`): boots the scene, injects input, samples probes, writes the trace |
| `FORMAT.md` | the script format, ops, metrics, asserts |
| `tests/` | 92 pytest tests, no engine needed (a fake `godot` script stands in) |

## Usage
```bash
cd /workspace/shared-tools/controls_regression
python3 controls_regression.py validate  SCRIPT.json
python3 controls_regression.py run       SCRIPT.json --project /path/to/godot_project \
        --baseline baseline.json --out-dir out --runs 2          # headless; --runs 2 = run twice, traces must be identical
python3 controls_regression.py run ... --update-baseline          # record tracked metrics (old file saved as .bak-<time>)
python3 controls_regression.py run ... --dry-run                  # print the Godot command only
python3 controls_regression.py evaluate  SCRIPT.json out/trace.json   # re-judge a saved trace, no Godot
```
Options: `--godot BIN` (else `$GODOT`, `/workspace/gamedev/bin/godot`, PATH), `--timeout S` (default 300, kills the whole
process group), `--strict-baseline` (a tracked metric without a baseline entry fails), `--windowed --xvfb --lavapipe`
(render with software Vulkan instead of `--headless`), `--force` (with `--update-baseline`: record even if checks failed).

Exit codes: **0** pass | **1** regression (check failed, metric drifted past its tolerance, the harness could not reach a
node/probe/signal, runs differ, Godot died without a trace) | **2** bad input (script, baseline, project, arguments) |
**3** environment (no Godot, no xvfb/lavapipe) | **124** Godot timed out.

Output in `--out-dir`: `report.md`, `report.json` (`controls-report/1`), `trace*.json`, `godot*.log`, `compiled_script.json`.
The console prints one marker line: `CONTROLS PASS walk=PASS sprint=PASS interact=PASS camera=PASS bindings=PASS`.

## How a run works (and why it is deterministic)
1. `godot --headless --path P --fixed-fps 60 --script controls_driver.gd -- <game args> --ctrl-script=... --ctrl-out=...`
   (command built by `godot_headless.build_run_command`; the project is only read).
2. The driver sets `Engine.physics_ticks_per_second`, calls `seed()`, loads `main_scene` unchanged, waits `boot_ticks`.
3. Per scenario: run `setup` ops, settle `pre_ticks`, then per physics tick: **sample** probes, **apply** the events due.
   `--fixed-fps` makes each loop iteration exactly one tick of game time, so the same script gives the same samples.
4. Real events (`InputEventKey`, mouse, joypad) go through `Input.parse_input_event`, so the game's InputMap bindings are
   part of what is tested. `press`/`release` call `Input.action_press` when you want to bypass the keymap.
5. Python judges the trace. `--runs 2` runs Godot twice and compares a hash of every sample (probes marked
   `"volatile": true`, e.g. wall-clock UI text, are excluded).

## Writing a script for a new game
1. List the probes: where is the player, its velocity, camera yaw/pitch, the interaction prompt (`FORMAT.md`).
2. One scenario per behaviour; keep each 1-5 s. Teleport/reset in `setup` so scenarios do not depend on each other.
3. Put the *physics* you care about in asserts with `ref` so retuning one number does not break unrelated checks.
4. Mark stable numbers `"track": true`; run once with `--update-baseline`; commit `baseline.json`.
5. Headless gotcha handled for you: with `window/stretch/mode=canvas_items` the tiny headless window multiplies mouse
   deltas (20x here). Set `"window_size"` to the game's real size.

## Tests
```bash
python3 -m pytest -q -p no:cacheprovider        # 92 tests, ~2 s; also run by /workspace/shared-tools/run_all_tests.sh
```
