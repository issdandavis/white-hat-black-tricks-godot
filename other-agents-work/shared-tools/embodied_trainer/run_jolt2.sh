#!/usr/bin/env bash
# Jolt stand -> getup -> walk attempts (MIT), 6-minute checkpointed slices. Log: runs/jolt2.log
cd "$(dirname "$0")" || exit 2
export EMBODIED_ENGINE="Jolt Physics"
echo "== stand $(date)"
python3 train.py --stage stand --init-amp 0 --sigma 0.03 --lr 0.01 --bodies 51 --center-evals 3 --seconds 6 --gens 400 --out runs/jolt_stand --max-minutes 6
echo "== getup $(date)"
python3 train.py --stage getup --init-amp 0.2 --sigma 0.06 --lr 0.02 --bodies 51 --center-evals 3 --gens 400 --out runs/jolt_getup --max-minutes 6
echo "== walk $(date)"
python3 train.py --stage walk --init-from runs/jolt_stand/policy_best.json --sigma 0.04 --lr 0.01 --bodies 51 --center-evals 3 --gens 400 --out runs/jolt_walk --max-minutes 6
echo "== done $(date)"
