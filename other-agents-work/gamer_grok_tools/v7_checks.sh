#!/bin/bash
cd /workspace/college-hacker-game/godot_slice
echo "run_checks start $(date +%T)"; bash tests/run_checks.sh 2>&1 | tail -15; echo "run_checks exit ${PIPESTATUS[0]}"
cd /workspace/college-hacker-game && python3 -m pytest -q tests 2>&1 | tail -3
cd choicescript_tests && python3 -m pytest -q 2>&1 | tail -3
echo "CHECKS_DONE $(date +%T)"
