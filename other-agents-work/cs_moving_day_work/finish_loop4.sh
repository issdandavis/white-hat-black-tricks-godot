#!/bin/bash
cd /workspace/college-hacker-game/art-work/src/cutscenes
for i in $(seq 1 240); do python3 md_finish.py >> /workspace/cs_moving_day_work/finish4.log 2>&1; [ -f /workspace/cs_moving_day_work/R4_STOP ] && break; sleep 20; done
