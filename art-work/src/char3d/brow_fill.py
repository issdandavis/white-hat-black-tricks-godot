"""Run AFTER gen_textures_<name>.py. Fills the gaps between brow strokes with a soft dark body so the
brow reads as a brow (not a pale wash) once mipmaps average the thin strokes. usage: brow_fill.py name strength"""
import sys, numpy as np
from PIL import Image, ImageFilter
name, k = sys.argv[1], float(sys.argv[2])
p = f"characters/3d/textures/{name}_brow_rgba.png"
im = Image.open(p).convert("RGBA"); a = im.split()[3]
blur = a.filter(ImageFilter.GaussianBlur(7))
fill = np.clip(np.array(blur, dtype=np.float32) * k, 0, 215)
out = np.maximum(np.array(a, dtype=np.float32), fill).astype(np.uint8)
rgb = np.array(im)[:, :, :3].astype(np.float32)
# stroke-free pixels have junk rgb; set them to the dark brow colour
dark = np.array([22, 14, 11], np.float32) if name == "theo" else np.array([30, 20, 15], np.float32)
m = (np.array(a) < 40)[:, :, None]
rgb = np.where(m, dark, rgb).astype(np.uint8)
Image.fromarray(np.dstack([rgb, out]), "RGBA").save(p); print("filled", p)
