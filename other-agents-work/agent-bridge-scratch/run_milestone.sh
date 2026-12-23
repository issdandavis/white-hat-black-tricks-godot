#!/bin/bash
cd /workspace/college-hacker-game/godot_slice/tools/agent_client
echo "START $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)"
timeout 1500 python3 play_day1.py --port 18762 --seed 1 --name day1_seed1 --actions-out /workspace/college-hacker-game/godot_slice/logs/agent_runs/day1_seed1_actions.json
echo "PLAY_EXIT $? $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)"
timeout 2400 python3 replay_check.py --logdir /workspace/college-hacker-game/godot_slice/logs/agent_runs/replay_day1_seed1 --actions /workspace/college-hacker-game/godot_slice/logs/agent_runs/day1_seed1_actions.json --seed 1 --copies 2
echo "REPLAY_EXIT $? $(date +%T) load $(cut -d' ' -f1 /proc/loadavg)"
echo MILESTONE_DONE
