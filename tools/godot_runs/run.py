#!/usr/bin/env python3
"""Run a White Hat, Black Tricks Godot bench/shots/movie/export recipe.

Thin wrapper around ``shared-tools/godot_headless/recipe_runner.py``. See README.md
for the mapping from Gamer Grok's original scripts. Never writes into godot_slice/.

    python3 tools/godot_runs/run.py --list
    python3 tools/godot_runs/run.py v9_bench --dry-run
    python3 tools/godot_runs/run.py v9_bench --log-dir /tmp/hbt-logs --no-wait
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME_ROOT = HERE.parents[1]
SHARED = Path("/workspace/shared-tools/godot_headless")
# Fall back to a sibling of the game checkout if the box layout differs.
if not (SHARED / "recipe_runner.py").is_file():
    alt = GAME_ROOT.parent / "shared-tools" / "godot_headless"
    if (alt / "recipe_runner.py").is_file():
        SHARED = alt

sys.path.insert(0, str(SHARED))
from recipe_runner import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(default_recipe_dir=HERE / "recipes", default_root=str(GAME_ROOT)))
