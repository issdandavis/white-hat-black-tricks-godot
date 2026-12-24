import bpy, sys, json
import numpy as np
from mathutils import Quaternion, Vector
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
char, anim = sys.argv[sys.argv.index('--')+1:][:2]
arm, body, clips = load_char_with_anims(char, anim)
print('BONES', [b.name for b in arm.pose.bones if any(k in b.name.lower() for k in ['clav','shoulder','spine','chest','neck'])])
set_action(arm, clips['type_laptop_desk']); f0,f1=clips['type_laptop_desk'].frame_range; set_frame(f0+(f1-f0)*0.5)
for b in arm.pose.bones:
    if 'clav' in b.name.lower() or 'shoulder' in b.name.lower():
        print('CLAV', b.name, 'basis', b.matrix_basis.to_quaternion(), 'parent', b.parent.name if b.parent else None)
