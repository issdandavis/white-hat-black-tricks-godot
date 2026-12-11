#!/bin/bash
# Rebuild every prop and re-run the Godot checks. Needs /workspace/gamedev/bin (blender, godot) and xvfb-run.
# (no set -e: the grep filters return 1 when nothing is printed)
cd /workspace/college-hacker-game/art-work/src/props
python3 gen_prop_textures.py
python3 gen_hobby_textures.py
for s in cafe_props dorm_small dorm_big quiet_props hobby_props; do blender -b --python $s.py 2>&1 | grep -E "EXPORTED|Traceback|Error"; done
G=/workspace/jules-godot-check
mkdir -p $G/props/cafe $G/props/dorm $G/props/quiet $G/props/hobby $G/backdrops $G/city/interiors
cp ../../props/cafe/* $G/props/cafe/; cp ../../props/dorm/* $G/props/dorm/; cp ../../props/quiet/* $G/props/quiet/; cp ../../props/hobby/* $G/props/hobby/; mkdir -p $G/city/interiors; cp ../../city/interiors/* $G/city/interiors/; cp interiors_check.gd $G/; python3 ../mountains.py; cp ../../backdrops/mountains_*.png $G/backdrops/; cp ../../props/ghost_outline.gdshader $G/
cp props_check.gd cafe_scale.gd rig_assembly.gd mountain_check.gd $G/ 2>/dev/null || true
cd $G && godot --headless --path . --import >/dev/null 2>&1
for s in cafe dorm quiet hobby; do ZOOM=0.95 SET=$s xvfb-run -a godot --path . -s props_check.gd 2>&1 | grep -E "SIZE|ERROR|SCRIPT"; done
xvfb-run -a godot --path . -s cafe_scale.gd 2>&1 | grep -E "ERROR|SCRIPT"
xvfb-run -a godot --path . -s mountain_check.gd 2>&1 | grep -E "ERROR|SCRIPT"
for m in built ghost; do MODE=$m xvfb-run -a godot --path . -s rig_assembly.gd 2>&1 | grep -E "SLOTS|ERROR|SCRIPT"; done
cd /workspace/college-hacker-game/art-work/src/props
python3 shot_sheet.py dorm ../../props/renders/DORM_PROPS_SHEET.png "Dorm rig-corner props (13 items + boxes, tag) · Godot 4.7.2 check · mm from HANDOFF.md" 4
python3 shot_sheet.py cafe ../../props/renders/CAFE_PROPS_SHEET.png "Mara's cafe props · Godot 4.7.2 check · real sizes" 4
python3 shot_sheet.py quiet ../../props/renders/QUIET_PROPS_SHEET.png "Quiet objects: carved bird + Name Log notebook · Godot 4.7.2 check" 3
python3 shot_sheet.py hobby ../../props/renders/HOBBY_PROPS_SHEET.png "Hobby props for Jules's room · Godot 4.7.2 check · real sizes" 3
python3 compose_rig.py
cp $G/props_shots/mountains_check.png ../../backdrops/MOUNTAINS_GODOT_CHECK.png
cp $G/props_shots/rig_*.png ../../props/renders/
for n in scale_wide scale_counter scale_mara; do cp $G/props_shots/$n.png ../../props/renders/CAFE_$(echo $n | tr a-z A-Z).png; done
