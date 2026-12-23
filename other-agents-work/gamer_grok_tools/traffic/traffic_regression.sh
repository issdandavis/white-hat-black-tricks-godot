#!/bin/bash
# Dec 11 traffic: full desktop regression. Log: touch_regression.log
cd /workspace/college-hacker-game
echo "== hbt_checks start $(date +%T)"
timeout 3000 python3 tools/hbt_checks.py --with-godot > /workspace/gamer_grok_tools/traffic/reg_hbt_checks.log 2>&1; echo "hbt exit $?"
tail -15 /workspace/gamer_grok_tools/traffic/reg_hbt_checks.log
echo "== controls_regression start $(date +%T)"
timeout 1800 python3 tools/godot_runs/run.py controls_regression > /workspace/gamer_grok_tools/traffic/reg_controls_regression.log 2>&1; echo "controls exit $?"
grep -E "CONTROLS (PASS|FAIL)|PASS|FAIL" /workspace/gamer_grok_tools/traffic/reg_controls_regression.log | tail -8
cd godot_slice
echo "== play_day1 start $(date +%T)"
timeout 1800 python3 tools/agent_client/play_day1.py --port 18911 --seed 1 --name traffic_day1 --actions-out /tmp/traffic_acts1.json > /workspace/gamer_grok_tools/traffic/reg_day1.log 2>&1; echo "day1 exit $?"
tail -4 /workspace/gamer_grok_tools/traffic/reg_day1.log
echo "== play_day2 start $(date +%T)"
timeout 2400 python3 tools/agent_client/play_day2.py --port 18912 --seed 1 --name traffic_day2 --actions-out /tmp/traffic_acts2.json > /workspace/gamer_grok_tools/traffic/reg_day2.log 2>&1; echo "day2 exit $?"
tail -4 /workspace/gamer_grok_tools/traffic/reg_day2.log
echo "== replay day1 $(date +%T)"
timeout 1800 python3 tools/agent_client/replay_check.py --actions /tmp/traffic_acts1.json --seed 1 --copies 2 --base-port 18930 > /workspace/gamer_grok_tools/traffic/reg_replay1.log 2>&1; echo "replay1 exit $?"
tail -3 /workspace/gamer_grok_tools/traffic/reg_replay1.log
echo "== replay day2 $(date +%T)"
timeout 2400 python3 tools/agent_client/replay_check.py --actions /tmp/traffic_acts2.json --seed 1 --copies 2 --base-port 18940 > /workspace/gamer_grok_tools/traffic/reg_replay2.log 2>&1; echo "replay2 exit $?"
tail -3 /workspace/gamer_grok_tools/traffic/reg_replay2.log
B=/workspace/gamedev/bin/godot
echo "== touch check desktop $(date +%T)"
timeout 900 $B --headless --fixed-fps 60 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1 > /workspace/gamer_grok_tools/traffic/reg_touch1.log 2>&1; echo "touch1 exit $?"
grep -E "TOUCH.*(PASS|FAIL)" /workspace/gamer_grok_tools/traffic/reg_touch1.log | tail -3
echo "== touch check touch-ui $(date +%T)"
timeout 900 $B --headless --fixed-fps 60 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1 --touch-ui > /workspace/gamer_grok_tools/traffic/reg_touch2.log 2>&1; echo "touch2 exit $?"
grep -E "TOUCH.*(PASS|FAIL)" /workspace/gamer_grok_tools/traffic/reg_touch2.log | tail -3
echo "TRAFFIC_REGRESSION_DONE $(date +%T)"
