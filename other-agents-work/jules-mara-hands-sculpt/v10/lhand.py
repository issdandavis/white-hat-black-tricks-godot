import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim = sys.argv[sys.argv.index('--')+1:][:2]
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips['talk_excited_explain']); f0,f1=clips['talk_excited_explain'].frame_range; set_frame(f0+(f1-f0)*0.5)
ax=HandAxes(arm,'l')
fwd,palm,acr=ax.posed(arm)
print('LAXIS fwd',np.round(fwd,3),'palm',np.round(palm,3))
for f in ['index','middle','ring','pinky','thumb']:
    pts=[bone_pos(arm,f'{f}_0{j}_l') for j in (1,2,3)]+[bone_pos(arm,f'{f}_03_l',True)]
    print('LFING',f,[np.round(p,3).tolist() for p in pts])
    for j in (1,2,3):
        pb=arm.pose.bones[f'{f}_0{j}_l']; print('   q',j,pb.rotation_mode,[round(x,3) for x in pb.rotation_quaternion], [round(math.degrees(x),1) for x in pb.rotation_euler])
