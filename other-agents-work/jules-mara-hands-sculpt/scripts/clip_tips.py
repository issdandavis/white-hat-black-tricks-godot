import bpy, sys, json
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim, clip, tn = sys.argv[-4:]
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
set_frame(f0 + (f1 - f0) * float(tn))
out={}
for s in 'lr':
    out[s]={f:[round(float(x),3) for x in bone_pos(arm,f'{f}_03_{s}',True)] for f in ['index','middle','ring','pinky','thumb']}
    out[s]['wrist']=[round(float(x),3) for x in bone_pos(arm,f'hand_{s}')]
print('CLIPTIPS', json.dumps(out))
