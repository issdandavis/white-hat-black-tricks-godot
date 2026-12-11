import bpy, sys, math, os
BV="/workspace/college-hacker-game/art-work/vendor/cmu_bvh"
files=sys.argv[sys.argv.index("--")+1:]
for fn in files:
    before=set(bpy.data.objects)
    bpy.ops.import_anim.bvh(filepath=os.path.join(BV,fn+".bvh"),global_scale=1.0,frame_start=1,use_fps_scale=False,update_scene_fps=False,update_scene_duration=False,rotate_mode="NATIVE",axis_forward="-Z",axis_up="Y")
    src=[o for o in bpy.data.objects if o not in before][0]
    n=int(src.animation_data.action.frame_range[1]); sc=bpy.context.scene
    def g(f):
        sc.frame_set(f); m=src.matrix_world
        H=m@src.pose.bones["Hips"].matrix
        p=H.to_translation(); fw=H.to_3x3()@__import__('mathutils').Vector((0,0,1))
        lh=(m@src.pose.bones["LeftHand"].matrix).to_translation().z; rh=(m@src.pose.bones["RightHand"].matrix).to_translation().z
        lf=(m@src.pose.bones["LeftFoot"].matrix).to_translation().z; rf=(m@src.pose.bones["RightFoot"].matrix).to_translation().z
        return p, math.degrees(math.atan2(fw.y,fw.x)), lh, rh, lf, rf
    _,_,_,_,_,_=g(1); hip0=g(1)[0].z
    print("FILE",fn,"frames",n,"sec",round(n/120,1),"hipT",round(hip0,1))
    prev=None; step=60
    for f in range(2,n,step):
        p,yw,lh,rh,lf,rf=g(f)
        sp=0 if prev is None else (p-prev).xy.length/(step/120)
        print(f" t{(f-1)/120:5.1f} sp{sp:6.1f} yaw{yw:6.0f} hz{p.z:5.1f} hands{lh:5.1f}{rh:5.1f} feet{lf:5.1f}{rf:5.1f}")
        prev=p
    bpy.data.objects.remove(src)
