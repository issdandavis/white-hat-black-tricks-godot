#!/bin/bash
# Rebuild the whole World Graphics Kit from sources (ours). Python 3 + numpy/scipy/Pillow, Blender 5.3 for props.
set -e
cd "$(dirname "$0")"
python3 terrain_build.py      # heightmap r16 + meta, masks, moisture, features.json, preview
python3 terrain_glb.py        # terrain/terrain_valley.glb (8x8 chunks)
python3 water_glb.py          # terrain/water.glb
python3 scatter_fields.py     # terrain/scatter_fields.png
python3 pack_textures.py      # textures/packed/*_array.png
python3 gen_foliage_textures.py
${BLENDER:-/workspace/gamedev/bin/blender} -b -P props_build.py > /tmp/wk_props_build.log 2>&1 && grep EXPORTED /tmp/wk_props_build.log | cut -c1-90
${BLENDER:-/workspace/gamedev/bin/blender} -b -P bake_billboards.py > /tmp/wk_bb.log 2>&1 && python3 dilate_billboards.py
