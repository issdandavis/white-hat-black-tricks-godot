import bpy, sys, numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
if arm.animation_data: arm.animation_data.action=None
for pb in arm.pose.bones: pb.matrix_basis.identity()
bpy.context.view_layer.update()
HF=HandFrame(arm,'r'); me=body.data
for f in ['index','middle','ring','pinky']:
    ch=[np.array(x) for x in HF.chains[f]]
    seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg)
    vg={g.index:g.name for g in body.vertex_groups}
    names={f'{f}_0{j}_r' for j in (1,2,3)}
    S=[]
    for v in me.vertices:
        w=sum(g.weight for g in v.groups if vg[g.group] in names)
        if w<0.5: continue
        p=np.array(v.co); best=None
        acc=0
        for k in range(3):
            d=ch[k+1]-ch[k]; t=np.clip((p-ch[k]).dot(d)/d.dot(d),0,1); q=ch[k]+d*t; dist=np.linalg.norm(p-q)
            if best is None or dist<best[0]: best=(dist,acc+t*seg[k])
            acc+=seg[k]
        S.append(best[1]*1000)
    S=np.sort(S)
    # cluster
    cl=[]; 
    for s in S:
        if cl and s-cl[-1][-1]<0.6: cl[-1].append(s)
        else: cl.append([s])
    print(f,'len',round(total*1000,1),'verts',len(S),'rings',len(cl))
    print('  ring pos mm:', ' '.join('%.1f'%np.mean(c) for c in cl))
    print('  spacing:', ' '.join('%.1f'%(np.mean(cl[i+1])-np.mean(cl[i])) for i in range(len(cl)-1)))
