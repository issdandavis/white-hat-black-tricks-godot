cd /workspace/college-hacker-game/godot_slice
V=/workspace/college-hacker-game/tmp_mq/v
python3 tools/agent_client/play_day1.py --port 19401 --actions-out $V/d1.json > $V/play_day1.log 2>&1; echo play_day1 rc=$? >> $V/sum.txt
python3 tools/agent_client/play_day2.py --port 19402 --actions-out $V/d2.json > $V/play_day2.log 2>&1; echo play_day2 rc=$? >> $V/sum.txt
python3 tools/agent_client/replay_check.py --actions $V/d1.json --base-port 19410 --logdir $V/r1 > $V/replay1.log 2>&1; echo replay1 rc=$? >> $V/sum.txt
python3 tools/agent_client/replay_check.py --actions $V/d2.json --base-port 19420 --logdir $V/r2 > $V/replay2.log 2>&1; echo replay2 rc=$? >> $V/sum.txt
cd /workspace/college-hacker-game; python3 tools/hbt_checks.py --with-godot > $V/hbt.log 2>&1; echo hbt rc=$? >> $V/sum.txt
echo ALLDONE >> $V/sum.txt
