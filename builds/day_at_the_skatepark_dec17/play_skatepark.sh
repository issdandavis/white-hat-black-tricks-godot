#!/usr/bin/env bash
set -euo pipefail

# "A Day at the Skatepark" — White Hat, Black Tricks (Godot 4.7.2 Forward+)
# Direct-launch package (Godot 4.7.2 export templates are not installed on this box;
# this boots godot_slice straight into the skatepark vertical slice with zero cutscene delay).

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="${WHBT_PROJECT_DIR:-/workspace/college-hacker-game/godot_slice}"
GODOT_BIN="${GODOT_BIN:-/workspace/gamedev/bin/godot}"
GODOT_FLAGS="${GODOT_FLAGS:-}"

if [[ ! -x "$GODOT_BIN" ]]; then
  if command -v godot >/dev/null 2>&1; then
    GODOT_BIN="$(command -v godot)"
  else
    echo "ERROR: Godot 4.7+ binary not found at $GODOT_BIN (set GODOT_BIN=/path/to/godot)" >&2
    exit 1
  fi
fi

if [[ ! -f "$PROJECT_DIR/project.godot" ]]; then
  echo "ERROR: godot_slice project not found at $PROJECT_DIR (set WHBT_PROJECT_DIR=/path/to/godot_slice)" >&2
  exit 1
fi

echo "Launching 'A Day at the Skatepark' ($("$GODOT_BIN" --version))"
echo "Controls card: $SCRIPT_DIR/CONTROLS.md"
# shellcheck disable=SC2086
exec "$GODOT_BIN" $GODOT_FLAGS --path "$PROJECT_DIR" -- --skatepark "$@"
