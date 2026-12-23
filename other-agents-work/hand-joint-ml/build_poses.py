import bpy, sys, json, math
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap, FG
char=sys.argv[-2]; path=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
a.animation_data_clear()
for _o in bpy.data.objects:
    if _o.animation_data: _o.animation_data_clear()
bpy.context.scene.frame_set(0)
for b in a.pose.bones:
    b.rotation_mode='QUATERNION'
    b.matrix_basis.identity()
bpy.context.view_layer.update()
rm=RigMap(a)
M=json.load(open('/workspace/hand-joint-ml/hand_pose_model.json'))
PRESETS = {
    "relaxed": {"index": (14, 20, 12), "middle": (20, 26, 16), "ring": (26, 32, 20), "pinky": (32, 38, 24), "adduct": 7.0, "thumb": (6, 4, 3, 16)},
    "gesture": {"index": (8, 12, 8), "middle": (12, 16, 10), "ring": (16, 20, 12), "pinky": (20, 24, 15), "adduct": 8.0, "thumb": (5, 4, 3, 14)},
    "wave":    {"index": (6, 9, 6), "middle": (8, 11, 7), "ring": (10, 13, 8), "pinky": (12, 15, 9), "adduct": 8.0, "thumb": (6, 4, 3, 12)},
    "typing":  {"index": (22, 34, 18), "middle": (24, 36, 20), "ring": (26, 38, 22), "pinky": (28, 40, 24), "adduct": 6.0, "thumb": (5, 4, 3, 10)},
    "phone":   {"index": (30, 42, 24), "middle": (34, 46, 26), "ring": (38, 50, 28), "pinky": (42, 54, 30), "adduct": 5.0, "thumb": (24, 12, 6, 0)},
    "grip":    {"index": (40, 55, 35), "middle": (45, 60, 38), "ring": (50, 64, 40), "pinky": (55, 68, 42), "adduct": 5.0, "thumb": (22, 14, 8, 4)},
}
def adduction_sign(f, side):
    if f=='middle': return 0.0
    if side=='l': return -1.0 if f=='index' else 1.0
    return 1.0 if f=='index' else -1.0
def apply_preset(p):
    from mathutils import Quaternion, Euler
    rm.reset()
    for side in 'lr':
        for f in FG:
            for j in (1,2,3):
                cx=p[f][j-1]
                q=Quaternion((1,0,0), math.radians(cx))
                if j==1 and p['adduct']:
                    q=q @ Quaternion((0,0,1), math.radians(adduction_sign(f, side)*p['adduct']))
                a.pose.bones[f'{f}_0{j}_{side}'].rotation_quaternion=q
        tx1,tx2,tx3,tz1=p['thumb']
        for j,ang in ((1,tx1),(2,tx2),(3,tx3)):
            q=Quaternion((1,0,0), math.radians(ang))
            if j==1 and tz1:
                q=q @ Quaternion((0,0,1), math.radians((-1.0 if side=='l' else 1.0)*tz1))
            a.pose.bones[f'thumb_0{j}_{side}'].rotation_quaternion=q
    bpy.context.view_layer.update()

def achieved():
    out={}
    for side in 'lr':
        m=rm.measure(side)
        out[side]={f:[round(v,1) for v in m[f]['flex']] for f in FG}
        out[side+'_spread']={f:round(m[f]['spread'],1) for f in FG}
        out[side+'_fp_dip']={f:round(rm.fp_dip(side,f),1) for f in FG}
        out[side+'_thumb']={k:round(v,1) for k,v in m['thumb'].items()}
    return out

lib={'character':char, 'source_mesh':path, 'poses':{}}
rm.reset()
lib['rest_pose_measured']=achieved()
lib['poses']['rig_rest']={'description':'Unposed rig rest (A-pose hands).','bones':rm.bone_rotations(), 'achieved':achieved()}
LEARNED=['relaxed','typing','phone','open_palm','fist','wave']
for pn in LEARNED:
    pose=M['decoded'][pn]['pose']
    rm.apply_anatomical(pose)
    lib['poses']['ml_'+pn]={'description':'Learned pose: decoded by the quadratic coupling model from tracked reference-video hands.',
        'anatomical_angles_deg':pose, 'controls':M['decoded'][pn]['controls'], 'exemplar_median_angles_deg':M['decoded'][pn]['exemplar'],
        'bones':rm.bone_rotations(), 'achieved':achieved()}
for pn,p in PRESETS.items():
    apply_preset(p)
    lib['poses']['preset_'+pn]={'description':'Current hand-keyed preset from jules_mara_animations/build_jules_mara_anims.py (HAND_PRESETS), for comparison.',
        'preset':p, 'bones':rm.bone_rotations(), 'achieved':achieved()}
json.dump(lib, open(f'/workspace/hand-joint-ml/pose_library_{char}.json','w'), indent=1)
for k,v in lib['poses'].items():
    ac=v['achieved']
    print(k, 'L flex', [ac['l'][f] for f in FG], 'fpdip', ac['l_fp_dip'], 'spread', ac['l_spread'], 'thumb', ac['l_thumb'])
