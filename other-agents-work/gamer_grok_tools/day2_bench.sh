#!/bin/bash
T=/workspace/college-hacker-game/godot_slice/tools/looks_pass
$T/run_times.sh day2b_low low --looks_times_only
$T/run_times.sh day2b_medium medium --looks_times_only
echo BENCH_DONE $(date +%T)
