"""BEFORE | AFTER contact sheet + frame-time table. Usage: python3 contact_sheet.py"""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[3] / "renders" / "looks_pass"
spots = sorted(p.name for p in (R / "before").glob("0*.png"))
W, H, PAD, TOP = 960, 540, 12, 46
sheet = Image.new("RGB", (PAD + 2 * (W + PAD), TOP + len(spots) * (H + PAD + 28)), (18, 18, 24))
d = ImageDraw.Draw(sheet)
try:
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
except OSError:
    f = ImageFont.load_default()
d.text((PAD, 12), "BEFORE (16:30, High)", font=f, fill=(230, 230, 230))
d.text((PAD * 2 + W, 12), "AFTER (16:30, High)", font=f, fill=(230, 230, 230))
def times(tag, q):
    p = R / tag / f"times_{q}.json"
    return json.loads(p.read_text()) if p.exists() else {}
tb, ta = times("before", "high"), times("after", "high")
for i, n in enumerate(spots):
    y = TOP + i * (H + PAD + 28)
    key = n[3:-4]
    for j, tag in enumerate(["before", "after"]):
        p = R / tag / n
        if p.exists():
            sheet.paste(Image.open(p).convert("RGB").resize((W, H)), (PAD + j * (W + PAD), y + 28))
        t = (tb if j == 0 else ta).get("spots", {}).get(key, {})
        ms = t.get("mean_ms", "?") if isinstance(t, dict) else "?"
        d.text((PAD + j * (W + PAD), y + 2), f"{n[:-4]}   {ms} ms (lavapipe)", font=f, fill=(255, 205, 120))
jpg = R / "contact_sheet_before_after.jpg"
png = R / "before_after.png"
sheet.save(jpg, quality=88)
sheet.save(png)
print(jpg)
print(png)
