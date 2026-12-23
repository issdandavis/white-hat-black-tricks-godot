import bpy, sys, bmesh, numpy as np
argv=sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=argv[0])
for nm in ("Jules_Hoodie","Jules_TeeCollar","Jules_HoodRoll"):
    o=bpy.data.objects[nm]; me=o.data; X=np.array([o.matrix_world@v.co for v in me.vertices])
    bm=bmesh.new(); bm.from_mesh(me); nb={}
    for e in bm.edges:
        if e.is_boundary: a,b=e.verts[0].index,e.verts[1].index; nb.setdefault(a,[]).append(b); nb.setdefault(b,[]).append(a)
    comp={}; loops=[]
    for s in nb:
        if s in comp: continue
        st=[s]; comp[s]=len(loops); cur=[]
        while st:
            u=st.pop(); cur.append(u)
            for w in nb[u]:
                if w not in comp: comp[w]=len(loops); st.append(w)
        loops.append(cur)
    for l in sorted(loops,key=lambda l:-X[l][:,2].mean())[:8]:
        R=X[l]; print(nm,"loop n",len(l),"z",R[:,2].min().round(3),R[:,2].max().round(3),"x",R[:,0].min().round(3),R[:,0].max().round(3),"y",R[:,1].min().round(3),R[:,1].max().round(3))
