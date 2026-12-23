import bpy, sys, json, math
sys.path.insert(0, '/workspace/hand-joint-ml')
from rig_apply import RigMap
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=sys.argv[-1])
a=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
rm=RigMap(a)
for f in ['index','middle','ring','pinky']:
    rm.reset()
    row=[]
    for d in [-20,0,20,40]:
        rm.set_local(f'{f}_03_l', d,0,0)
        row.append((d, round(rm.measure('l')[f]['flex'][2],1)))
    print(f,row)
    # with pip bent
    rm.reset(); rm.set_local(f'{f}_02_l', 40,0,0)
    row=[]
    for d in [-20,0,20,40]:
        rm.set_local(f'{f}_03_l', d,0,0)
        row.append((d, round(rm.measure('l')[f]['flex'][2],1)))
    print('  pip40',row)
