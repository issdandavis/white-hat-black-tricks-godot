#!/usr/bin/env bash
# Run the controls regression against a throw-away COPY of godot_slice, so the live project is never touched
# (no .godot cache writes, no half-edited scripts from a build in progress). Reads godot_slice, writes only
# under $SNAP (default /tmp/hbt_controls_snap) and ./out.
#
#   tests/controls_regression/run_on_snapshot.sh            # check against baseline.json
#   tests/controls_regression/run_on_snapshot.sh --update-baseline
#
# Extra args go to controls_regression.py run. Exit code = the tool's (0 pass, 1 regression, 2 bad input, 3 env).
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SNAP="${SNAP:-/tmp/hbt_controls_snap}"
GODOT="${GODOT:-/workspace/gamedev/bin/godot}"
[ -d "$ROOT/godot_slice" ] || { echo "no godot_slice under $ROOT" >&2; exit 2; }
rm -rf "$SNAP"; mkdir -p "$SNAP"
cp -a "$ROOT/godot_slice" "$SNAP/godot_slice" || exit 3
rm -rf "$SNAP/godot_slice/logs"
# refresh the global class cache in the copy (a script with a new class_name will not resolve until this runs)
"$GODOT" --headless --path "$SNAP/godot_slice" --import >"$SNAP/import.log" 2>&1
exec python3 /workspace/shared-tools/controls_regression/controls_regression.py run "$HERE/hbt_controls.json" \
  --project "$SNAP/godot_slice" --godot "$GODOT" --baseline "$HERE/baseline.json" --out-dir "$HERE/out" --runs 2 "$@"
