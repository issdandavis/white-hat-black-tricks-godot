# godot_headless

Launch a Godot 4 project headless (optionally under `xvfb-run`, optionally with software Vulkan) with
input validation, a hard timeout that kills the whole process group, a saved log, and structured parsing of marker lines
such as `BENCH {json}`, `BENCH_CAMPUS ... mean=126.4ms`, `SMOKE OK ...`. It replaces the copy-pasted shell scripts in
`/workspace/gamer_grok_tools/*.sh` (hard-coded paths, `timeout ... | grep`, no failure reporting). It never edits the project.
Python 3.9+, stdlib only.

Godot binary lookup: `--godot` > `$GODOT` > `/workspace/gamedev/bin/godot` > `godot`/`godot4` on PATH.

## Usage
```bash
cd /workspace/shared-tools/godot_headless
python3 godot_headless.py doctor                       # godot version, xvfb-run, ffmpeg, lavapipe ICD

# same thing as Gamer Grok's bench script, but with validation, timeout, log and JSON:
python3 godot_headless.py run --project /workspace/college-hacker-game/godot_slice \
    --scene res://scenes/main.tscn --xvfb --lavapipe --rendering-driver vulkan \
    --timeout 1200 --marker BENCH --require-marker --log /tmp/bench.log --json \
    -- --bench --quality=medium                         # everything after -- goes to the game

python3 godot_headless.py run ... --dry-run -- ...      # print the exact command, run nothing
python3 godot_headless.py export --project DIR --preset Web --out /path/web-export/index.html
python3 godot_headless.py parse /workspace/gamer_grok_tools/v8_bench.log --marker BENCH_CAMPUS
```
```python
import sys; sys.path.insert(0, "/workspace/shared-tools/godot_headless")
import godot_headless as gh
recs = gh.parse_markers(open(log).read(), ["BENCH", "SMOKE"])   # [{marker, line, json?, fields}]
```
Exit codes: `0` ok · `1` Godot failed (or export produced no file) · `2` bad input (missing project.godot, scene not `res://*.tscn`
or absent, unknown export preset, bad resolution) · `3` environment (no Godot / xvfb / lavapipe) · `5` `--require-marker` and none seen · `124` timeout.

## Tests
`python3 -m pytest -q` (uses a fake `godot` shell script; no real engine launched, includes a process-group-kill test).

## Recipe runner

`recipe_runner.py` runs a JSON recipe of steps (`godot_run`, `godot_export`, `ffmpeg`, `ffprobe_duration`,
`wait_for`, `sleep`, `mkdir`, `ls`, `echo`, `command`) using the functions above. Game-specific recipes for
White Hat, Black Tricks live in `/workspace/college-hacker-game/tools/godot_runs/` (see that README for the
script-to-recipe map). The runner itself has no hard-coded project paths; everything is `{placeholder}` /
`--project` / `--log-dir` / `$HBT_*`.

```bash
python3 recipe_runner.py --recipe-dir /workspace/college-hacker-game/tools/godot_runs/recipes --list
python3 recipe_runner.py v9_bench --recipe-dir .../recipes --project /path/to/godot_slice --dry-run
```
