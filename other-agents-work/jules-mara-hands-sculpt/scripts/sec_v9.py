import bpy, sys
import numpy as np
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
arm = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
body = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Body')][0]
me=body.data
deps=bpy.context.evaluated_depsgraph_get()
ev=body.evaluated_get(deps).to_mesh()
kb=me.shape_keys.key_blocks[0]
CO=np.array([tuple(k.co) for k in kb.data])
kb=me.shape_keys.key_blocks[0]; B=np.array([tuple(k.co) for k in kb.data])
print('SEC n', len(CO), 'keys', [k.name for k in me.shape_keys.key_blocks], 'mesh-basis maxdiff', round(float(np.abs(CO-B).max()),5))
side='r'; HF=HandFrame(arm,side); W=bone_weights(body)
for f in ['index','middle']:
    ch=HF.chains[f]; seg=[np.linalg.norm(ch[k+1]-ch[k]) for k in range(3)]; total=sum(seg); dl=(ch[3]-ch[2])/seg[2]
    mem=[i for i in range(len(CO)) if sum(W[i].get(f"{f}_0{j}_{side}",0) for j in (1,2,3))>0.5 and CO[i][0]<0]
    tip_s=max(total+(CO[i]-ch[3]).dot(dl) for i in mem)
    out=[]
    for tt in np.arange(0.25,0.96,0.1):
        s=tt*tip_s
        # axis point
        acc=0; c=None
        for q in range(3):
            if s<=acc+seg[q] or q==2:
                d=(ch[q+1]-ch[q])/seg[q]; c=ch[q]+d*(s-acc); break
            acc+=seg[q]
        dn=HF.dorsal_n-d*HF.dorsal_n.dot(d); dn/=np.linalg.norm(dn); lat=np.cross(d,dn); lat/=np.linalg.norm(lat)
        sel=[]
        for i in mem:
            rel=CO[i]-c; a=rel.dot(d)
            if abs(a)<tip_s*0.025: sel.append((rel.dot(lat), rel.dot(dn)))
        a=np.array(sel)
        out.append(f"{tt:.2f}:w{(a[:,0].max()-a[:,0].min())/2*1000:.1f} h{(a[:,1].max()-a[:,1].min())/2*1000:.1f} n{len(sel)}")
    print('SEC', f, ' '.join(out))
