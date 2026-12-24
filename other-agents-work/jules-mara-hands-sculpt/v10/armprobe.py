import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim, cfg_path = sys.argv[sys.argv.index('--')+1:][:3]
cfg=json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips['type_laptop_desk']); f0,f1=clips['type_laptop_desk'].frame_range; set_frame(f0+(f1-f0)*0.5)
axes={s:HandAxes(arm,s) for s in 'lr'}
for s in 'lr':
    S=bone_pos(arm,f'upperarm_{s}'); E=bone_pos(arm,f'lowerarm_{s}'); W=bone_pos(arm,f'hand_{s}')
    print('ARM',s,'orig S',np.round(S,3),'E',np.round(E,3),'W',np.round(W,3),'upper',round(float(np.linalg.norm(E-S)),4),'lower',round(float(np.linalg.norm(W-E)),4))
    c=cfg['arms'][s]
    solve_arm_ik(arm,s,c['wrist'],c.get('pole',[0,0.3,0]))
    S=bone_pos(arm,f'upperarm_{s}'); E=bone_pos(arm,f'lowerarm_{s}'); W=bone_pos(arm,f'hand_{s}')
    print('ARM',s,'after S',np.round(S,3),'E',np.round(E,3),'W',np.round(W,3),'target',c['wrist'],'|SW|',round(float(np.linalg.norm(W-S)),4),'reach',round(float(np.linalg.norm(E-S)+np.linalg.norm(W-E)),4))
