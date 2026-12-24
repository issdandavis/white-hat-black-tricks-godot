# posed clay in Workbench with cavity + studio light, for shape reading
import bpy, os
src=open('/workspace/jules-mara-hands-sculpt/v11p2/pose_preview_v11.py').read()
marker="apply_cfg(cfg, float(tn))"
src=src.replace(marker, "exec(open('/workspace/jules-mara-hands-sculpt/v11p2/clay.py').read())\n"+marker,1)
wb='''
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'
sh.color_type = 'SINGLE'
sh.single_color = (0.8, 0.6, 0.5)
sh.show_cavity = True
sh.cavity_type = 'BOTH'
sh.curvature_ridge_factor = 1.5
sh.curvature_valley_factor = 1.5
sh.show_shadows = False
try:
    sh.studio_light = os.environ.get('WB_STUDIO', 'studio.sl')
except Exception as e: print('studio', e)
'''
src=src.replace("sc.render.engine = 'BLENDER_EEVEE'", wb+"\nsc.render.engine = 'BLENDER_WORKBENCH'",1)
exec(compile(src,'poseclay_wb','exec'))
