#!/bin/bash
# render_all.sh <outdir> : the audit set for all four leads, one process per mood (lights stay stable)
G="golden:face:idle_relaxed:0.5:0,golden:mid:idle_relaxed:0.5:0"
N="night:face:idle_relaxed:0.5:0,night:mid:idle_relaxed:0.5:0"
D="day:eyes:idle_relaxed:0.5:0,day:bend:jog:0.2:90,day:bend:sprint:0.35:40,day:bend:run_stop:1.0:-60,day:back:jog:0.2:0"
for c in jules mara theo gus; do for S in "$G" "$N" "$D"; do /workspace/slice-skinfix-check/tools/skinfix/render.sh $c $1 "$S"; done; done
echo RENDER_ALL_DONE
