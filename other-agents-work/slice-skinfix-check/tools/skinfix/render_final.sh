#!/bin/bash
# render_final.sh <outdir> : Dec 11 final after set (one process per mood)
G="golden:face:idle_relaxed:0.5:0,golden:mid:idle_relaxed:0.5:0"
N="night:face:idle_relaxed:0.5:0,night:mid:idle_relaxed:0.5:0"
D="day:eyes:idle_relaxed:0.5:0,day:bend:jog:0.2:90,day:gnew:walk:0.3:0,golden:gnew:walk:0.3:0"
for c in jules mara theo gus; do for S in "$G" "$N" "$D"; do /workspace/slice-skinfix-check/tools/skinfix/render.sh $c $1 "$S"; done; done
EXTRA="--old-skin --old-loco" TAG=_oldcam /workspace/slice-skinfix-check/tools/skinfix/render.sh jules $1 "day:gold:walk:0.3:0,golden:gold:walk:0.3:0"
echo RENDER_FINAL_DONE
