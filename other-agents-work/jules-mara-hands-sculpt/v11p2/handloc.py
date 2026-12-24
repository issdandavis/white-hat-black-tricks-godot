import bpy, sys, json
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char,anim,clip,tn,cfg_path=sys.argv[sys.argv.index('--')+1:][:5]
cfg=json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip]); f0,f1=clips[clip].frame_range; set_frame(f0+(f1-f0)*float(tn))
axes={s:HandAxes(arm,s) for s in 'lr'}
for s, rots in cfg.get('clav', {}).items():
    pb=arm.pose.bones.get(f'clavicle_{s}')
    pb.rotation_mode='QUATERNION'
    for ax,ang in rots:
        pb.rotation_quaternion=pb.rotation_quaternion@Quaternion({'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax],math.radians(ang))
bpy.context.view_layer.update()
for side,c in cfg.get('arms',{}).items():
    if 'wrist' in c: solve_arm_ik(arm, side, c['wrist'], c.get('pole',[0,0.3,0]))
    if 'fwd' in c: orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg=c['fingers']; set_fingers(arm, side, fg['curls'], fg.get('adduct',0), tuple(fg.get('thumb',(5,4,3,10))))
bpy.context.view_layer.update()
print('BONES',[b.name for b in arm.pose.bones if 'hand' in b.name])
for side in 'lr':
    for bn in ['hand','middle_01','middle_03','thumb_03']:
        for nm in [f'{bn}_{side}', f'{side}_{bn}']:
            if nm in arm.pose.bones:
                pb=arm.pose.bones[nm]; print(side,nm,[round(x,3) for x in arm.matrix_world@pb.head],[round(x,3) for x in arm.matrix_world@pb.tail])
