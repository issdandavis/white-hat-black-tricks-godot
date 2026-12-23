#!/usr/bin/env bash
# Run pytest for every tool under shared-tools (each in its own dir so conftest sys.path tweaks don't collide).
# Discovers every tool via */tests (team_board, godot_headless, bench_report, shot_diff, agentic_npc, world_build
# incl. its multi-process concurrency tests and 3-agent demo, character_harness incl. its bridge/CLI tests and the
# Hollis* handoff package when present, controls_regression, camera_feel (camera maths + Godot port sync), dive_worlds
# (seeded Dive worlds + world_build export + mock LLM flavour), …).
cd "$(dirname "$0")" || exit 2
rc=0; n=0
for d in */tests; do
  tool=${d%/tests}; n=$((n+1))
  echo "== $tool"
  (cd "$tool" && python3 -m pytest -q -p no:cacheprovider) || rc=1
done
[ "$n" -gt 0 ] || { echo "no tool test dirs found" >&2; exit 2; }
[ $rc -eq 0 ] && echo "ALL SHARED TOOLS GREEN ($n)" || echo "SHARED TOOL FAILURES"
exit $rc
