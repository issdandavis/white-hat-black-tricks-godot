#!/bin/bash
# Assemble bend video frames into mp4s and v10-vs-bend side-by-side comparisons.
cd /workspace/gra50_bend_wrinkles_growth/bend/video || exit 1
mkdir -p mp4
for f in $(ls *.png | sed -E 's/_[0-9]+\.png$//' | sort -u); do
  s=$(ls ${f}_*.png | sed -E 's/.*_([0-9]+)\.png/\1/' | sort -n | head -1)
  ffmpeg -y -loglevel error -framerate 12 -start_number $s -i ${f}_%02d.png -vf "scale=trunc(iw/2)*2:trunc(ih/2)*2,format=yuv420p" -c:v libx264 -crf 18 mp4/${f}.mp4 || echo fail $f
done
for c in jules mara; do for clip in type_laptop_desk talk_excited_explain check_phone_stand; do
  for view in $(ls ${c}_${clip}_v10_*.png | sed -E "s/${c}_${clip}_v10_//; s/_[0-9]+\.png//" | sort -u); do
    a=mp4/${c}_${clip}_v10_${view}.mp4; b=mp4/${c}_${clip}_bend_${view}.mp4
    ffmpeg -y -loglevel error -i $a -i $b -filter_complex "[0:v]drawtext=text='v10 original':x=12:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.5[l];[1:v]drawtext=text='bend fix':x=12:y=12:fontsize=28:fontcolor=white:box=1:boxcolor=black@0.5[r];[l][r]hstack=inputs=2,format=yuv420p" -c:v libx264 -crf 18 mp4/${c}_${clip}_${view}_v10_vs_bend.mp4 || echo failcmp $c $clip $view
  done
done; done
ls -la mp4
