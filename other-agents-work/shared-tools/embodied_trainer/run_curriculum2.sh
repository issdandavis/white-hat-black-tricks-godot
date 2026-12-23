#!/usr/bin/env bash
# Second pass (MIT): firm up roll, retry stand from a still pose with smaller steps, then walk from that stand.
cd "$(dirname "$0")" || exit 2
echo "== roll resume $(date)"
python3 train.py --stage roll --out runs/roll2 --resume --gens 80 --bodies 52 --center-evals 4 --set-lr 0.015 --max-minutes 4
echo "== stand2 $(date)"
python3 train.py --stage stand --gens 600 --bodies 51 --center-evals 3 --sigma 0.04 --lr 0.02 --init-amp 0.0 --seconds 4 \
  --out runs/stand2 --max-minutes 10
echo "== walk2 $(date)"
python3 train.py --stage walk --gens 600 --bodies 51 --center-evals 3 --sigma 0.04 --lr 0.015 \
  --init-from runs/stand2/policy_best.json --out runs/walk2 --max-minutes 10
echo "== done $(date)"
