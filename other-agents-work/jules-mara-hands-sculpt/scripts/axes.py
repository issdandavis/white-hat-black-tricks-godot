import bpy, sys
import numpy as np
char = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=char)
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
A = arm.matrix_world
for side in 'lr':
    for n in [f'hand_{side}', f'lowerarm_{side}', f'middle_01_{side}', f'index_01_{side}', f'thumb_01_{side}']:
        b = arm.data.bones[n]
        M = np.array((A @ b.matrix_local).to_3x3())
        y = (np.array(A @ b.tail_local) - np.array(A @ b.head_local)); y/=np.linalg.norm(y)
        print("AX", n, "X", np.round(M[:,0],3), "Y", np.round(M[:,1],3), "Z", np.round(M[:,2],3), "bonedir", np.round(y,3))
    # palm normal
    h=lambda n: np.array(A @ arm.data.bones[n].head_local)
    t=lambda n: np.array(A @ arm.data.bones[n].tail_local)
    fwd = h(f'middle_01_{side}') - h(f'hand_{side}'); fwd/=np.linalg.norm(fwd)
    across = h(f'index_01_{side}') - h(f'pinky_01_{side}'); across/=np.linalg.norm(across)
    n = np.cross(fwd, across); n/=np.linalg.norm(n)
    pc=(h(f'hand_{side}')+h(f'middle_01_{side}'))*0.5
    s=np.sign((t(f'thumb_03_{side}')-pc).dot(n))
    print("PALM_N", side, np.round(n*s,3), "fwd", np.round(fwd,3), "across(to index)", np.round(across,3))
