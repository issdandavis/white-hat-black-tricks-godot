import bpy, sys, json
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
a = sys.argv[sys.argv.index('--')+1:]
arm, body, clips = load_char_with_anims(a[0], a[1])
set_action(arm, clips[a[2]]); f0,f1 = clips[a[2]].frame_range
set_frame(f0 + (f1-f0)*float(a[3]))
for s in 'lr':
    ax = HandAxes(arm, s)
    print('AXES', s, 'wrist', [round(x,3) for x in bone_pos(arm, f'hand_{s}')], dict(zip(('fwd','palm','across'), [[round(float(x),3) for x in v] for v in ax.posed(arm)]))))
