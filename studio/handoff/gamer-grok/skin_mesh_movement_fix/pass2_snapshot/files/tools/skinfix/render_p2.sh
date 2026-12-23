#!/bin/bash
# render_p2.sh <outdir> : pass 2 after set, one process per light group
R=/workspace/slice-skinfix-merge/tools/skinfix/render.sh
for c in jules mara theo gus; do
  for S in "golden:face:idle_relaxed:0.5:0" "night:face:idle_relaxed:0.5:0" "nhps:face:idle_relaxed:0.5:0" "nled:face:idle_relaxed:0.5:0" "nmoon:face:idle_relaxed:0.5:0" "nporch:face:idle_relaxed:0.5:0" "day:hair:idle_relaxed:0.5:0,day:eyes:idle_relaxed:0.5:0,day:bend:jog:0.2:90"; do
    $R $c $1 "$S"; done; done
# pass-1 hair close-ups for the before side
for c in jules gus mara theo; do PROJ=/workspace/slice-skinfix-check $R $c $1/../p1_hair "day:hair:idle_relaxed:0.5:0"; done
echo RENDER_P2_DONE
