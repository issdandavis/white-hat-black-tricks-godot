import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A_=sys.argv[sys.argv.index('--')+1:]
arm, body, clips = load_char_with_anims('mara_p2m2.blend', '../anim_out/mara_tasks_cutscenes_v10.glb')
for o in bpy.data.objects:
    if o.type=='MESH':
        bb=np.array([o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box])
        print(o.name, len(o.data.vertices), np.round(bb.min(0),3), np.round(bb.max(0),3))
