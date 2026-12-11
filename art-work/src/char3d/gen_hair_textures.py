"""Hair card textures (PIL, ours): a coily short-hair tuft atlas and a single brow-hair strand.
Output: characters/3d/textures/jules_hair_cards_rgba.png (1024x512, 4 tuft variants), jules_brow_strand_rgba.png (64x512)."""
import numpy as np, math, os, random
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../characters/3d/textures")
S = 4  # supersample
def tuft(w, h, seed):
    r = random.Random(seed)
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for _ in range(900):
        x = r.uniform(0.08, 0.92) * w * S; y = h * S * r.uniform(0.80, 1.0)
        L = h * S * r.uniform(0.22, 0.62) * (1 - 0.55 * abs(x / (w * S) - 0.5) * 2)   # shorter at the card edges
        ang = -math.pi / 2 + r.uniform(-0.35, 0.35); rad = r.uniform(9, 17) * S; ph = r.uniform(0, 6.28)
        width = r.uniform(1.2, 2.2) * S
        g = r.uniform(0.6, 1.25)
        col = (int(22 * g), int(17 * g), int(14 * g))
        pts = []; steps = 40
        for i in range(steps + 1):
            t = i / steps
            cx = x + math.cos(ang) * L * t + math.cos(ph + t * 15.0) * rad * (0.4 + t)
            cy = y + math.sin(ang) * L * t + math.sin(ph + t * 15.0) * rad * 0.6 * (0.4 + t)
            pts.append((cx, cy))
        for i in range(steps):
            a = int(255 * (1 - 0.65 * (i / steps)))
            d.line([pts[i], pts[i + 1]], fill=col + (a,), width=max(1, int(width * (1 - 0.5 * i / steps))))
    return im.resize((w, h), Image.LANCZOS)
atlas = Image.new("RGBA", (1024, 512), (0, 0, 0, 0))
for i in range(4):
    atlas.alpha_composite(tuft(256, 512, 11 + i), (i * 256, 0))
# premultiplied-ish colour bleed so the alpha edge isn't light-fringed
rgb = Image.new("RGBA", atlas.size, (20, 15, 12, 255)); rgb.alpha_composite(atlas)
out = rgb.copy(); out.putalpha(atlas.split()[3]); out.save(os.path.join(D, "jules_hair_cards_rgba.png"))
# single tapered brow hair
w, h = 64, 512; im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
for k in range(3):
    x0 = w * S * (0.3 + 0.2 * k); pts = [(x0 + math.sin(t / 30) * 6 * S * (t / (h * S)), h * S - t) for t in range(0, int(h * S * (0.95 - 0.12 * k)), 4)]
    for i in range(len(pts) - 1):
        f = i / len(pts); d.line([pts[i], pts[i + 1]], fill=(24, 17, 13, int(255 * (1 - 0.5 * f))), width=max(1, int((5 - 3 * f) * S)))
im = im.resize((w, h), Image.LANCZOS)
bg = Image.new("RGBA", im.size, (24, 17, 13, 255)); bg.alpha_composite(im); bg.putalpha(im.split()[3])
bg.save(os.path.join(D, "jules_brow_strand_rgba.png")); print("WROTE hair textures")
