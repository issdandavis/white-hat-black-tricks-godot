import sys
src=open('/workspace/jules-mara-hands-sculpt/v11p2/pose_preview_v11.py').read()
marker="apply_cfg(cfg, float(tn))"
src=src.replace(marker, "exec(open('/workspace/jules-mara-hands-sculpt/v11p2/clay.py').read())\n"+marker,1)
exec(compile(src,'poseclay','exec'))
