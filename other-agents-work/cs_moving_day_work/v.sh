#!/bin/bash
# copy a render to a fresh name so the viewer never shows a cached picture
f=/workspace/cs_moving_day_work/renders/$1; n=/workspace/cs_moving_day_work/renders/view_$(date +%H%M%S)_$1; cp $f $n; echo $n
