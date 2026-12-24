import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A='/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_animations'
arm, body, clips = load_char_with_anims('jules_sculpt_v5n.blend', A+'/jules_tasks_cutscenes.glb')
set_action(arm, clips['type_laptop_desk'])
set_frame(14)
for side in 'lr':
    S = bone_pos(arm, f'upperarm_{side}'); E = bone_pos(arm, f'lowerarm_{side}'); W = bone_pos(arm, f'hand_{side}')
    print("START", side, np.round(S,3), np.round(E,3), np.round(W,3), "lens", round(np.linalg.norm(E-S),3), round(np.linalg.norm(W-E),3))
    tgt = np.array([0.085 if side=='l' else -0.085, -0.40, 0.835])
    print(" dist S->T", round(np.linalg.norm(tgt-S),3))
    w = solve_arm_ik(arm, side, tgt, [0.45 if side=='l' else -0.45, 0.25, 0.55])
    print("AFTER", side, np.round(bone_pos(arm, f'upperarm_{side}'),3), np.round(bone_pos(arm, f'lowerarm_{side}'),3), np.round(w,3))
    # pose bone local
    pb = arm.pose.bones[f'upperarm_{side}']
    print("  upper quat", tuple(round(x,3) for x in pb.rotation_quaternion), "loc", tuple(round(x,3) for x in pb.location))
