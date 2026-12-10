# Godot run recipes (ports of Gamer Grok's scripts)

These recipes run the same benches, stills, movies and exports as the shell scripts in
`/workspace/gamer_grok_tools`, but they go through `/workspace/shared-tools/godot_headless`
so paths are overridable, Godot is never SIGPIPE'd by `grep`, timeouts kill the whole
process group, and the process exits non-zero if a step fails.

Gamer Grok's originals are **left untouched**. These files live here, not in `godot_slice/`
or `gamer_grok_tools/`. A v9 Godot run may already be in progress: do not launch a heavy
bench/shots/movie/export against `godot_slice` unless Gamer Grok says the box is free.
Use `--dry-run` first.

## Quick start
```bash
cd /workspace/college-hacker-game
python3 tools/godot_runs/run.py --list
python3 tools/godot_runs/run.py v9_bench --dry-run          # print commands, run nothing
python3 tools/godot_runs/run.py v9_bench --log-dir /tmp/hbt-logs --no-wait
```

Paths (all overridable; none are hard-coded in the runner):

| Flag / env | Default | Placeholder |
|---|---|---|
| `--root` / `$HBT_ROOT` | `/workspace/college-hacker-game` | `{root}` |
| `--project` / `$HBT_PROJECT` | `{root}/godot_slice` | `{project}` |
| `--log-dir` / `$HBT_LOG_DIR` | `/workspace/gamer_grok_tools` if that folder exists, else `{root}/tools/godot_runs/logs` | `{log_dir}` |
| `--renders` / `$HBT_RENDERS` | `{root}/renders` | `{renders}` |
| `--web-export` / `$HBT_WEB_EXPORT` | `{root}/web-export` | `{web_export}` |
| `--win-export` / `$HBT_WIN_EXPORT` | `{root}/windows-export` | `{win_export}` |
| `--tmp-dir` / `$HBT_TMP_DIR` | `/tmp` | `{tmp_dir}` |
| `--godot` / `$GODOT` | same lookup as `godot_headless` | — |

Other flags: `--no-wait` skips `sleep` and `wait_for` (e.g. the 45s warmup in `v7_bench`, or waiting on `shots_mara_v1.log`); `--fail-fast`; `--always-done` prints `*_DONE` even after a failure (old script behaviour); `--json`.

Exit codes: `0` all steps ok, `1` a step failed, `2` bad input, `3` environment (no Godot / ffmpeg), `5` a required bench marker never appeared, `124` timeout. `*_DONE` is printed only on full success (so a waiter is not unblocked by a failed shots run) unless you pass `--always-done`.

## Mapping (original → replacement)

| Original (`gamer_grok_tools/`) | Replacement | Command |
|---|---|---|
| `v9_bench.sh` | `recipes/v9_bench.json` | `python3 tools/godot_runs/run.py v9_bench` |
| `v9_movie.sh` | `recipes/v9_movie.json` | `python3 tools/godot_runs/run.py v9_movie` |
| `v9_shots_b2.sh` | `recipes/v9_shots_b2.json` | `python3 tools/godot_runs/run.py v9_shots_b2` |
| `v8_bench.sh` | `recipes/v8_bench.json` | `python3 tools/godot_runs/run.py v8_bench` |
| `v8_movie.sh` | `recipes/v8_movie.json` | `python3 tools/godot_runs/run.py v8_movie` |
| `v8_before.sh` | `recipes/v8_before.json` | `python3 tools/godot_runs/run.py v8_before` |
| `v7_bench.sh` | `recipes/v7_bench.json` | `python3 tools/godot_runs/run.py v7_bench` |
| `v7_exports.sh` | `recipes/v7_exports.json` | `python3 tools/godot_runs/run.py v7_exports` |
| `v7_rest.sh` | `recipes/v7_rest.json` | `python3 tools/godot_runs/run.py v7_rest` |
| `v7_shots.sh` | `recipes/v7_shots.json` | `python3 tools/godot_runs/run.py v7_shots` |
| `v7_checks.sh` | `recipes/v7_checks.json` (or `tools/hbt_checks.py --with-godot`, which also runs CampusOS) | `python3 tools/godot_runs/run.py v7_checks` |
| `shots_mara_v1.sh` | `recipes/shots_mara_v1.json` | `python3 tools/godot_runs/run.py shots_mara_v1` |
| `theo_shots.sh` | `recipes/theo_shots.json` | `python3 tools/godot_runs/run.py theo_shots` |
| `theo_shots2.sh` | `recipes/theo_shots2.json` | `python3 tools/godot_runs/run.py theo_shots2` |
| `int_shots.sh` | `recipes/int_shots.json` | `python3 tools/godot_runs/run.py int_shots` |
| `movie_faces.sh` | `recipes/movie_faces.json` | `python3 tools/godot_runs/run.py movie_faces` |
| `final_pass.sh` | `recipes/final_pass.json` | `python3 tools/godot_runs/run.py final_pass` |
| `bench_exports.sh` | `recipes/bench_exports.json` | `python3 tools/godot_runs/run.py bench_exports` |

Default log/output locations match the originals:

- `{log_dir}/bc_r{round}_{cast}_{hero|nohero}.log` (`v7_bench`)
- `{log_dir}/bench_close_{cast}[_nohero].log` (`v7_rest`)
- `{log_dir}/bench_run.log`, `{log_dir}/export_web.log`, `{log_dir}/export_win.log` (`bench_exports`, `v7_exports`)
- `{tmp_dir}/gg_movie_faces.log`, `{tmp_dir}/gg_movie_v7.log`
- `{renders}/work/*.avi` (deleted after a successful ffmpeg) and the same mp4 names as before (`v9_skyforge_range_and_outskirts.mp4`, `v8_school_day_dive_gate_unlock.mp4`, `unpacking_and_hearing_v7.mp4`, `jules_mara_faces_v6.mp4`)
- exports: `{web_export}/index.html`, `{win_export}/WhiteHatBlackTricks.exe`

## Intentional differences from the originals
- **Real exit codes.** The old scripts almost always exited 0 because the last command was `echo *_DONE` and `timeout | grep` dropped Godot's status. The replacement exits non-zero on Godot failure, timeout, missing export/ffmpeg output, or a missing required `BENCH*` marker.
- **Filters run after Godot exits**, so `grep | head` can no longer SIGPIPE a recording mid-movie. The full log can be saved (`log` in the recipe); only the display is filtered.
- **`--write-movie` is passed before the scene path.** Godot accepts either order; a couple of originals put the scene first.
- **`v7_bench` line wrap:** originals piped `BENCH_CLOSE` through `cut -c1-500`; we print the full line.
- **`v7_rest` grep glob:** the original `grep BENCH_CLOSE $T/bench_close_$n*.log` could also match `_nohero` when `n=2`. We read the specific log.
- **ffmpeg is looked up on `PATH`**, not assumed to be unqualified in a particular cwd.

## Tests
```bash
python3 -m pytest -q /workspace/college-hacker-game/tools/godot_runs
# or: python3 tools/hbt_checks.py --only godot_runs
```
Tests use a fake Godot / ffmpeg and `--dry-run`. They never launch the real engine or write into `godot_slice/` or `gamer_grok_tools/`.
