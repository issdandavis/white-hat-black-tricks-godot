import bpy, sys, json
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
args = sys.argv[sys.argv.index('--')+1:]
char, anim, clip, tn, cfg_path, out = args[:6]
cfg = json.load(open(cfg_path))
arm, body, clips = load_char_with_anims(char, anim)
set_action(arm, clips[clip])
f0, f1 = clips[clip].frame_range
set_frame(f0 + (f1 - f0) * float(tn))
axes = {s: HandAxes(arm, s) for s in 'lr'}
report = {}
for side, c in cfg.get('arms', {}).items():
    if 'wrist' in c:
        w = solve_arm_ik(arm, side, c['wrist'], c.get('pole', [0, 0.3, 0]))
        report[f'wrist_{side}'] = np.round(w, 4).tolist()
    if 'fwd' in c:
        orient_hand(arm, side, axes[side], c['fwd'], c['palm'])
    if 'fingers' in c:
        fg = c['fingers']
        set_fingers(arm, side, fg['curls'], fg.get('adduct', 0), tuple(fg.get('thumb', (5,4,3,10))))
    fwd, palm, acr = axes[side].posed(arm)
    report[f'axes_{side}'] = dict(fwd=np.round(fwd,3).tolist(), palm=np.round(palm,3).tolist())
    for f in FINGERS:
        report[f'tip_{f}_{side}'] = np.round(bone_pos(arm, f'{f}_03_{side}', True), 4).tolist()
    report[f'knuckle_mid_{side}'] = np.round(bone_pos(arm, f'middle_01_{side}'), 4).tolist()
    report[f'elbow_{side}'] = np.round(bone_pos(arm, f'lowerarm_{side}'), 4).tolist()
print("REPORT", json.dumps(report))
bpy.ops.wm.save_as_mainfile(filepath=out)
