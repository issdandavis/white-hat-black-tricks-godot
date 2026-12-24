import json
import bpy, sys, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim, clip = sys.argv[-3:]
arm, body, clips = load_char_with_anims(char, anim)
print('CLIPS', sorted(clips))
act = clips[clip]; set_action(arm, act)
f0, f1 = act.frame_range
print('RANGE', f0, f1, 'fps', bpy.context.scene.render.fps)
names = [b.name for b in arm.pose.bones]
prev = None
for f in np.linspace(f0, f1, 6):
    set_frame(f)
    row = {}
    for s in 'lr':
        row['wrist_'+s] = np.round(bone_pos(arm, 'hand_'+s), 3).tolist()
        for fg in FINGERS:
            qs = []
            for j in (1,2,3):
                pb = arm.pose.bones[f'{fg}_0{j}_{s}']
                q = pb.matrix_basis.to_quaternion()
                qs.append(round(math.degrees(q.angle if q.angle <= math.pi else 2*math.pi-q.angle),1))
            row[f'{fg}_{s}'] = qs
    print('F', round(f,1), json.dumps(row))
import json
