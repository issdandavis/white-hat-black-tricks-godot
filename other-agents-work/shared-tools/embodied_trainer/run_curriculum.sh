#!/usr/bin/env bash
# Unattended curriculum run (MIT). Each stage checkpoints every 10 generations and can be resumed with --resume.
# Usage: nohup ./run_curriculum.sh > runs/curriculum.log 2>&1 &
cd "$(dirname "$0")" || exit 2
set -u
echo "== roll $(date)"
python3 train.py --stage roll --gens 70 --bodies 49 --sigma 0.1 --out runs/roll2 --max-minutes 4
echo "== crawl $(date)"
python3 train.py --stage crawl --gens 500 --bodies 49 --sigma 0.05 --lr 0.015 --out runs/crawl2 \
  --init-from runs/crawl/policy_best.json --max-minutes 20
echo "== stand $(date)"
python3 train.py --stage stand --gens 300 --bodies 49 --sigma 0.08 --out runs/stand --max-minutes 8
echo "== walk $(date)"
python3 train.py --stage walk --gens 500 --bodies 49 --sigma 0.06 --lr 0.02 --out runs/walk \
  --init-from runs/stand/policy_best.json --max-minutes 12
echo "== done $(date)"
