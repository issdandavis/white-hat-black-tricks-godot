"""Face lineup sheet: python3 lineup_sheet.py <dir> <tag> <out.png> ; rows = Jules, Mara, Theo ; columns = front, 3/4, profile (colour) + same three as black silhouettes (64 px test strip at the right)."""
import sys
from PIL import Image, ImageDraw
d, tag, out = sys.argv[1:4]
chars = ["jules", "mara", "theo"]; W, H = 360, 360
sheet = Image.new("RGB", (W * 3 + 3 * 120 + 40, (H + 26) * 3 + 10), (20, 20, 24)); dr = ImageDraw.Draw(sheet)
for r, c in enumerate(chars):
    y = r * (H + 26)
    for v in range(3):
        im = Image.open(f"{d}/lineup_{tag}_col_{c}_{v}.png").convert("RGB"); w0, h0 = im.size
        im = im.crop(((w0 - h0 * 0.8) // 2, int(h0 * 0.08), (w0 + h0 * 0.8) // 2, int(h0 * 0.92))).resize((W, H))
        sheet.paste(im, (v * W, y + 22))
    dr.text((8, y + 5), c.capitalize() + "   (front, three-quarter, profile)", fill=(230, 230, 230))
    for v in range(3):
        im = Image.open(f"{d}/lineup_{tag}_sil_{c}_{v}.png").convert("L"); w0, h0 = im.size
        im = im.crop(((w0 - h0 * 0.8) // 2, int(h0 * 0.08), (w0 + h0 * 0.8) // 2, int(h0 * 0.92))).resize((96, 120)).convert("RGB")
        sheet.paste(im, (W * 3 + 20 + v * 118, y + 22))
dr.text((W * 3 + 20, 5), "silhouette test strip", fill=(230, 230, 230))
sheet.save(out); print(out, sheet.size)
