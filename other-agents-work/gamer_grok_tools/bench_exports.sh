#!/bin/bash
# waits for the shots, then bench A/B, then exports. Log: bench_exports.log
T=/workspace/gamer_grok_tools
while ! grep -q SHOTS_DONE $T/shots_mara_v1.log 2>/dev/null; do sleep 10; done
B=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json
cd /workspace/college-hacker-game/godot_slice
for mode in "--no-hero" "" ; do
  echo "MODE [$mode] start $(date +%T) load: $(cut -d' ' -f1-3 /proc/loadavg)"
  timeout 1200 xvfb-run -a -s "-screen 0 1280x720x24" $B --rendering-driver vulkan --path . res://scenes/main.tscn -- --bench --quality=medium $mode > $T/bench_run.log 2>&1
  echo "exit $? end $(date +%T) load: $(cut -d' ' -f1-3 /proc/loadavg)"
  grep BENCH $T/bench_run.log
done
echo "BENCH_DONE $(date +%T)"
echo "web export $(date +%T)"
timeout 1800 /workspace/gamedev/bin/godot --headless --path . --export-release "Web" ../web-export/index.html > $T/export_web.log 2>&1; echo "web exit $?"
echo "windows export $(date +%T)"
timeout 1800 /workspace/gamedev/bin/godot --headless --path . --export-release "Windows" ../windows-export/WhiteHatBlackTricks.exe > $T/export_win.log 2>&1; echo "win exit $?"
ls -la ../web-export ../windows-export
echo "EXPORTS_DONE $(date +%T)"
