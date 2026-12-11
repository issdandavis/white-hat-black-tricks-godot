"""Quick look at a passes set: python3 md_preview.py <tag> -> renders/<tag>_raw.png (sRGB, over a flat sky)."""
import sys, numpy as np
from PIL import Image
W = "/workspace/cs_moving_day_work"; tag = sys.argv[1]
a = np.load(f"{W}/passes/{tag}_image.npy"); al = np.load(f"{W}/passes/{tag}_alpha.npy")[..., :1]
rgb = np.clip(a[..., :3], 0, None)
rgb = np.where(rgb <= 0.0031308, rgb * 12.92, 1.055 * np.power(np.clip(rgb, 1e-6, None), 1 / 2.4) - 0.055)
sky = np.array([0.55, 0.7, 0.9])
out = np.clip(rgb, 0, 1) * 1 + (1 - al) * sky * 0
out = np.clip(rgb + (1 - al) * sky, 0, 1)
Image.fromarray((out * 255).astype(np.uint8)).save(f"{W}/renders/{tag}_raw_" + __import__("time").strftime("%H%M%S") + ".png"); print("ok")
