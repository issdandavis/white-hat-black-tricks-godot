#!/usr/bin/env bash
# Headless checks for the Godot slice (run on the bot box or any Linux with Godot 4.7).
set -e
cd "$(dirname "$0")/.."
GODOT=${GODOT:-godot}
$GODOT --headless --path . --import
$GODOT --headless --path . res://scenes/main.tscn -- --smoke
$GODOT --headless --path . --quit-after 300 res://scenes/intro.tscn
echo "ALL CHECKS PASSED"
