# Game-specific tools (hardened)

| Tool | Purpose | Run | Tests |
|---|---|---|---|
| `tools/hbt_checks.py` | One command that runs every automated suite (game `tests/`, `tools/campusos`, `choicescript_tests`, optional Godot smoke) and prints/JSONs a per-suite summary. Replaces the ad-hoc `gamer_grok_tools/v*_checks.sh`. Treats "exit 0 but no tests ran" and timeouts as failures. | `python3 tools/hbt_checks.py [--only game] [--with-godot] [--json] [--list]` | `tests/test_hbt_checks.py` |
| `tools/campusos_drift.py` | Read-only compare of `campus_os/` vs audited `tools/campusos/`. Also a default `hbt_checks` suite (`drift`): warning on drift, `--strict` to fail. Never writes either tree. | `python3 tools/campusos_drift.py` or `python3 tools/hbt_checks.py --only drift` | `tests/test_campusos_drift.py` |
| `tools/bak_inventory.py` | Lists every `*.bak*` file/folder, grouped by team-board lane. Writes `tools/BAK_INVENTORY.md`. Deletes nothing. | `python3 tools/bak_inventory.py --write tools/BAK_INVENTORY.md` | `tests/test_bak_inventory.py` |
| `tools/godot_runs/` | Ports of Gamer Grok's bench/shots/movie/export scripts, driven by `shared-tools/godot_headless`. Originals in `gamer_grok_tools/` are left untouched. | `python3 tools/godot_runs/run.py --list` then `python3 tools/godot_runs/run.py v9_bench --dry-run` | `tools/godot_runs/tests/` (also a default `hbt_checks` suite) |
| `tools/region_map.py` | Generates `docs/region_map.png` + `.md` (unchanged). New data-integrity + render smoke tests so edits to places/links/modes can't silently break it. | `python3 tools/region_map.py` | `tests/test_region_map.py` |
| `tools/world_build_godot/` | Staging export from `shared-tools/world_build` (parallel agent world-building): the Harbor Mini test town as `.tscn` + JSON + `WorldBuildLoader` GDScript + preview PNG. Read `HANDOFF.md`. Not in `godot_slice/`. | `python3 /workspace/shared-tools/world_build/demo/run_demo.py --export-to tools/world_build_godot` | `shared-tools/world_build/tests/` |

Reusable cross-project tools live in `/workspace/shared-tools` (see its README).
Exit codes of `hbt_checks.py`: 0 all green, 1 failure/timeout, 2 bad arguments.
Run just the new tests: `python3 -m pytest -q tests/test_hbt_checks.py tests/test_region_map.py`
