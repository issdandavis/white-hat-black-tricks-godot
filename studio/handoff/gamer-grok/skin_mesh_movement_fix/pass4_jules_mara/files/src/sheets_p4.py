"""Pass 4 comparison sheets (Graphy 2, Dec 16)."""
import os
from PIL import Image, ImageDraw, ImageFont
R = "/workspace/college-hacker-game/art-work"
B3 = R + "/renders_skinfix_dec16/after_p3"; BB = R + "/renders_skinfix_dec16_p4/before_p3"; A4 = R + "/renders_skinfix_dec16_p4/after_p4"
OUT = R + "/renders_skinfix_dec16_p4"
try: F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15); FS = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
except Exception: F = FS = ImageFont.load_default()
def tile(p, crop, w=300):
    im = Image.open(p).convert("RGB"); W, H = im.size
    im = im.crop((int(crop[0]*W), int(crop[1]*H), int(crop[2]*W), int(crop[3]*H)))
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
def sheet(title, cols, rows, out):
    """rows: [(label, [(path, crop, collabel_unused)])]"""
    tiles = [[tile(p, c) for p, c in r[1]] for r in rows]
    tw = max(t.width for r in tiles for t in r); th = max(t.height for r in tiles for t in r)
    LW = 150; TH = 34; CH = 22
    img = Image.new("RGB", (LW + tw * len(cols), TH + CH + th * len(rows)), (24, 25, 28)); d = ImageDraw.Draw(img)
    d.text((8, 8), title, fill=(240, 240, 240), font=F)
    for i, c in enumerate(cols): d.text((LW + i * tw + 6, TH + 3), c, fill=(210, 210, 210), font=FS)
    for j, (lab, _) in enumerate(rows):
        for k, line in enumerate(lab.split("\n")): d.text((8, TH + CH + j * th + th // 2 - 10 + k * 16), line, fill=(220, 220, 220), font=FS)
        for i, t in enumerate(tiles[j]): img.paste(t, (LW + i * tw, TH + CH + j * th))
    img.save(out); print("SHEET", out, img.size)
fc = (0.2, 0.0, 0.8, 1.0)
cols = ["Jules", "Mara"]
rows = []
for mood, ml in (("golden", "golden hour"), ("nhps", "night HPS")):
    for tag, d in (("pass 3", B3), ("pass 4", A4)):
        rows.append(("%s\n%s" % (ml, tag), [("%s/%s_%s_face3_idle_relaxed.png" % (d, c, mood), fc) for c in ("jules", "mara")]))
sheet("Pass 4 faces: pass 3 vs pass 4, dialogue close-up (Vulkan Forward+, in-engine HeroModel)", cols, rows, OUT + "/p4_jules_mara_faces_compare.png")
hc = (0.25, 0.0, 0.75, 0.95)
shots = [("golden_q34_idle_relaxed", "3/4"), ("golden_front_idle_relaxed", "front"), ("golden_front_idle_relaxed_fx_smile1", "smile"), ("golden_front_idle_relaxed_blink_L1_blink_R1", "blink")]
cols2 = [s[1] for s in shots] + ["surprised", "laugh"]
rows2 = []
for c in ("jules", "mara"):
    rows2.append(("%s\npass 3" % c.capitalize(), [("%s/%s_%s.png" % (BB, c, s), hc) for s, _ in shots] + [("%s/%s_%s.png" % (BB, c, shots[0][0]), (0, 0, 0.0001, 0.0001))] * 0))
    rows2.append(("%s\npass 4" % c.capitalize(), [("%s/%s_%s.png" % (A4, c, s), hc) for s, _ in shots] +
                  [("%s/%s_golden_front_idle_relaxed_fx_brow_inner_up1_fx_brow_up_L1_fx_brow_up_R1_fx_eye_wide_L1_fx_eye_wide_R1.png" % (A4, c), hc),
                   ("%s/%s_golden_front_idle_relaxed_exp_laugh1.png" % (A4, c), hc)]))
sheet("Pass 4: front / 3/4 and shape-key check (smile, blink, surprised = brow_up+eye_wide, laugh); pass 3 rows have no surprised/laugh shots", cols2, rows2, OUT + "/p4_jules_mara_34_and_expressions.png")
hair = [("%s/%s_day_hair_idle_relaxed.png" % (A4, c), (0.15, 0.05, 0.85, 0.95)) for c in ("jules", "mara")]
sheet("Pass 4 hair profile (day): sculpted strips under Jules's cap, Mara's swept clumps + bun", cols, [("pass 4", hair)], OUT + "/p4_jules_mara_hair.png")
