import bpy, numpy as np, sys
sys.path.append('/workspace/jules-mara-hands-sculpt/scripts')
from handlib import *
body=[o for o in bpy.data.objects if o.type=='MESH' and o.name.endswith('_Body')][0]
me=body.data
print('custom', me.has_custom_normals, 'attrs', [(a.name,a.domain,a.data_type) for a in me.attributes])
hv=set(hand_vert_indices(me))
# compare loop normals vs computed smooth
ln=np.array([tuple(l.normal) for l in me.loops])
vl=np.array([l.vertex_index for l in me.loops])
vn=np.array([tuple(v.normal) for v in me.vertices])
d=np.degrees(np.arccos(np.clip((ln*vn[vl]).sum(1),-1,1)))
m=np.isin(vl,list(hv))
print('loop vs vert normal angle hand: mean %.2f max %.2f pct>10 %.3f'%(d[m].mean(), d[m].max(), (d[m]>10).mean()))
print('smooth polys', sum(p.use_smooth for p in me.polygons), len(me.polygons))
for s in body.material_slots:
    mt=s.material
    if mt and mt.use_nodes:
        for n in mt.node_tree.nodes:
            print(mt.name, n.type, n.name)
