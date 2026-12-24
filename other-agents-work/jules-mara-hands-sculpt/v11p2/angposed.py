import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A_ = sys.argv[sys.argv.index('--')+1:]
def pose(char, blend, clip, tn, cfg_path):
    cfg = json.load(open(cfg_path)) if cfg_path!='none' else {}
    arm, body, clips = load_char_with_anims(blend, f'../anim_out/{char}_tasks_cutscenes_v10.glb')
    if clip!='rest':
        set_action(arm, clips[clip]); f0,f1=clips[clip].frame_range
        set_frame(f0+(f1-f0)*float(tn))
    else:
        if arm.animation_data: arm.animation_data.action=None
        for pb in arm.pose.bones: pb.matrix_basis.identity()
        bpy.context.view_layer.update()
    axes={s:HandAxes(arm,s) for s in 'lr'}
    for s, rots in cfg.get('clav', {}).items():
        pb = arm.pose.bones.get(f'clavicle_{s}')
        if pb is None: continue
        pb.rotation_mode='QUATERNION'
        for ax,ang in rots:
            v={'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[ax]
            pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(v, math.radians(ang))
    bpy.context.view_layer.update()
    for s_, c in cfg.get('arms', {}).items():
        if 'wrist' in c: solve_arm_ik(arm, s_, c['wrist'], c.get('pole', [0, 0.3, 0]))
        if 'fwd' in c: orient_hand(arm, s_, axes[s_], c['fwd'], c['palm'])
        if 'fingers' in c:
            fg=c['fingers']; set_fingers(arm, s_, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
    _b={pb.name: pb.matrix_basis.copy() for pb in arm.pose.bones}
    if arm.animation_data: arm.animation_data.action=None
    for pb in arm.pose.bones: pb.matrix_basis=_b[pb.name]
    bpy.context.view_layer.update()
    return arm, body
def info(arm, side):
    out={}
    for f in ['index','middle','ring','pinky','thumb']:
        ds=[]
        for j in (1,2,3):
            pb=arm.pose.bones[f'{f}_0{j}_{side}']
            ds.append(np.array(pb.tail)-np.array(pb.head))
        angs=[]
        for k in range(2):
            a,b=ds[k]/np.linalg.norm(ds[k]), ds[k+1]/np.linalg.norm(ds[k+1])
            angs.append(math.degrees(math.acos(np.clip(a.dot(b),-1,1))))
        # bend sign: compare with palm dir
        fwd,palm,acr=axes_p
        out[f]=angs
    return out
