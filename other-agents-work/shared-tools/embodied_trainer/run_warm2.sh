#!/usr/bin/env bash
# Follow-up slices (MIT): walk slice 3 with an upright-first reward + crawl top-up. Log: runs/warm2.log
cd "$(dirname "$0")" || exit 2
export EMBODIED_ENGINE="Jolt Physics"
while pgrep -f run_warm.sh >/dev/null; do sleep 5; done
bk() { [ -f "$1/policy_best.json" ] && cp "$1/policy_best.json" "$1/policy_best.json.bak.$(date +%Y%m%d-%H%M%S)"; }
echo "== walk slice 3 (upright-first reward) $(date)"
python3 train.py --stage walk --gens 400 --bodies 51 --center-evals 3 --sigma 0.04 --lr 0.01 --out runs/warm_walk3 --max-minutes 5 \
  --dispersion-goal walk --seed-pack locomotion --seed-clip 02_01 --seed-amp 0.2 \
  --stage-param alive_w=6 --stage-param progress_w=1.5
bk runs/warm_walk3
python3 evaluate.py runs/warm_walk3/policy_best.json --seconds 10 --bodies 16 --json runs/warm_eval_walk3.json 2> runs/warm_eval_walk3.err | tail -1
echo "== crawl top-up $(date)"
bk runs/warm_crawl
python3 train.py --stage crawl --gens 400 --bodies 51 --center-evals 3 --sigma 0.06 --lr 0.02 --out runs/warm_crawl --max-minutes 4 --resume
bk runs/warm_crawl
python3 evaluate.py runs/warm_crawl/policy_best.json --seconds 10 --bodies 16 --json runs/warm_eval_crawl2.json 2> runs/warm_eval_crawl2.err | tail -1
echo "== done $(date)"
