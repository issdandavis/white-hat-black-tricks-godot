#!/usr/bin/env bash
# Dispersion/motion_packs warm-started crawl + walk on the 20-dof Jolt body (MIT). Log: runs/warm.log
cd "$(dirname "$0")" || exit 2
export EMBODIED_ENGINE="Jolt Physics"
bk() { [ -f "$1/policy_best.json" ] && cp "$1/policy_best.json" "$1/policy_best.json.bak.$(date +%Y%m%d-%H%M%S)"; }
echo "== crawl $(date)"
python3 train.py --stage crawl --gens 400 --bodies 51 --center-evals 3 --sigma 0.06 --lr 0.02 --out runs/warm_crawl --max-minutes 6 \
  --dispersion-goal crawl --seed-pack tactical_fps,locomotion --seed-clip 111_03 --seed-amp 0.6 --seed-freq 1.0
bk runs/warm_crawl
python3 evaluate.py runs/warm_crawl/policy_best.json --seconds 10 --bodies 16 --json runs/warm_eval_crawl.json 2> runs/warm_eval_crawl.err | tail -3
echo "== walk slice 1 $(date)"
python3 train.py --stage walk --gens 400 --bodies 51 --center-evals 3 --sigma 0.04 --lr 0.01 --out runs/warm_walk --max-minutes 5 \
  --dispersion-goal walk --seed-pack locomotion --seed-clip 02_01 --seed-amp 0.4
bk runs/warm_walk
python3 evaluate.py runs/warm_walk/policy_best.json --seconds 10 --bodies 16 --json runs/warm_eval_walk1.json 2> runs/warm_eval_walk1.err | tail -3
echo "== walk slice 2 $(date)"
python3 train.py --stage walk --gens 400 --bodies 51 --center-evals 3 --sigma 0.04 --lr 0.01 --out runs/warm_walk --max-minutes 5 --resume \
  --dispersion-goal walk --seed-clip 02_01
bk runs/warm_walk
python3 evaluate.py runs/warm_walk/policy_best.json --seconds 10 --bodies 16 --json runs/warm_eval_walk2.json 2> runs/warm_eval_walk2.err | tail -3
echo "== done $(date)"
