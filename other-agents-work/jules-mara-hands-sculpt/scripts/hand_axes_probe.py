import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
arm, body, clips = load_char_with_anims(a[0], a[1])
for spec in a[2:]:
    clip, tn = spec.split(':')
    set_action(arm, clips[clip]); f0, f1 = clips[clip].frame_range
    set_frame(f0 + (f1 - f0) * float(tn))
    for s in 'lr':
        ax = HandAxes(arm, s); fwd, palm, acr = ax.posed(arm)
        print('AXES', clip, tn, s, 'fwd', np.round(fwd,3).tolist(), 'palm', np.round(palm,3).tolist(), 'across', np.round(acr,3).tolist(),
              'wrist', np.round(bone_pos(arm, f'hand_{s}'),3).tolist(), 'elbow', np.round(bone_pos(arm, f'lowerarm_{s}'),3).tolist())
