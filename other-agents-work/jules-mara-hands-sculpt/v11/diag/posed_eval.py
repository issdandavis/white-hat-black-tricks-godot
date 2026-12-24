import bpy, sys, numpy as np
from collections import defaultdict
A = sys.argv[sys.argv.index('--')+1:]
blend, anim, clip, tn, out = A[0], A[1], A[2], float(A[3]), A[4]
bpy.ops.wm.open_mainfile(filepath=blend)
arm = [o for o in bpy.data.objects if o.type=='ARMATURE'][0]
body = bpy.data.objects[[o.name for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]]
before=set(bpy.data.actions)
bpy.ops.import_scene.gltf(filepath=anim)
acts=[a for a in bpy.data.actions if a not in before]
act=[a for a in acts if a.name.split('|')[-1]==clip][0]
if arm.animation_data is None: arm.animation_data_create()
arm.animation_data.action=act
try: arm.animation_data.action_slot=act.slots[0]
except Exception as e: print('slot',e)
f0,f1=act.frame_range
hg={g.index for g in body.vertex_groups if any(k in g.name for k in ['hand_','index_','middle_','ring_','pinky_','thumb_'])}
def stats(tag):
    dg=bpy.context.evaluated_depsgraph_get()
    ev=body.evaluated_get(dg); me=ev.to_mesh()
    hw=np.array([sum(g.weight for g in v.groups if g.group in hg) for v in body.data.vertices])
    ef=defaultdict(list)
    for p in me.polygons:
        for ek in p.edge_keys: ef[ek].append(p.index)
    fn=np.array([p.normal[:] for p in me.polygons])
    ang=[];ln=[]
    for ek,fs in ef.items():
        if len(fs)!=2 or not(hw[ek[0]]>0.3 and hw[ek[1]]>0.3): continue
        ang.append(np.degrees(np.arccos(np.clip(fn[fs[0]]@fn[fs[1]],-1,1))))
        ln.append((me.vertices[ek[0]].co-me.vertices[ek[1]].co).length*1000)
    ang=np.array(ang); ln=np.array(ln)
    # corner normal vs face normal: how far shading normal is from geometric (large = smoothing across sharp bends)
    print('POSED', tag, 'hand edges', len(ang), 'dihedral median', round(float(np.median(ang)),2), 'p90', round(float(np.percentile(ang,90)),2), 'p99', round(float(np.percentile(ang,99)),2), 'frac>20', round(float((ang>20).mean()),3), 'frac>35', round(float((ang>35).mean()),3), 'edge mm median', round(float(np.median(ln)),2))
    co=np.array([v.co[:] for v in me.vertices]); np.save(out+'_'+tag+'.npy', co)
    ev.to_mesh_clear()
stats('rest')
bpy.context.scene.frame_set(int(round(f0+(f1-f0)*tn)))
bpy.context.view_layer.update()
stats('posed')
