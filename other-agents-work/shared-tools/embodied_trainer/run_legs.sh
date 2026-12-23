#!/usr/bin/env bash
# Jolt "legs + spine + tendon web" retrain (MIT), ~6-8 minute checkpointed slices. Log: runs/legs.log
cd "$(dirname "$0")" || exit 2
export EMBODIED_ENGINE="Jolt Physics"
echo "== stand $(date)"
python3 train.py --stage stand --init-amp 0 --sigma 0.03 --lr 0.01 --bodies 51 --center-evals 3 --seconds 8 --gens 44 \
  --push-ns 12 --push-every 2.5 --puppet 200 --puppet-fade 0.5 --out runs/legs_stand --max-minutes 8
echo "== roll $(date)"
python3 train.py --stage roll --gens 150 --bodies 52 --center-evals 4 --sigma 0.1 --lr 0.02 --out runs/legs_roll --max-minutes 5
echo "== crawl $(date)"
python3 train.py --stage crawl --gens 400 --bodies 51 --center-evals 3 --sigma 0.06 --lr 0.02 --out runs/legs_crawl --max-minutes 8
echo "== getup $(date)"
python3 train.py --stage getup --init-amp 0.2 --sigma 0.06 --lr 0.02 --bodies 51 --center-evals 3 --gens 400 --out runs/legs_getup --max-minutes 6
echo "== walk $(date)"
python3 train.py --stage walk --init-from runs/legs_stand/policy_best.json --sigma 0.04 --lr 0.01 --bodies 51 --center-evals 3 \
  --gens 400 --push-ns 6 --push-every 3 --out runs/legs_walk --max-minutes 8
echo "== done $(date)"
