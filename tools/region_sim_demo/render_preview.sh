#!/usr/bin/env bash
# Render one real-Godot overview of the region demo - ONLY when no other Godot process is running.
# Copies this project to /tmp (never touches godot_slice/), runs it under xvfb + lavapipe, saves maps/godot_overview.png.
# Exit: 0 ok | 1 render failed | 3 Godot busy or missing.
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
GODOT=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
RUN=/tmp/region_sim_demo_run
[ -x "$GODOT" ] || { echo "render_preview: Godot not found at $GODOT" >&2; exit 3; }
if pgrep -f "Godot_v4|/gamedev/bin/godot" >/dev/null; then
  echo "render_preview: another Godot process is running; try again when it's idle" >&2; exit 3
fi
rm -rf "$RUN" && mkdir -p "$RUN" && cp -r "$HERE/project.godot" "$HERE/main.tscn" "$HERE/scripts" "$HERE/data" "$RUN/"
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
timeout 300 xvfb-run -a -s "-screen 0 1280x720x24" "$GODOT" --path "$RUN" --import >/dev/null 2>&1
timeout 600 xvfb-run -a -s "-screen 0 1280x720x24" "$GODOT" --rendering-driver vulkan --resolution 1280x720 \
  --path "$RUN" -- --shot="$HERE/maps/godot_overview.png" 2>&1 | grep -E "region_sim demo|ERROR|SCRIPT" | head -40
[ -s "$HERE/maps/godot_overview.png" ] || { echo "render_preview: no image written" >&2; exit 1; }
echo "render_preview: wrote $HERE/maps/godot_overview.png"
