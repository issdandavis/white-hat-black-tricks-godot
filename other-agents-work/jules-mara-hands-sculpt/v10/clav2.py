import bpy, sys, json, math
import numpy as np
from mathutils import Quaternion, Vector, Matrix
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim, cfg_path = sys.argv[sys.argv.index('--')+1:][:3]
cfg=json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips['type_laptop_desk']); f0,f1=clips['type_laptop_desk'].frame_range; set_frame(f0+(f1-f0)*0.5)
axes={s:HandAxes(arm,s) for s in 'lr'}
def apply():
  for s in 'lr':
    c=cfg['arms'][s]
    solve_arm_ik(arm,s,c['wrist'],c.get('pole',[0,0.3,0]))
    orient_hand(arm,s,axes[s],c['fwd'],c['palm'])
    fg=c['fingers']; set_fingers(arm,s,fg['curls'],fg.get('adduct',0),tuple(fg['thumb']))
for s in 'lr':
    cb=arm.pose.bones[f'clavicle_{s}']; ub=arm.pose.bones[f'upperarm_{s}']
    print('CLAVDIR',s,'clav head',np.round(bone_pos(arm,f'clavicle_{s}'),3),'tail',np.round(bone_pos(arm,f'clavicle_{s}',True),3))
base={s:(bone_pos(arm,f'upperarm_{s}').copy()) for s in 'lr'}
for axis in [(1,0,0),(0,1,0),(0,0,1)]:
  for ang in (15,-15):
    saved={s:arm.pose.bones[f'clavicle_{s}'].matrix_basis.copy() for s in 'lr'}
    for s in 'lr':
        pb=arm.pose.bones[f'clavicle_{s}']; pb.rotation_mode='QUATERNION'
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(axis, math.radians(ang))
    bpy.context.view_layer.update()
    sh={s:np.round(bone_pos(arm,f'upperarm_{s}')-base[s],4).tolist() for s in 'lr'}
    apply()
    tips={s:{f:[round(float(x),4) for x in bone_pos(arm,f'{f}_03_{s}',True)][1:] for f in ['index','middle']} | {'wrist':np.round(bone_pos(arm,f'hand_{s}'),4).tolist()} for s in 'lr'}
    print('CLAVTEST',axis,ang,'shoulder_shift',sh,'tips',tips)
    for s in 'lr': arm.pose.bones[f'clavicle_{s}'].matrix_basis=saved[s]
    bpy.context.view_layer.update()
