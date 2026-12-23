
D='/workspace/college-hacker-game/art-work/src/dorm_workbench_dec16/'
def ed(p, pairs):
    s=open(p).read()
    for a,b in pairs:
        assert a in s, (p,a); s=s.replace(a,b)
    open(p,'w').write(s)
ed(D+'make_textures.py',[
 ("d.ellipse([cx - 1.6 * s, cy - 0.55 * s, cx + 1.2 * s, cy + 0.6 * s], outline=col, width=w)   # body",
  "d.ellipse([cx - 1.6 * s, cy - 0.55 * s, cx + 1.2 * s, cy + 0.6 * s], outline=col, fill=(226, 224, 218), width=w)   # body"),
 ("d.ellipse([cx + 0.8 * s, cy - 1.15 * s, cx + 1.6 * s, cy - 0.35 * s], outline=col, width=w)  # head",
  "d.ellipse([cx + 0.8 * s, cy - 1.15 * s, cx + 1.6 * s, cy - 0.35 * s], outline=col, fill=(232, 230, 224), width=w)  # head"),
 ("gull_sketch(d, 480, 380, 120, w=4)","d.rectangle([112, 122, 928, 638], fill=(200, 210, 214))\n    d.rectangle([112, 470, 928, 638], fill=(150, 170, 182))\n    gull_sketch(d, 480, 380, 120, w=9)"),
 ("gull_sketch(d, 760, 200, 40, flying=True); gull_sketch(d, 230, 230, 28, flying=True)","gull_sketch(d, 760, 200, 40, w=6, flying=True); gull_sketch(d, 230, 230, 28, w=6, flying=True)"),
 ("gull_sketch(d, 1330, 720, 70, w=3)","d.rectangle([1132, 552, 1558, 898], fill=(206, 214, 216))\n    gull_sketch(d, 1330, 720, 70, w=7)"),
 ("gull_sketch(d, 420, 420, 95, w=3); gull_sketch(d, 760, 250, 36, flying=True)","d.rectangle([90, 160, 930, 600], fill=(204, 212, 216))\n    gull_sketch(d, 420, 420, 95, w=8); gull_sketch(d, 760, 250, 36, w=6, flying=True)"),
 ("ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 22)","ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 24)"),
 ("fill=(52, 48, 44)); x += tw","fill=(38, 34, 30)); x += tw"),
])
ed(D+'build_kit.py',[
 ("spread = mat('book_spread', tex='book_spread', rough=0.85)","spread = mat('book_spread', (0.84, 0.82, 0.78), tex='book_spread', rough=0.85)"),
 ("page_m = mat('book_page', tex='book_page', rough=0.85)","page_m = mat('book_page', (0.86, 0.84, 0.8), tex='book_page', rough=0.85)"),
 ("mat('rug_blue', (0.2, 0.3, 0.52)","mat('rug_blue', (0.13, 0.22, 0.5)"),
 ("mat('rug_border', (0.18, 0.24, 0.4)","mat('rug_border', (0.08, 0.12, 0.3)"),
])
ed('/workspace/dorm-preview/preview/preview.gd',[('Vector3(-2.75, 1.95, -12.05), Vector3(-5.4, 1.0, -11.5), 60.0','Vector3(-2.5, 2.05, -12.2), Vector3(-5.4, 1.05, -11.45), 60.0')])
print('ok')
