
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/college-hacker-game/art-work/characters/3d/jules.glb")
m = bpy.data.materials["Jules_Eye"]
print("=== Jules_Eye nodes ===")
for n in m.node_tree.nodes:
    print(" ", n.type, n.name, getattr(n, "image", None))
for l in m.node_tree.links:
    print("  LINK:", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)

# Also check Eye_L UV layers and bone rest vs pose in jules_tasks_cutscenes.glb
eo = bpy.data.objects["Jules_Eye_L"]
print("UV layers:", [u.name for u in eo.data.uv_layers])
print("Eye_L loc/rot/scale:", eo.location[:], eo.rotation_euler[:], eo.scale[:])
print("Eye_L parent:", eo.parent.name if eo.parent else None)

# Check Mara_Eye too
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/college-hacker-game/studio/handoff/gamer-grok/jules_mara_animations/jules_tasks_cutscenes.glb")
for aname in ["talk_excited_explain", "sit_talk_hangout"]:
    act = bpy.data.actions.get(aname)
    if not act: continue
    for layer in getattr(act, "layers", []):
        for strip in getattr(layer, "strips", []):
            for bag in getattr(strip, "channelbags", []):
                vals = [(fc.data_path, fc.array_index, round(fc.evaluate(15), 4)) for fc in bag.fcurves if "eye." in fc.data_path and "rotation" in fc.data_path]
                print(f"Anim {aname} eye rot @f15:", vals)
