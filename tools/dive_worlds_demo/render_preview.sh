#!/usr/bin/env bash
# Render a real-Godot preview of the campus-mirror demo world (world_build export) - ONLY when no other Godot is running.
# Uses world_build's godot_verify (scratch project in /tmp, symlinks only; never touches godot_slice/).
# Exit: 0 ok | 1 verify failed | 3 Godot busy or missing.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
GODOT=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
EXP="$HERE/dw-campus_mirror-c-2026/godot_export/world_build"
[ -x "$GODOT" ] || { echo "render_preview: Godot not found at $GODOT" >&2; exit 3; }
if pgrep -f "Godot_v4|/gamedev/bin/godot" >/dev/null; then
  echo "render_preview: another Godot process is running; try again when it's idle" >&2; exit 3
fi
# floor 1 of a rank-C world = regions r0..r3 x r0..r2 (40 m each): look at its middle from the south-east, high up
python3 /workspace/shared-tools/world_build/godot_verify/run_verify.py --export "$EXP" --godot "$GODOT" \
  --project /tmp/dive_preview_project --timeout 600 --report "$HERE/godot_preview_report.json" \
  --shot "$HERE/godot_preview_campus_mirror.png:2:150:70:150:80:0:60"
