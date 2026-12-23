#!/bin/bash
cd /workspace/college-hacker-game/godot_slice
G=/workspace/gamedev/bin/godot
L=/tmp/regress
mkdir -p $L
run() { name=$1; shift; echo "=== $name START $(date +%T)" >> $L/summary.log; "$@" > $L/$name.log 2>&1; echo "=== $name EXIT $? $(date +%T)" >> $L/summary.log; }
run door $G --headless --fixed-fps 60 --path . -s res://tools/skatepark_door_check.gd
run loop $G --headless --fixed-fps 60 --path . -s res://tools/loop_check.gd -- --loop
run loop_day1 $G --headless --fixed-fps 60 --path . -s res://tools/loop_check.gd -- --day1
run traffic $G --headless --fixed-fps 60 --path . -s res://tools/traffic_check.gd -- --day1
run peds $G --headless --fixed-fps 60 --path . -s res://tools/pedestrian_check.gd -- --day1
run touch $G --headless --fixed-fps 60 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1
run skate_hooks $G --headless --fixed-fps 60 --path . -s res://tools/agent_client/skate_hooks_check.gd
cd /workspace/college-hacker-game
run controls python3 tools/godot_runs/run.py controls_regression
cd godot_slice
run d1 python3 tools/agent_client/play_day1.py --seed 1 --port 18811 --name sk_d1 --actions-out /tmp/regress/d1_acts.json
run d1_replay python3 tools/agent_client/replay_check.py --actions /tmp/regress/d1_acts.json --seed 1 --copies 2 --base-port 18821 --logdir /tmp/regress/replay_d1
run d2 python3 tools/agent_client/play_day2.py --seed 1 --port 18831 --name sk_d2 --actions-out /tmp/regress/d2_acts.json
run d2_replay python3 tools/agent_client/replay_check.py --actions /tmp/regress/d2_acts.json --seed 1 --copies 2 --base-port 18841 --logdir /tmp/regress/replay_d2
echo "=== ALL DONE" >> $L/summary.log
