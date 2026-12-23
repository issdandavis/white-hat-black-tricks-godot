#!/usr/bin/env python3
"""Looks pass step 1: switch authored PNG/JPG imports to VRAM Compressed (mode=2, BC7/BC5 on desktop).
Normal maps (name contains 'normal' or '_nor_gl') get compress/normal_map=1. Skips addons/ and logs/.
Usage: set_vram_compress.py [--dry]"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
n = 0
for imp in sorted(list(root.rglob("*.png.import")) + list(root.rglob("*.jpg.import"))):
    rel = imp.relative_to(root).as_posix()
    if rel.startswith(("addons/", "logs/", ".godot/", "docs/", "assets/cutscenes/")) or rel == "assets/harbor_end_map.png.import":  # 2D UI stays lossless
        continue
    s = imp.read_text()
    if 'importer="texture"' not in s:
        continue
    t = re.sub(r"^compress/mode=\d+", "compress/mode=2", s, flags=re.M)
    t = re.sub(r"^compress/high_quality=\w+", "compress/high_quality=true", t, flags=re.M)
    t = re.sub(r"^mipmaps/generate=\w+", "mipmaps/generate=true", t, flags=re.M)
    if "normal" in imp.name or "_nor_" in imp.name:
        t = re.sub(r"^compress/normal_map=\d+", "compress/normal_map=1", t, flags=re.M)
    if t != s:
        n += 1
        if "--dry" not in sys.argv:
            imp.write_text(t)
print("changed", n)
