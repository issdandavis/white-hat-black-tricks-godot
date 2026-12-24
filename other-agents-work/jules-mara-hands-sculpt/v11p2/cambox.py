import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from poselib import *
A_ = sys.argv[sys.argv.index('--')+1:]
char=A_[0]
arm, body, clips = load_char_with_anims(f'{char}_p2m2.blend', f'../anim_out/{char}_tasks_cutscenes_v10.glb')
set_action(arm, clips['type_laptop_desk']); f0,f1=clips['type_laptop_desk'].frame_range; set_frame(f0+(f1-f0)*0.5)
for o in bpy.data.objects:
    if o.type=='MESH':
        bb=np.array([o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box])
        print(o.name, 'min',np.round(bb.min(0),3),'max',np.round(bb.max(0),3))
for b in arm.pose.bones:
    if any(k in b.name.lower() for k in ['head','neck','spine']):
        print(b.name, np.round(np.array(arm.matrix_world@b.head),3), np.round(np.array(arm.matrix_world@b.tail),3))
