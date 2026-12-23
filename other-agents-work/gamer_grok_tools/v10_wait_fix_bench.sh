#!/bin/bash
echo "watcher start $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
for i in $(seq 1 90); do
  LOAD=$(cut -d' ' -f1 /proc/loadavg)
  GOD=$(pgrep -c Godot 2>/dev/null || true)
  echo "$(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg) godot=${GOD:-0}"
  python3 -c "import sys; sys.exit(0 if float('$LOAD')<2.0 else 1)" || { sleep 20; continue; }
  if pgrep -x Godot_v4.7.2-stable_linux.x86_64 >/dev/null 2>&1 || pgrep Godot >/dev/null 2>&1; then
    sleep 20
    continue
  fi
  echo "STARTING_FIX_BENCH $(date +%T) load $(cut -d' ' -f1-3 /proc/loadavg)"
  bash /workspace/gamer_grok_tools/v10_fix_out_on.sh
  exit $?
done
echo "WATCHER_TIMEOUT $(date +%T)"
exit 2
