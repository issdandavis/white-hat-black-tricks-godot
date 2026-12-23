#!/usr/bin/env bash
# Syntax-check every addon script and run the parity + driver smoke tests in a TEMP copy
# (keeps Godot's .godot/ cache out of the game tree). Skips if Godot is already busy.
# Usage: tools/agentic_npc_godot/run_godot_tests.sh [--force]
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
GODOT="${GODOT:-/workspace/gamedev/bin/godot}"
command -v "$GODOT" >/dev/null 2>&1 || { echo "godot not found ($GODOT)" >&2; exit 3; }
busy="$(pgrep -a godot 2>/dev/null | grep -v run_godot_tests || true)"
if [ "${1:-}" != "--force" ] && [ -n "$busy" ]; then
  echo "SKIP: a Godot process is running (pgrep -a godot); rerun with --force if that's fine"; exit 0
fi
TMP="$(mktemp -d /tmp/agentic_npc_godot.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT
cp -r "$HERE/addons" "$HERE/data" "$HERE/tests" "$HERE/project.godot" "$TMP/"
rc=0
"$GODOT" --headless --path "$TMP" --import >/dev/null 2>&1 || true
cd "$TMP" || exit 2
for f in addons/agentic_npc/*.gd tests/*.gd; do
  out="$(timeout 120 "$GODOT" --headless --path "$TMP" --check-only --script "res://$f" 2>&1)"
  if echo "$out" | grep -qE "SCRIPT ERROR|Parse Error|ERROR:"; then echo "CHECK FAIL $f"; echo "$out" | grep -E "ERROR|Error" | head -5; rc=1; else echo "CHECK OK   $f"; fi
done
for t in parity_test driver_smoke_test api_guardrail_test; do
  out="$(timeout 300 "$GODOT" --headless --path "$TMP" --script "res://tests/$t.gd" 2>&1)"; code=$?
  echo "$out" | grep -E "AGENTIC_NPC_|mismatch|python:|godot:|missing|final|ERROR" | head -20
  [ $code -eq 0 ] || rc=1
done
exit $rc
