"""Build the keyframed sit_flop action on mara / jules / theo and export each as a glb (rig + meshes + that one action) to art-work/cutscenes/anim/.
usage: blender -b --python md_sit_export.py"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from md_common import *
import md_chars as ch
OUT = "/workspace/college-hacker-game/art-work/cutscenes/anim"; os.makedirs(OUT, exist_ok=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for name in ("mara", "jules", "theo"):
    rig = ch.load_char(name); ch.set_action(rig, f"{name}_idle_relaxed", 40); ch.freeze(rig)
    act = ch.build_sit_action(rig, f"{name}_sit_flop")
    # keep only this action on the rig, at the 24 fps the clips use
    bpy.context.scene.render.fps = 24
    bpy.ops.object.select_all(action="DESELECT")
    rig.select_set(True)
    for o in ch.meshes(rig): o.select_set(True)
    bpy.context.view_layer.objects.active = rig
    path = f"{OUT}/{name}_sit_flop.glb"
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_animations=True, export_animation_mode="ACTIVE_ACTIONS", export_force_sampling=True)
    print("EXPORTED", path, os.path.getsize(path))
    for o in [rig] + ch.meshes(rig): bpy.data.objects.remove(o)
