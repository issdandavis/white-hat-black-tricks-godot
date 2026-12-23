#!/usr/bin/env bash
# Jolt retrain (MIT): short, checkpointed slices. Log: runs/jolt.log
cd "$(dirname "$0")" || exit 2
export EMBODIED_ENGINE="Jolt Physics"
echo "== roll $(date)"
python3 train.py --stage roll --gens 150 --bodies 52 --center-evals 4 --sigma 0.1 --lr 0.02 --out runs/jolt_roll --max-minutes 5
echo "== crawl $(date)"
python3 train.py --stage crawl --gens 400 --bodies 51 --center-evals 3 --sigma 0.06 --lr 0.02 --out runs/jolt_crawl --max-minutes 9
echo "== done $(date)"
