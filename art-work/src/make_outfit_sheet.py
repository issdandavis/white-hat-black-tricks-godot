import os
from jules_costumes import *
OUTD = "/workspace/college-hacker-game/art-work/characters/"
BG = hexc("#F4EBDD")
INK = hexc("#23262d")
SOFT = hexc("#6c6558")

def fig(fn, w=700, h=1200, oy=140, **kw):
    c = Canvas(w, h, s=2)
    c.oy = oy
    fn(c, **kw)
    return c.done()

def shadow(img, cx, y, w):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse([cx - w, y - 18, cx + w, y + 18], fill=(60, 40, 20, 70))
    layer = layer.filter(ImageFilter.GaussianBlur(8))
    return Image.alpha_composite(img, layer)

# ---- export transparent single figures
os.makedirs(OUTD, exist_ok=True)
pieces = {
    "jules_default_front": fig(jules_front),
    "jules_default_side": fig(jules_side),
    "jules_default_back": fig(jules_back),
    "event_zeus_on_a_budget": fig(zeus),
    "event_foam_knight": fig(knight),
    "event_scifi_suit": fig(scifi),
}
for k, v in pieces.items():
    v.save(OUTD + k + ".png")


def crop(im):
    bb = im.getbbox()
    return im.crop((max(bb[0]-10,0), max(bb[1]-10,0), bb[2]+10, bb[3]+10))

def place(sheet, im, cx, bottom, height):
    im = crop(im)
    w = int(im.width * height / im.height)
    im = im.resize((w, height), Image.LANCZOS)
    sheet = shadow(sheet, cx, bottom, int(w * 0.35))
    sheet.alpha_composite(im, (cx - w // 2, bottom - height))
    return sheet

def panel(sheet, box):
    lay = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, radius=24, fill=(255, 255, 255, 190), outline=(0, 0, 0, 40), width=2)
    return Image.alpha_composite(sheet, lay)

W, H = 2800, 2300
sheet = Image.new("RGBA", (W, H), BG)
g = ImageDraw.Draw(sheet)
for x in range(0, W, 70):
    g.line([(x, 0), (x, H)], fill=(0, 0, 0, 10), width=1)
for y in range(0, H, 70):
    g.line([(0, y), (W, y)], fill=(0, 0, 0, 10), width=1)
d = ImageDraw.Draw(sheet)
d.text((80, 50), "JULES · DEFAULT LOOK", font=font("title", 92, 800), fill=INK)
d.text((84, 165), "Grounded, masculine, a student who skates. Nothing flamboyant. This is what he wears almost all the time.", font=font("ui", 32, 500), fill=SOFT)
d.rounded_rectangle([2000, 60, 2720, 150], radius=18, fill=hexc("#FF3D6B"))
d.text((2360, 105), "White Hat, Black Tricks · character sheet v1", font=font("ui", 27, 700), fill=(255, 255, 255, 255), anchor="mm")

FLOOR1, H1 = 1180, 880
cxs = [330, 830, 1330]
for i, key in enumerate(["jules_default_front", "jules_default_side", "jules_default_back"]):
    sheet = place(sheet, pieces[key], cxs[i], FLOOR1, H1)
d = ImageDraw.Draw(sheet)
for i, lab in enumerate(["FRONT", "SIDE", "BACK"]):
    d.text((cxs[i], FLOOR1 + 50), lab, font=font("ui", 30, 800), fill=INK, anchor="mm")
# height ruler
d.line([(70, FLOOR1 - H1), (70, FLOOR1)], fill=SOFT, width=3)
for yy in (FLOOR1 - H1, FLOOR1):
    d.line([(58, yy), (82, yy)], fill=SOFT, width=3)
d.text((40, FLOOR1 - H1 - 14), "1.80 m", font=font("ui", 24, 700), fill=SOFT, anchor="ls")

# colours panel
px, py = 1730, 230
sheet = panel(sheet, [px - 30, py - 30, 2740, 1260])
d = ImageDraw.Draw(sheet)
d.text((px, py), "COLOURS", font=font("ui", 30, 800), fill=INK)
sw = [("Hoodie: charcoal, hood down", "#3A3D44"), ("Tee at the collar", "#D9D8D3"), ("Jeans: dark, straight", "#2A3142"),
      ("Skate shoes (white sole #ECEAE4)", "#3B3D42"), ("Cap: plain navy", "#26324A"), ("Backpack: near-black", "#23262B"),
      ("THE one accent: coral zip pull", "#FF3D6B"), ("Skin", "#9E6B4D"), ("Hair: short swept crop", "#1C1820")]
for i, (nm, hx) in enumerate(sw):
    col, row = divmod(i, 5)
    x = px + col * 500
    y = py + 60 + row * 76
    d.rounded_rectangle([x, y, x + 64, y + 52], radius=10, fill=hexc(hx), outline=INK, width=2)
    d.text((x + 84, y - 2), nm, font=font("ui", 23, 700), fill=INK)
    d.text((x + 84, y + 28), hx.upper(), font=font("mono", 20), fill=SOFT)
yy = py + 60 + 5 * 76 + 20
d.line([(px, yy), (2700, yy)], fill=(0, 0, 0, 40), width=2)
d.text((px, yy + 20), "DO", font=font("ui", 28, 800), fill=hexc("#2e7d4f"))
d.text((px + 500, yy + 20), "DON'T", font=font("ui", 28, 800), fill=hexc("#b3261e"))
dos = ["muted greys and navy", "one small coral or gold touch", "real proportions, head a touch big", "plain clothes a real student owns"]
donts = ["no purple, cyan or neon on his body", "no skulls, edgy prints or big logos", "no extra layers or fashion pieces", "dark scenes change the lighting,\nnot the outfit"]
for j, t in enumerate(dos):
    d.text((px + 14, yy + 70 + j * 44), "•  " + t, font=font("ui", 23, 500), fill=INK)
for j, t in enumerate(donts):
    for k, ln in enumerate(t.split("\n")):
        d.text((px + 514, yy + 70 + j * 44 + k * 28), ("•  " if k == 0 else "    ") + ln, font=font("ui", 23, 500), fill=INK)
d.text((px, yy + 270), "Where the coral goes: one zip pull on the backpack. That's the whole accent.", font=font("ui", 22, 700), fill=hexc("#FF3D6B"))

# costumes
d.line([(60, 1340), (W - 60, 1340)], fill=(0, 0, 0, 60), width=3)
d.text((80, 1362), "EVENT-ONLY COSTUMES", font=font("title", 62, 800), fill=INK)
d.text((84, 1445), "Silly, proud and homemade. Layered over the same body and rig. They go away when the event ends.", font=font("ui", 30, 500), fill=SOFT)
cos = [("event_zeus_on_a_budget", "ZEUS ON A BUDGET", "Bedsheet toga, cotton-ball beard,\nplastic laurel, cardboard bolt.\nStill in his jeans and sneakers."),
       ("event_foam_knight", "FOAM KNIGHT", "Bucket helm, duct-tape chest plate,\npool-noodle guards, cardboard shield,\nfeather-duster plume."),
       ("event_scifi_suit", "SCI-FI SUIT", "Navy suit, glowing coral and gold\nseams, flip-up visor. Bright and\nheroic, never sinister.")]
FLOOR2, H2 = 2070, 540
cx2 = [330, 940, 1550]
for i, (key, ttl, desc) in enumerate(cos):
    sheet = place(sheet, pieces[key], cx2[i], FLOOR2, H2)
    d = ImageDraw.Draw(sheet)
    d.text((cx2[i], FLOOR2 + 45), ttl, font=font("ui", 28, 800), fill=INK, anchor="mm")
    for j, ln in enumerate(desc.split("\n")):
        d.text((cx2[i], FLOOR2 + 85 + j * 30), ln, font=font("ui", 21, 500), fill=SOFT, anchor="mm")
sheet = panel(sheet, [1930, 1500, 2740, 2250])
d = ImageDraw.Draw(sheet)
d.text((1965, 1530), "WHEN THEY SHOW UP", font=font("ui", 28, 800), fill=INK)
ev = [("Costume party / Halloween week", "toga or knight"), ("Pep rally, homecoming", "knight"),
      ("Arcade / VR (Sightline)", "sci-fi suit"), ("Waterfront fair", "tabard + satchel (to draw next)"), ("Hack-a-thon night", "mission jacket (to draw next)")]
for j, (a, b) in enumerate(ev):
    d.text((1965, 1590 + j * 76), a, font=font("ui", 24, 700), fill=INK)
    d.text((1965, 1623 + j * 76), "->  " + b, font=font("ui", 22, 500), fill=SOFT)
d.text((1965, 2000), "After the event he goes back to the default look:", font=font("ui", 22, 700), fill=hexc("#b3261e"))
d.text((1965, 2030), "next scene or next morning, whichever comes first.", font=font("ui", 22, 700), fill=hexc("#b3261e"))
d.text((1965, 2090), "Even a very serious scene never puts him in a dark costume.", font=font("ui", 22, 500), fill=SOFT)
d.text((1965, 2120), "The mood changes with light, not with clothes.", font=font("ui", 22, 500), fill=SOFT)
d.text((80, 2262), "Original art drawn in code for this project (Python + Pillow). No outside images. Fonts: Fraunces and Sen (SIL OFL 1.1).", font=font("ui", 20, 500), fill=SOFT)
sheet.convert("RGB").save("/workspace/college-hacker-game/art-work/JULES_OUTFIT_SHEET.png")
print("ok")
