"""Pass 5 comparison sheets (Graphy 2, Dec 16)."""
from PIL import Image, ImageDraw, ImageFont
R = "/workspace/college-hacker-game/art-work"
B3 = R + "/renders_skinfix_dec16/after_p3"; BB = R + "/renders_skinfix_dec16_p4/before_p3"; A5 = R + "/renders_skinfix_dec16_p5/after_p5"
OUT = R + "/renders_skinfix_dec16_p5"
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15); FS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
def tile(p, crop, w=300):
    im = Image.open(p).convert("RGB"); W, H = im.size
    im = im.crop((int(crop[0]*W), int(crop[1]*H), int(crop[2]*W), int(crop[3]*H)))
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def sheet(title, cols, rows, out, w=300):
    tiles = [[tile(p, c, w) for p, c in r[1]] for r in rows]
    tw = max(t.width for r in tiles for t in r); th = max(t.height for r in tiles for t in r)
    LW = 130; TH = 34; CH = 22
    img = Image.new("RGB", (LW + tw * len(cols), TH + CH + th * len(rows)), (24, 25, 28)); d = ImageDraw.Draw(img)
    d.text((8, 8), title, fill=(240, 240, 240), font=F)
    for i, c in enumerate(cols): d.text((LW + i * tw + 6, TH + 3), c, fill=(210, 210, 210), font=FS)
    for j, (lab, _) in enumerate(rows):
        for k, line in enumerate(lab.split("\n")): d.text((8, TH + CH + j * th + th // 2 - 10 + k * 16), line, fill=(220, 220, 220), font=FS)
        for i, t in enumerate(tiles[j]): img.paste(t, (LW + i * tw, TH + CH + j * th))
    img.save(out); print("SHEET", out, img.size)
fc = (0.2, 0.0, 0.8, 1.0)
rows = []
for mood, ml in (("golden", "golden hour"), ("nhps", "night HPS")):
    for tag, d in (("pass 3", B3), ("pass 5", A5)):
        rows.append(("%s\n%s" % (ml, tag), [("%s/%s_%s_face3_idle_relaxed.png" % (d, c, mood), fc) for c in ("jules", "mara")]))
sheet("Pass 5 faces: pass 3 vs pass 5, dialogue close-up (Vulkan Forward+, in-engine HeroModel)", ["Jules", "Mara"], rows, OUT + "/p5_jules_mara_faces_compare.png")
hc = (0.25, 0.0, 0.75, 0.95)
shots = [("golden_q34_idle_relaxed", "3/4"), ("golden_front_idle_relaxed", "front"), ("golden_front_idle_relaxed_fx_smile1", "smile"), ("golden_front_idle_relaxed_blink_L1_blink_R1", "blink"), ("golden_front_idle_relaxed_exp_laugh1", "laugh")]
rows2 = []
for c in ("jules", "mara"):
    rows2.append(("%s\npass 3" % c.capitalize(), [("%s/%s_%s.png" % (BB, c, s), hc) for s, _ in shots[:4]] + [("%s/%s_%s.png" % (BB, c, shots[1][0]), hc)]))
    rows2.append(("%s\npass 5" % c.capitalize(), [("%s/%s_%s.png" % (A5, c, s), hc) for s, _ in shots]))
sheet("Pass 5: 3/4, front and shape keys (smile, blink, laugh). Pass 3 laugh column repeats front (no pass-3 laugh render)", [s[1] for s in shots], rows2, OUT + "/p5_jules_mara_expressions.png", w=220)
