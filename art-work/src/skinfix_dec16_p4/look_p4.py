"""quick Blender workbench look at a lead's head (front / 3-4 / side). usage: -- <glb> <char> <out.png> [shape=w,...] [hidecsv]"""
import bpy, sys, math, os
from mathutils import Vector
argv=sys.argv[sys.argv.index("--")+1:]
SRC,CH,OUT=argv[:3]; SH=argv[3] if len(argv)>3 else ""; HIDE=argv[4].split(",") if len(argv)>4 and argv[4] else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
P=CH.capitalize()
rig=[o for o in bpy.data.objects if o.type=="ARMATURE"][0]
for o in bpy.data.objects:
    if o.type=="MESH":
        if o.name=="Icosphere" or any(h and h in o.name for h in HIDE): o.hide_render=True
        if o.data.shape_keys and SH:
            for kv in SH.split(","):
                k,w=kv.split("="); kb=o.data.shape_keys.key_blocks.get(k)
                if kb: kb.value=float(w)
rig.data.pose_position="REST"
b=rig.data.bones["head"]; hd=rig.matrix_world@b.head_local
ey=[o for o in bpy.data.objects if o.name==P+"_Eye_L"][0]
import numpy as np
ec=np.array([ey.matrix_world@v.co for v in ey.data.vertices]).mean(0)
c=Vector((0,hd.y,ec[2]-0.005))
sc=bpy.context.scene
sc.render.engine="BLENDER_WORKBENCH"; sc.display.shading.light="STUDIO"; sc.display.shading.color_type="TEXTURE"
sc.display.shading.show_cavity=False; sc.render.resolution_x=420; sc.render.resolution_y=480
sc.display.shading.show_shadows=False
cam=bpy.data.objects.new("cam",bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera=cam
cam.data.type="ORTHO"; cam.data.ortho_scale=float(os.environ.get("LOOKZOOM","0.30"))
c=c+Vector((float(os.environ.get("LOOKX","0")),0,float(os.environ.get("LOOKZ","0"))))
import os
outs=[]
for nm,ang in (("front",0),("q34",35),("side",90)):
    a=math.radians(ang); d=Vector((math.sin(a),-math.cos(a),0))
    cam.location=c+d*1.0
    cam.rotation_euler=(math.radians(90),0,a)
    p=OUT.replace(".png","_%s.png"%nm); sc.render.filepath=p; bpy.ops.render.render(write_still=True); outs.append(p)
for mode in ("SOLID",):
    pass
# matcap-like solid grey pass for pure form
sc.display.shading.color_type="SINGLE"; sc.display.shading.single_color=(0.75,0.72,0.7); sc.display.shading.show_cavity=True
for nm,ang in (("formfront",0),("form34",35)):
    a=math.radians(ang); d=Vector((math.sin(a),-math.cos(a),0)); cam.location=c+d*1.0; cam.rotation_euler=(math.radians(90),0,a)
    p=OUT.replace(".png","_%s.png"%nm); sc.render.filepath=p; bpy.ops.render.render(write_still=True); outs.append(p)
open(OUT+".list","w").write("\n".join(outs))
print("LOOK_OK",OUT)
