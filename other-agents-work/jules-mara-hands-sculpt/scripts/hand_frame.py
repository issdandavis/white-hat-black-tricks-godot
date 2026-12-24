import bpy, sys
from mathutils import Vector
from collections import defaultdict, Counter
path = sys.argv[-2]; body = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=path)
o = bpy.data.objects[body]; me=o.data
arm = o.parent
mw = o.matrix_world
A = arm.matrix_world
def bh(n): return A @ arm.data.bones[n].head_local
def bt(n): return A @ arm.data.bones[n].tail_local
for side in 'lr':
    idx=bh(f'index_01_{side}'); pky=bh(f'pinky_01_{side}'); mid_t=bt(f'middle_03_{side}')
    fwd=(bh(f'middle_01_{side}')-bh(f'hand_{side}')).normalized()
    across=(idx-pky).normalized()
    n=fwd.cross(across).normalized()
    # thumb side relative to plane
    th=bh(f'thumb_02_{side}')
    # palm center: midpoint of hand bone and middle base
    pc=(bh(f'hand_{side}')+bh(f'middle_01_{side}'))*0.5
    print(side, "normal", tuple(round(c,3) for c in n), "thumb side dot", round((th-pc).dot(n),4), "fwd", tuple(round(c,3) for c in fwd), "across", tuple(round(c,3) for c in across))
    # vertices of hand island
    vg={g.index:g.name for g in o.vertex_groups}
    # boundary edges
    ef=Counter()
    for p in me.polygons:
        for ek in p.edge_keys: ef[ek]+=1
    bnd=[ek for ek,c in ef.items() if c==1]
    # restrict to hand region: vertices with hand/finger weights
    hb=set()
    for v in me.vertices:
        if any(vg.get(g.group,'').endswith('_'+side) and any(k in vg.get(g.group,'') for k in ['hand','thumb','index','middle','ring','pinky','lowerarm']) for g in v.groups):
            hb.add(v.index)
    hbnd=[ek for ek in bnd if ek[0] in hb]
    # group boundary loops
    badj=defaultdict(list)
    for a,b in hbnd: badj[a].append(b); badj[b].append(a)
    seen=set(); loops=[]
    for s in badj:
        if s in seen: continue
        st=[s]; comp=[]; seen.add(s)
        while st:
            i=st.pop(); comp.append(i)
            for j in badj[i]:
                if j not in seen: seen.add(j); st.append(j)
        loops.append(comp)
    for comp in loops:
        cs=[mw@me.vertices[i].co for i in comp]
        c=sum(cs,Vector())/len(cs)
        print("   boundary loop verts", len(comp), "center", tuple(round(x,3) for x in c))
    # nonmanifold?
    print("   nonmanifold edges", sum(1 for c in ef.values() if c>2))
