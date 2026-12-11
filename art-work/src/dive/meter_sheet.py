from PIL import Image, ImageDraw, ImageFont
import os, sys
D = '/workspace/jules-godot-check/dive_shots'; OUT = sys.argv[1]
F = ImageFont.truetype('/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf', 22)
poses = [("neutral", "neutral (ref)"), ("kind3", "Kind +3"), ("cold3", "Cold -3"), ("rule3", "Rule-keeper -3"), ("rebel3", "Rebel +3"), ("kind_rebel", "Kind+Rebel"), ("cold_rule", "Cold+Rule")]
rows = [("idle", 90, "idle, side"), ("idle", 20, "idle, front 3/4"), ("walk", 90, "walk, side")]
W, H = 432, 648
s = Image.new('RGB', (W * 7 + 150, H * 3 + 50), (24, 24, 26)); d = ImageDraw.Draw(s)
for r, (b, y, lab) in enumerate(rows):
    d.text((8, 50 + r * H + H // 2), lab, font=F, fill=(255, 220, 120))
    for c, (p, pl) in enumerate(poses):
        f = f'{D}/meter_{b}_{y}_{p}.png'
        if os.path.exists(f): s.paste(Image.open(f).convert('RGB'), (150 + c * W, 50 + r * H))
        if r == 0: d.text((160 + c * W, 14), pl, font=F, fill=(240, 230, 200))
s.save(OUT); print(OUT, s.size)
