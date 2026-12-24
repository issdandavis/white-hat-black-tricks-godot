import sys,bpy
src=open('/workspace/jules-mara-hands-sculpt/v11p2/pose_preview_v11.py').read()
hide=chr(10).join(['for o in bpy.data.objects:', '    if chr(95)+chr(110)+chr(97)+chr(105)+chr(108)+chr(95) in o.name.lower(): o.hide_render=True', ''])
pre=chr(10).join([hide, "exec(open('/workspace/jules-mara-hands-sculpt/v11p2/clay.py').read())", ''])
src=src.replace('apply_cfg(cfg, float(tn))', pre+'apply_cfg(cfg, float(tn))',1)
exec(compile(src,'pcn','exec'))
