# Scratch: compose the labelled district comparison sheet (not shipped).
import sys
from PIL import Image, ImageDraw, ImageFont
D = "/tmp/dshots/"; OUT = sys.argv[1]
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
fT, fH, fL, fS = ImageFont.truetype(B, 30), ImageFont.truetype(B, 19), ImageFont.truetype(B, 20), ImageFont.truetype(R, 15)
tiles = [
 ("d_campus_1", "1  Harbor State Campus Hill", "brick + sandstone, banner path to the bell tower", "#FFD9A8"),
 ("d_main_1", "2  Harbor End Main St", "shopfronts, HARBOR END marquee pylon", "#FF9A3C"),
 ("d_industrial_1", "3  Creek & Industrial Flats", "corrugated sheds, gravel yards, water tower", "#D9F2E6"),
 ("d_woods_1", "4  Wet-Side Wooded Trails & Gully", "dense firs + ferns, gold route glints, no landmark", "#9FC4BC"),
 ("d_wetland_1", "5  Wetland / Swamp Basin", "cedar boardwalk + reeds, teal mist", "#8FC9C2"),
 ("d_ridge_1", "6  High Ridge / Aethermoor Threshold", "lantern cairn (coral climb glint), violet-gold grade", "#FFC870"),
 ("d_campus_2", "1  Campus at night", "warm-white 3000 K banner lanterns  #FFD9A8", "#FFD9A8"),
 ("main_night_road", "2  Main St at night", "sodium 2000 K cobra-heads  #FF9A3C", "#FF9A3C"),
 ("d_industrial_2", "3  Industrial at night", "mercury / metal-halide work lights  #D9F2E6", "#D9F2E6"),
]
TW, TH, CAP, PAD, TOP, ROWH = 640, 360, 54, 12, 64, 30
W = PAD + 3 * (TW + PAD); H = TOP + 2 * ROWH + 3 * (TH + CAP + PAD) + PAD + 26
sheet = Image.new("RGB", (W, H), (22, 24, 27)); d = ImageDraw.Draw(sheet)
d.text((PAD + 4, 14), "Harbor Valley: one landscape, six districts", font=fT, fill=(240, 236, 226))
d.text((W - PAD - 4, 24), "Godot 4.7.2 Forward+  |  DistrictZoneManager live blend  |  same 2 x 2 km heightmap", font=fS, fill=(170, 172, 168), anchor="ra")
y = TOP
for r in range(3):
    if r in (0, 2):
        d.text((PAD + 4, y + 5), "GOLDEN HOUR: district identity (geometry, ground, fog, grade)" if r == 0 else "SODIUM NIGHT mood: each district's lamp colour temperature",
               font=fH, fill=(255, 204, 64) if r == 0 else (150, 190, 255)); y += ROWH
    for c in range(3):
        f, title, sub, col = tiles[r * 3 + c]
        x = PAD + c * (TW + PAD)
        im = Image.open(D + f + ".png").convert("RGB").resize((TW, TH), Image.LANCZOS)
        sheet.paste(im, (x, y))
        d.rectangle([x, y + TH, x + TW - 1, y + TH + CAP - 1], fill=(14, 15, 17))
        d.rectangle([x, y + TH, x + 7, y + TH + CAP - 1], fill=col)
        d.text((x + 18, y + TH + 6), title, font=fL, fill=(244, 240, 230))
        d.text((x + 18, y + TH + 31), sub, font=fS, fill=(185, 188, 184))
    y += TH + CAP + PAD
d.text((PAD + 4, H - 24), "Gold #FFCC40 = route glint, coral #FF3D6B = climbable. Lavapipe CPU render, 1200x675 per shot, scaled. Greybox buildings are stand-ins for world_build.", font=fS, fill=(150, 152, 148))
sheet.save(OUT); print(OUT, sheet.size)
