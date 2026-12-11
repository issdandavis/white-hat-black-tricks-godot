"""Contact sheet per enemy from Godot Forward+ frames (jules-godot-check/dive_shots/en_<enemy>__<clip>__<pct>.png)."""
import sys, glob, os, re
from PIL import Image, ImageDraw, ImageFont
SH = "/workspace/jules-godot-check/dive_shots"; OUT = "/workspace/college-hacker-game/art-work/dive/enemies/previews"
FONT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"
os.makedirs(OUT, exist_ok=True)
ORDER = ["idle", "move", "tell", "tell_sweep", "attack", "attack_sweep", "tell_call", "call", "hit", "stumble", "stagger", "defeat"]
for en in sys.argv[1:]:
    fs = glob.glob(f"{SH}/en_{en}__*.png")
    items = []
    for f in fs:
        m = re.match(rf"en_{en}__{en}_(.+)__(\d+)\.png", os.path.basename(f)); clip, pct = m.group(1), int(m.group(2))
        items.append((ORDER.index(clip) if clip in ORDER else 99, pct, clip, f))
    items.sort()
    cw, chh = 384, 432; cols = 6; rows = (len(items) + cols - 1) // cols
    try: font = ImageFont.truetype(FONT, 22); big = ImageFont.truetype(FONT, 34)
    except Exception: font = big = ImageFont.load_default()
    sheet = Image.new("RGB", (cols * cw, rows * (chh + 40) + 70), "#14191A"); d = ImageDraw.Draw(sheet)
    d.text((16, 16), f"{en}  (Godot 4 Forward+, Lampwell lighting)", fill="#E8D6A0", font=big)
    for i, (_, pct, clip, f) in enumerate(items):
        im = Image.open(f).convert("RGB"); W, H = im.size; cx = W // 2
        im = im.crop((cx - H * cw // chh // 2, 0, cx + H * cw // chh // 2, H)).resize((cw, chh))
        x, y = (i % cols) * cw, 70 + (i // cols) * (chh + 40)
        sheet.paste(im, (x, y)); d.text((x + 10, y + chh + 6), f"{en}_{clip}  @{pct}%", fill="#E6DFD0", font=font)
    p = f"{OUT}/{en}_contact_sheet.png"; sheet.save(p); print(p, sheet.size)
