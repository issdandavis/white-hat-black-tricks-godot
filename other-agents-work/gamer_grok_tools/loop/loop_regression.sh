#!/bin/bash
# Dec 12 loop pass: the one full regression run. Logs: /workspace/gamer_grok_tools/loop/reg_*.log
L=/workspace/gamer_grok_tools/loop
B=/workspace/gamedev/bin/godot
cd /workspace/college-hacker-game
echo "== hbt_checks start $(date +%T)"
timeout 3000 python3 tools/hbt_checks.py --with-godot > $L/reg_hbt_checks.log 2>&1; echo "hbt exit $?"
tail -15 $L/reg_hbt_checks.log
echo "== controls_regression start $(date +%T)"
timeout 1800 python3 tools/godot_runs/run.py controls_regression > $L/reg_controls_regression.log 2>&1; echo "controls exit $?"
grep -E "CONTROLS (PASS|FAIL)|PASS|FAIL" $L/reg_controls_regression.log | tail -6
cd godot_slice
echo "== play_day1 start $(date +%T)"
timeout 1800 python3 tools/agent_client/play_day1.py --port 18911 --seed 1 --name loop_day1 --actions-out /tmp/loop_acts1.json > $L/reg_day1.log 2>&1; echo "day1 exit $?"
tail -4 $L/reg_day1.log
echo "== play_day2 start $(date +%T)"
timeout 2400 python3 tools/agent_client/play_day2.py --port 18912 --seed 1 --name loop_day2 --actions-out /tmp/loop_acts2.json > $L/reg_day2.log 2>&1; echo "day2 exit $?"
tail -4 $L/reg_day2.log
echo "== replay day1 $(date +%T)"
timeout 1800 python3 tools/agent_client/replay_check.py --actions /tmp/loop_acts1.json --seed 1 --copies 2 --base-port 18930 > $L/reg_replay1.log 2>&1; echo "replay1 exit $?"
tail -3 $L/reg_replay1.log
echo "== replay day2 $(date +%T)"
timeout 2400 python3 tools/agent_client/replay_check.py --actions /tmp/loop_acts2.json --seed 1 --copies 2 --base-port 18940 > $L/reg_replay2.log 2>&1; echo "replay2 exit $?"
tail -3 $L/reg_replay2.log
echo "== touch check desktop $(date +%T)"
timeout 900 $B --headless --fixed-fps 60 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1 > $L/reg_touch1.log 2>&1; echo "touch1 exit $?"
grep -E "TOUCH.*(PASS|FAIL)" $L/reg_touch1.log | tail -2
echo "== touch check touch-ui $(date +%T)"
timeout 900 $B --headless --fixed-fps 60 --path . -s res://tools/agent_client/touch_controls_check.gd -- --day1 --touch-ui > $L/reg_touch2.log 2>&1; echo "touch2 exit $?"
grep -E "TOUCH.*(PASS|FAIL)" $L/reg_touch2.log | tail -2
echo "== traffic_check $(date +%T)"
timeout 1200 $B --headless --fixed-fps 60 --path . -s res://tools/traffic_check.gd -- --day1 > $L/reg_traffic.log 2>&1; echo "traffic exit $?"
grep -E "TRAFFIC_(CHECK|HASH)" $L/reg_traffic.log
echo "== pedestrian_check $(date +%T)"
timeout 900 $B --headless --fixed-fps 60 --path . -s res://tools/pedestrian_check.gd -- --day1 > $L/reg_peds.log 2>&1; echo "peds exit $?"
grep -E "PEDS_(CHECK|HASH)" $L/reg_peds.log
echo "== loop_check $(date +%T)"
timeout 600 $B --headless --fixed-fps 60 --path . -s res://tools/loop_check.gd -- --loop > $L/reg_loop.log 2>&1; echo "loop exit $?"
grep -E "LOOP_(CHECK|HASH)" $L/reg_loop.log
timeout 600 $B --headless --fixed-fps 60 --path . -s res://tools/loop_check.gd -- --day1 > $L/reg_loop_d1.log 2>&1; echo "loop day1 guard exit $?"
grep -E "LOOP_CHECK" $L/reg_loop_d1.log
P=18960
for cs in "marlow_quince 1" "marlow_quince 7" "marlow_quince 11" "odessa_vane 1" "dez 1" "hollis 1"; do
  set -- $cs
  P=$((P+1))
  echo "== test_character $1 seed $2 $(date +%T)"
  timeout 1500 python3 tools/agent_client/test_character.py $1 --headless --seed $2 --port $P > $L/reg_char_$1_$2.log 2>&1; echo "char $1 $2 exit $?"
  tail -2 $L/reg_char_$1_$2.log
done
echo "LOOP_REGRESSION_DONE $(date +%T)"
