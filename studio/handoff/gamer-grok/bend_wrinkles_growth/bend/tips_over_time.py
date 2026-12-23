# blender -b --factory-startup -P tips_over_time.py -- char.blend_or_glb anim.glb clip n out.json
import bpy, sys, json, math
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, n, out = a[:5]; n = int(n)
arm, body, clips = load_char_with_anims(char, anim)
act = clips[clip]; set_action(arm, act)
f0, f1 = act.frame_range
res = {'frames': [], 'tips': {}, 'angles': {}}
names = [f'{f}_0{j}_{s}' for s in 'lr' for f in FINGERS for j in (1,2,3)]
for i in range(n):
    f = f0 + (f1 - f0) * i / max(n - 1, 1)
    set_frame(f)
    res['frames'].append(round(f, 2))
    dg = bpy.context.evaluated_depsgraph_get()
    for s in 'lr':
        for fg in FINGERS:
            k = f'{fg}_{s}'
            res['tips'].setdefault(k, []).append(np.round(bone_pos(arm, f'{fg}_03_{s}', True), 5).tolist())
    for bn in names:
        pb = arm.pose.bones[bn]
        q = pb.rotation_quaternion if pb.rotation_mode == 'QUATERNION' else pb.matrix_basis.to_quaternion()
        res['angles'].setdefault(bn, []).append([round(x, 5) for x in q])
json.dump(res, open(out, 'w'))
print('WROTE', out)
