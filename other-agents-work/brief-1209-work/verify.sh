#!/bin/bash
R=/workspace/college-hacker-game; S=$R/godot_slice; W=/workspace/brief-1209-work; A=$S/tools/agent_client
cd $A
python3 play_day1.py --port 18772 --seed 1 --name day1_seed1 --actions-out ../../logs/agent_runs/day1_seed1_actions.json > $W/v_day1.out 2>&1 &
python3 play_day2.py --port 18771 --seed 1 --name day2_seed1 --actions-out ../../logs/agent_runs/day2_seed1_actions.json > $W/v_day2.out 2>&1 &
(cd $R && python3 tools/godot_runs/run.py controls_regression > $W/v_ctrl.out 2>&1) &
wait
echo "day1: $(tail -1 $W/v_day1.out)"; echo "day2: $(tail -1 $W/v_day2.out)"; echo "ctrl: $(tail -3 $W/v_ctrl.out | tr '\n' ' ')"
python3 replay_check.py --actions ../../logs/agent_runs/day1_seed1_actions.json --seed 1 --copies 2 --base-port 18780 --logdir ../../logs/agent_runs/replay_day1 > $W/v_rep1.out 2>&1 &
python3 replay_check.py --actions ../../logs/agent_runs/day2_seed1_actions.json --seed 1 --copies 2 --base-port 18784 --logdir ../../logs/agent_runs/replay_day2 > $W/v_rep2.out 2>&1 &
wait
echo "rep1: $(tail -1 $W/v_rep1.out)"; echo "rep2: $(tail -1 $W/v_rep2.out)"
cd $R && python3 tools/hbt_checks.py --with-godot > $W/v_hbt.out 2>&1
grep -E "^(PASSED|FAILED|WARNING|SKIPPED)" $W/v_hbt.out
cd $S/tools/agent_client && G=/workspace/gamedev/tools/godot/Godot_v4.7.2-stable_linux.x86_64 && cd $S && timeout 200 $G --headless --path . -s res://tools/agent_client/sword_input_check.gd 2>&1 | grep SWORD_INPUT_CHECK
echo VERIFY_DONE
