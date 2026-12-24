#!/bin/bash
cd /workspace/jules-mara-hands-sculpt
for c in jules mara; do
  for v in dorsal side palm; do /workspace/gamedev/bin/blender -b -P scripts/preview.py -- ${c}_sculpt_v8.blend preview/v8/${c}_v8_$v.png $c r $v > /dev/null 2>&1 & done
  /workspace/gamedev/bin/blender -b -P scripts/preview.py -- ${c}_sculpt_v8.blend preview/v8/${c}_v8_curl.png $c r dorsal 0.6 > /dev/null 2>&1 &
  /workspace/gamedev/bin/blender -b -P scripts/preview.py -- ${c}_sculpt_v8.blend preview/v8/${c}_v8_curl_side.png $c r dorsal_side 0.6 > /dev/null 2>&1 &
done
wait
