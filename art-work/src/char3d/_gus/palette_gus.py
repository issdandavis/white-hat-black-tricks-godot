"""Gus* palette swatch sheet (Pillow). usage: python3 _gus/palette_gus.py <out.png>"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
from PIL import Image, ImageDraw, ImageFont
import artlib
def font(kind, size):
    path = [v for k, v in vars(artlib).items() if isinstance(v, dict) and kind in v][0][kind]
    return ImageFont.truetype(path, size)
SW = [("Skin, base", "#A47E63", "olive, weathered"), ("Skin, shadow", "#8B654E", "sun-darkened"), ("Lips", "#87594F", ""),
      ("Eyes, hazel", "#5C583A", "olive-grey, amber collar"), ("Hair + mustache", "#B3ADA4", "salt"), ("Hair, dark strands", "#6F6A64", "pepper"),
      ("Work shirt", "#8FA6BA", "faded transit blue poplin"), ("Sweater vest", "#252B39", "navy knit"), ("Work trousers", "#3B3E45", "charcoal poly-wool"),
      ("Shoes", "#1D1B1A", "black leather, dark sole"), ("Skipper's cap", "#1E283A", "navy wool felt"), ("Cap visor", "#101113", "black, glossy"),
      ("Watch steel", "#A2A6AA", "brushed, metallic"), ("Watch face", "#E6DFCC", "cream dial"), ("ACCENT: brass pin", "#A8843A", "ship's-wheel pin")]
BG, INK, SUB = (28, 30, 36), (240, 236, 228), (165, 168, 176)
cols, cw, ch, pad, top = 5, 300, 230, 22, 130
W = cols * cw + (cols + 1) * pad; H = top + 3 * (ch + pad) + 60
im = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(im)
d.text((pad, 26), "GUS*  ·  palette  ·  the last-bus driver", font=font("title", 50), fill=INK)
d.text((pad + 2, 88), "Hex = albedo (sRGB) as built in Blender. One accent only: antique brass. No coral (coral #FF3D6B stays route-only).", font=font("ui", 21), fill=SUB)
for i, (n, hx, note) in enumerate(SW):
    x = pad + (i % cols) * (cw + pad); y = top + (i // cols) * (ch + pad)
    c = tuple(int(hx[k:k + 2], 16) for k in (1, 3, 5))
    d.rectangle([x, y, x + cw, y + ch - 78], fill=c, outline=(255, 204, 64) if "ACCENT" in n else (70, 72, 80), width=4 if "ACCENT" in n else 1)
    d.rectangle([x, y + ch - 78, x + cw, y + ch], fill=(38, 41, 48))
    d.text((x + 12, y + ch - 70), n, font=font("ui", 22), fill=INK)
    d.text((x + 12, y + ch - 42), hx + ("  ·  " + note if note else ""), font=font("ui", 16), fill=SUB)
d.text((pad, H - 40), "White Hat, Black Tricks · Graphy 2 · Dec 9, 2026 · original design", font=font("ui", 18), fill=(120, 122, 130))
im.save(sys.argv[1]); print("WROTE", sys.argv[1])
