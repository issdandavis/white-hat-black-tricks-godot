import bpy, sys
import numpy as np
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
mw=o.matrix_world
cn=np.array([tuple(l.normal) for l in me.loops])
vn=np.array([tuple(v.normal) for v in me.vertices])
hv=set(v.index for v in me.vertices if abs((mw@v.co).x)>0.3 and (mw@v.co).z<1.27)
hl=[l.index for l in me.loops if l.vertex_index in hv]
d=np.degrees(np.arccos(np.clip((cn[hl]*vn[[me.loops[i].vertex_index for i in hl]]).sum(1),-1,1)))
print("hand loops", len(hl), "angle corner-vs-vertex normal deg pct", np.percentile(d,[50,90,99,100]))
# split?
from collections import defaultdict
per=defaultdict(list)
for i in hl: per[me.loops[i].vertex_index].append(tuple(np.round(cn[i],3)))
print("hand verts with >1 distinct corner normal", sum(1 for v in per.values() if len(set(v))>1), "of", len(per))
