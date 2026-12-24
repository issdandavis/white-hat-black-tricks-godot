exec(open('typedbg2.py').read().split("for side in ('l','r'):")[0])
import bpy
for o in bpy.data.objects:
    if any(k in o.name.lower() for k in ('key','laptop','base','deck')) or o.type=='MESH' and o!=body:
        bb=[o.matrix_world@__import__('mathutils').Vector(c) for c in o.bound_box]
        print('OBJ',o.name,[round(min(v[k] for v in bb),3) for k in range(3)],[round(max(v[k] for v in bb),3) for k in range(3)])
dg=bpy.context.evaluated_depsgraph_get(); ev=body.evaluated_get(dg); me=ev.to_mesh()
P=np.array([body.matrix_world@v.co for v in me.vertices])
for side in ('l','r'):
  for f in ('thumb','index'):
    ids=[i for i in range(len(P)) if W[i].get(f"{f}_03_{side}",0.0)>0.4]
    Z=P[ids]; k=np.argmin(Z[:,2]); j=np.argmin(Z[:,1])
    t=np.array(arm.matrix_world@arm.pose.bones[f"{f}_03_{side}"].tail)
    d=Z[np.linalg.norm(Z-t,axis=1)<0.012]
    print(side,f,'distal tip bone',np.round(t,4),'distal skin minz %.4f'%Z[k,2],'at',np.round(Z[k],3),'frontmost y %.3f'%Z[j,1],'skin near tip minz %.4f'%(d[:,2].min() if len(d) else -1))
