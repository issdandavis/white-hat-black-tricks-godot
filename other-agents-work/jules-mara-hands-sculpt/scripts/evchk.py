import bpy, numpy as np
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
kb=me.shape_keys.key_blocks[0]
B=np.array([tuple(k.co) for k in kb.data])
M=np.array([tuple(v.co) for v in me.vertices])
dg=bpy.context.evaluated_depsgraph_get()
ev=body.evaluated_get(dg).to_mesh()
E=np.array([tuple(v.co) for v in ev.vertices])
print('EV n',len(B),len(E))
print('EV basis-mesh maxdiff', np.abs(B-M).max(), ' basis-eval maxdiff', np.abs(B-E).max() if len(E)==len(B) else 'n/a')
print('EV mods',[ (m.type, m.name) for m in body.modifiers])
print('EV shapekeys', [(k.name, round(k.value,3), k.mute) for k in me.shape_keys.key_blocks][:3], 'use_relative', me.shape_keys.use_relative)
for i in [2666,12060]:
    print('EV',i,np.round(B[i],4),np.round(M[i],4),np.round(E[i],4))
# drivers?
print('EV anim', body.data.shape_keys.animation_data)
