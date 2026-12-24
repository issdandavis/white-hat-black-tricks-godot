import sys
src=open('/workspace/jules-mara-hands-sculpt/v11p2/pose_preview_v11.py').read()
marker="apply_cfg(cfg, float(tn))"
src=src.replace(marker, "exec(open('/workspace/jules-mara-hands-sculpt/v11p2/clay.py').read())\n"+marker,1)

src = src.replace("if os.environ.get('LIGHT', 'soft') == 'hard':", "if os.environ.get('RAKE','0')=='1':\n    import math as _m\n    _ld=bpy.data.lights.new('SUNR','SUN'); _ld.energy=float(os.environ.get('RAKE_E','2.2')); _ld.angle=0.05\n    _lo=bpy.data.objects.new('SUNR',_ld); bpy.context.scene.collection.objects.link(_lo)\n    _lo.rotation_euler=(_m.radians(float(os.environ.get('RAKE_X','62'))),0,_m.radians(float(os.environ.get('RAKE_Z','-110'))))\n    w_strength=float(os.environ.get('RAKE_W','0.18'))\nelif os.environ.get('LIGHT', 'soft') == 'hard':",1)
exec(compile(src,'poseclay','exec'))
