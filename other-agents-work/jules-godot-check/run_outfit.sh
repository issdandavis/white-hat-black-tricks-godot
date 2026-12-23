#!/bin/bash
# usage: run_outfit.sh <costume> (builds in Blender, copies, renders views)
cd /workspace/college-hacker-game/art-work/characters/3d && cp jules_build_v3.blend outfits_tmp.blend && /workspace/gamedev/bin/blender -b outfits_tmp.blend --python ../../src/char3d/s17_outfits.py -- $1 2>&1 | grep -E "EXPORTED|Traceback|Error|SEAM|PALM|  File|ENV" ; rm -f outfits_tmp.blend*
cd /workspace/jules-godot-check && cp /workspace/college-hacker-game/art-work/characters/3d/costumes/* costumes/ && godot --headless --path . --import >/dev/null 2>&1
