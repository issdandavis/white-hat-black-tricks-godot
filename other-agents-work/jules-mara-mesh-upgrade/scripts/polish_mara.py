
import sys, os
sys.path.insert(0, "/workspace/jules-mara-mesh-upgrade/scripts")
import bpy

# Re-import helper functions from repair_jules_mara by executing only up to def process_jules
src = open("/workspace/jules-mara-mesh-upgrade/scripts/repair_jules_mara.py").read()
helpers = src.split("def process_jules():")[0]
ns = {}
exec(helpers, ns)

OUT_DIR = "/workspace/jules-mara-mesh-upgrade/exports"
TEX_DIR = "/workspace/jules-mara-mesh-upgrade/textures"

print("================ POLISHING MARA ================")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath="/workspace/college-hacker-game/art-work/characters/3d/mara.glb")

ico = bpy.data.objects.get("Icosphere")
if ico:
    bpy.data.objects.remove(ico, do_unlink=True)

za_sl = ns["remove_zero_area_faces"](bpy.data.objects["Mara_Sole_L"])
za_sr = ns["remove_zero_area_faces"](bpy.data.objects["Mara_Sole_R"])

apron = bpy.data.objects["Mara_Apron"]
pocket = bpy.data.objects["Mara_ApronPocket"]
top = bpy.data.objects["Mara_Top"]
pants = bpy.data.objects["Mara_Pants"]

p_top, _ = ns["enforce_clearance_and_snug"](apron, [top], min_clear=0.009, max_dist=None, z_min=0.92, z_max=1.60, smooth_iters=2)
p_pants, _ = ns["enforce_clearance_and_snug"](apron, [pants], min_clear=0.010, max_dist=None, z_min=0.40, z_max=1.05, smooth_iters=2)
ns["transfer_weights_from_sources"](apron, [top, pants], k=8)
ns["smooth_mesh_normals"](apron, clear_custom=True, recalc_outward=True)
print(f"  [FIX] Mara_Apron: pushed outside Top={p_top}v, Pants={p_pants}v, transferred lockstep weights")

ns["enforce_clearance_and_snug"](pocket, [apron], min_clear=0.004, max_dist=0.010, smooth_iters=1)
ns["transfer_weights_from_sources"](pocket, [apron], k=6)
ns["smooth_mesh_normals"](pocket, clear_custom=True, recalc_outward=True)

# Keep Mara_ApronStrap_L/R clean without pulling into neckline cutout!
for sname in ["Mara_ApronStrap_L", "Mara_ApronStrap_R"]:
    st = bpy.data.objects[sname]
    sp, _ = ns["enforce_clearance_and_snug"](st, [top], min_clear=0.003, max_dist=None, z_min=0.95, z_max=1.34, smooth_iters=2)
    ns["transfer_weights_from_sources"](st, [top], k=6)
    ns["smooth_mesh_normals"](st, clear_custom=True, recalc_outward=True)
    print(f"  [FIX] {sname}: pushed={sp}, clean neckline preserved, transferred weights from Mara_Top")

for tname in ["Mara_ApronBow_L", "Mara_ApronBow_R", "Mara_ApronTail_L", "Mara_ApronTail_R", "Mara_ApronTies"]:
    to = bpy.data.objects.get(tname)
    if to:
        ns["transfer_weights_from_sources"](to, [top, pants], k=6)
        ns["smooth_mesh_normals"](to, clear_custom=True, recalc_outward=True)

for bname in ["Mara_Button_1", "Mara_Button_2", "Mara_Button_3"]:
    bo = bpy.data.objects.get(bname)
    if bo:
        ns["transfer_weights_from_sources"](bo, [top], k=6)

body = bpy.data.objects["Mara_Body"]
contam = ns["clean_hand_weights_and_normals"](body, "Mara")
print(f"  [FIX] Mara_Body: cleaned hand weights (contam fixed={contam}), smoothed knuckle weights & normals")

for cname in ["Mara_Top", "Mara_Pants", "Mara_HairBun", "Mara_HairTie"]:
    o = bpy.data.objects.get(cname)
    if o:
        ns["smooth_mesh_normals"](o, clear_custom=True, recalc_outward=True)

eye_img = ns["generate_stylized_eye_texture"](
    f"{TEX_DIR}/mara_eye_upgraded.png",
    iris_outer_rgb=(0.10, 0.14, 0.07),
    iris_mid_rgb=(0.24, 0.34, 0.17),
    iris_inner_rgb=(0.44, 0.38, 0.18),
)
ns["upgrade_materials"]("Mara", eye_img)

arm = bpy.data.objects["Mara_Rig"]
assert len(arm.data.bones) == 55

out_glb = f"{OUT_DIR}/mara.glb"
bpy.ops.export_scene.gltf(
    filepath=out_glb,
    export_format='GLB',
    export_animations=True,
    export_skins=True,
    export_all_influences=False,
    export_texcoords=True,
    export_normals=True,
    export_materials='EXPORT',
)
print(f"  [OK] Exported {out_glb} ({os.path.getsize(out_glb)/1024/1024:.2f} MB), bones={len(arm.data.bones)}")
