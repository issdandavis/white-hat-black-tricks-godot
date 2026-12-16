"""Rough screenshot checks (Graphy 2). Reads ../../screenshots-art/*.png (our own captures), saves nothing.
1. route-colour share  (coral / gold / neon-pink-ish pixels)  -> Mirror's Edge rule: route colour must be seen
2. shade colour        (darkest 15 % of pixels: spread = max(RGB)-min(RGB)) -> bounce-light rule: shade is tinted, not grey
Crude colour thresholds, good for trends not exact numbers.  Run: python3 screenshot_check.py [folder]"""
import sys, glob, pathlib
import numpy as np
from PIL import Image
folder = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[2] / "screenshots-art"
print(f"{'file':36}{'coral%':>7}{'gold%':>7}{'pink%':>7}  shade RGB (spread)")
for f in sorted(glob.glob(str(folder / "*_after_*.png"))):
    im = np.asarray(Image.open(f).convert("RGB").resize((480, 270))).astype(float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    coral = (r > 200) & (g < 110) & (60 < b) & (b < 160) & (r - g > 110)
    gold = (r > 220) & (160 < g) & (g < 235) & (b < 120)
    pink = (r > 200) & (g < 130) & (b > 150) & (r - g > 90)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    sh = lum < np.percentile(lum, 15)
    m = [r[sh].mean(), g[sh].mean(), b[sh].mean()]
    print(f"{pathlib.Path(f).name:36}{coral.mean()*100:7.1f}{gold.mean()*100:7.1f}{pink.mean()*100:7.1f}  ({m[0]:.0f},{m[1]:.0f},{m[2]:.0f}) spread {max(m)-min(m):.0f}")
