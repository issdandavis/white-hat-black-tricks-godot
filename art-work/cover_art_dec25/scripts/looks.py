import bpy
sc=bpy.context.scene
for look in ['AgX - Punchy','Punchy','AgX - Medium High Contrast']:
    try:
        sc.view_settings.look=look; print('ok',look)
    except Exception as e: print('fail',look,str(e)[:200])
print('current', sc.view_settings.look, sc.view_settings.view_transform)
try:
    print([v.name for v in sc.view_settings.bl_rna.properties['look'].enum_items])
except Exception as e: print(e)
import os
for root,ds,fs in os.walk('/workspace/gamedev/tools/blender/blender-5.3.0-linux-x64'):
    for f in fs:
        if 'AgX' in f or f.endswith('.ocio'): print(os.path.join(root,f))
