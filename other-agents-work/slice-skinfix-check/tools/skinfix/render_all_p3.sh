#!/bin/bash
# render_all_p3.sh : before (pass 2, slice-skinfix-merge) and after (pass 3, slice-skinfix-check) sets + cast lineups
R=/workspace/slice-skinfix-check/tools/skinfix/render_p3.sh
O=/workspace/college-hacker-game/art-work/renders_skinfix_dec16
S="golden:face3:idle_relaxed:0.5:0,nhps:face3:idle_relaxed:0.5:0,day:eyes2:idle_relaxed:0.5:0,day:hair:idle_relaxed:0.5:0,night:face:idle_relaxed:0.5:0,golden:face:idle_relaxed:0.5:0"
L="golden:lineup:idle_relaxed:0.5:0,nhps:lineup:idle_relaxed:0.5:0,golden:lineup_faces:idle_relaxed:0.5:0"
cp /workspace/slice-skinfix-check/tools/skinfix/shot.gd /workspace/slice-skinfix-check/tools/skinfix/lineup.gd /workspace/slice-skinfix-merge/tools/skinfix/
for c in jules mara theo gus; do $R $c $O/after_p3 "$S" & done; wait
for c in jules mara theo gus; do PROJ=/workspace/slice-skinfix-merge $R $c $O/before_p3 "$S" & done; wait
$R cast $O/after_p3 "$L" & PROJ=/workspace/slice-skinfix-merge $R cast $O/before_p3 "$L" & wait
echo RENDER_ALL_P3_DONE
