from posterlib import *
SKIN_T = hexc("#E0A878")
TOGA = hexc("#F7F3EA")

def face_zeus(c, cx, cy, s=1.0):
    # hair + beard cloud
    for dx, dy, r in ((-110, -30, 70), (110, -30, 70), (-70, -90, 80), (70, -90, 80), (0, -110, 80), (-130, 50, 70), (130, 50, 70)):
        c.ell((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), hexc("#F4F4F8"), INKC, 4)
    for dx, dy, r in ((-70, 110, 90), (70, 110, 90), (0, 150, 100), (0, 100, 80)):
        c.ell((cx + (dx - r) * s, cy + (dy - r) * s, cx + (dx + r) * s, cy + (dy + r) * s), hexc("#F4F4F8"), INKC, 4)
    c.ell((cx - 100 * s, cy - 100 * s, cx + 100 * s, cy + 100 * s), SKIN_T, INKC, 4)
    for sx in (-1, 1):
        c.ell((cx + sx * 40 * s - 18 * s, cy - 20 * s, cx + sx * 40 * s + 18 * s, cy + 14 * s), (255, 255, 255, 255), INKC, 3)
        c.ell((cx + sx * 40 * s - 7 * s, cy - 10 * s, cx + sx * 40 * s + 7 * s, cy + 8 * s), INKC)
        c.poly([(cx + sx * 12 * s, cy - 44 * s), (cx + sx * 74 * s, cy - 56 * s + sx * 0), (cx + sx * 70 * s, cy - 34 * s), (cx + sx * 14 * s, cy - 28 * s)], hexc("#F4F4F8"), INKC, 3)   # bushy brows
    c.poly([(cx, cy - 8 * s), (cx + 22 * s, cy + 34 * s), (cx - 4 * s, cy + 40 * s)], shade(SKIN_T, -0.08), INKC, 3)
    c.arc((cx - 36 * s, cy + 40 * s, cx + 36 * s, cy + 80 * s), 20, 160, INKC, 5)

def zeus_mural():
    W, H = 2048, 1024
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (110, 190, 238), (214, 238, 252))
    c.img = img; c.d = ImageDraw.Draw(img)
    for x, y, s in ((120, 140, 1.4), (1500, 120, 1.2), (1780, 330, 1.0), (60, 520, 0.9)):
        cloud(c, x, y, s)
    # sun rays
    for i in range(14):
        a = math.radians(-100 + i * 14)
        c.poly([(1740, 190), (1740 + 1400 * math.cos(a) - 40, 190 + 1400 * math.sin(a)), (1740 + 1400 * math.cos(a) + 40, 190 + 1400 * math.sin(a))], (255, 240, 180, 60))
    # tiled floor / cloud ground
    for dx in range(-3, 14):
        c.ell((dx * 220 - 100, 880, dx * 220 + 200, 1100), (255, 255, 255, 255))
    # body: toga
    c.poly([(600, 530), (960, 530), (1060, 900), (480, 900)], TOGA, INKC, 4)
    c.poly([(780, 530), (960, 530), (1060, 900), (860, 900)], (200, 215, 235, 120))
    c.ell((600, 490, 960, 590), TOGA, INKC, 4)
    c.rrect((560, 700, 1000, 735), 8, hexc("#E0B030"), INKC, 3)
    # right arm up, holding the clothes iron
    c.limb([(930, 560), (1060, 500), (1130, 360)], 66, SKIN_T, INKC)
    # left arm holding folded towels
    c.limb([(640, 570), (560, 670), (640, 760)], 66, SKIN_T, INKC)
    # towel stack
    for i, col in enumerate(("#FF8FA8", "#7FD1C7", "#FFE08A", "#9DB9FF")):
        c.rrect((470, 760 - i * 38, 730, 800 - i * 38), 10, hexc(col), INKC, 3)
    face_zeus(c, 780, 400, 1.05)
    # laurel
    for i in range(9):
        a = math.radians(200 + i * 17)
        px, py = 780 + 112 * math.cos(a), 400 + 112 * math.sin(a)
        c.ell((px - 18, py - 10, px + 18, py + 10), hexc("#4FA05A"), INKC, 2)
    # the iron
    c.poly([(1060, 300), (1250, 290), (1280, 350), (1070, 372)], hexc("#C9CED8"), INKC, 4)
    c.poly([(1080, 304), (1240, 296), (1244, 312), (1084, 320)], (255, 255, 255, 150))
    c.rrect((1110, 262, 1200, 302), 16, hexc("#FF3D6B"), INKC, 4)
    for i, (x, y) in enumerate(((1310, 270), (1350, 215), (1320, 160), (1370, 112))):
        c.ell((x - 30 - i * 3, y - 24, x + 30 + i * 3, y + 24), (255, 255, 255, 235))
    # bolt cord from iron
    bolt(c, 1180, 420, 1.5, ol=INKC)
    # washing machine on right
    c.rrect((1540, 560, 1960, 980), 24, hexc("#EDEFF3"), INKC, 5)
    c.ell((1610, 650, 1890, 930), hexc("#8EC5EA"), INKC, 8)
    c.ell((1650, 690, 1850, 890), hexc("#CBE7F7"), INKC, 3)
    bolt(c, 1730, 720, 0.7)
    c.rrect((1570, 585, 1930, 625), 10, hexc("#C9CED8"), INKC, 3)
    for k in range(3):
        c.ell((1590 + k * 50, 595, 1616 + k * 50, 617), hexc("#FF3D6B"), INKC, 2)
    # lightning in sky, tiny socks
    c.line([(100, 850), (420, 850)], INKC, 3)  # clothesline
    for x in (140, 230, 330):
        c.rrect((x, 850, x + 46, 925), 10, hexc("#FF8FA8" if x != 230 else "#7FD1C7"), INKC, 3)
    img = c.done()
    # text
    ctext(img, 520, 20, "ZEUS", "bangers", 700, 230, hexc("#FFCC40"), stroke=10, stroke_fill=INKC)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([160, 290, 1260, 360], radius=14, fill=hexc("#E0314F"), outline=INKC, width=5) if False else None
    ctext(img, 1640, 60, "CHIEF\nLIGHTNING\nOFFICER", "cinzel", 600, 96, hexc("#23262d"), weight=800, stroke=0)
    ctext(img, 1024, 900, "The gods gave us fire, thunder, and laundry day.\nOnly one of those was a gift.", "bangers", 1700, 56, hexc("#23262d"), stroke=6, stroke_fill=(255, 255, 255, 255))
    img = vignette(grain(img, 10), 55)
    save(img, "mural_zeus_chief_lightning_officer_2048x1024.png")

def sandal_wing(c, x, y, s=1.0, flip=1):
    for i, l in enumerate((120, 105, 90, 72)):
        a = math.radians(-20 - i * 14)
        c.poly([(x, y), (x + flip * l * s * math.cos(a) * 1.6, y + l * s * math.sin(a) * 1.6), (x + flip * (l * s * math.cos(a) * 1.6 - 18), y + l * s * math.sin(a) * 1.6 + 30), (x, y + 26 * s)], (255, 255, 255, 255), INKC, 3)

def hermes_ad():
    W, H = 2048, 512
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (255, 214, 120), (255, 165, 90))
    c.img = img; c.d = ImageDraw.Draw(img)
    for i in range(10):
        y = 40 + i * 46
        c.line([(60, y), (260 + (i % 3) * 120, y)], (255, 255, 255, 140), 8)
    # delivery van (little)
    c.rrect((140, 250, 560, 430), 26, hexc("#FFFFFF"), INKC, 5)
    c.rrect((470, 290, 600, 430), 18, hexc("#FFFFFF"), INKC, 5)
    c.rrect((490, 305, 580, 360), 8, hexc("#8EC5EA"), INKC, 3)
    c.rrect((140, 340, 560, 360), 4, hexc("#FF3D6B"))
    for x in (230, 520):
        c.ell((x - 44, 390, x + 44, 478), INKC); c.ell((x - 20, 414, x + 20, 454), hexc("#C9CED8"))
    sandal_wing(c, 350, 235, 1.0, -1); sandal_wing(c, 350, 235, 1.0, 1)
    # parcel & hourglass joke
    c.rrect((1730, 290, 1930, 430), 12, hexc("#C79A62"), INKC, 5)
    c.rect = None
    c.line([(1830, 290), (1830, 430)], hexc("#E8D3A8"), 14)
    c.line([(1730, 360), (1930, 360)], hexc("#E8D3A8"), 14)
    img = c.done()
    ctext(img, 1180, 50, "HERMES EXPRESS", "bangers", 1100, 190, hexc("#23262d"), stroke=0)
    ctext(img, 1180, 250, "Be like water. Arrive like water. Eventually.", "title", 1100, 100, hexc("#FFFFFF"), weight=800, stroke=5, stroke_fill=INKC)
    ctext(img, 1180, 400, "Your parcel took the river, a raft, and one wrong turn at Venice. · Tracking: it's a journey", "ui", 1100, 34, hexc("#5a3414"), weight=700)
    img = vignette(grain(img, 9), 40)
    save(img, "ad_hermes_express_2048x512.png")

def atlas_poster():
    W, H = 1024, 1408
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (255, 236, 200), (255, 205, 150))
    c.img = img; c.d = ImageDraw.Draw(img)
    for pts in (((40, 40), (984, 40)), ((984, 40), (984, 1368)), ((984, 1368), (40, 1368)), ((40, 1368), (40, 40))):
        c.line(list(pts), hexc("#E0314F"), 10)
    c.oy = 40
    c.ell((290, 340, 730, 780), hexc("#6EB6E8"), INKC, 6)
    for pts in (((380, 450), (470, 420), (520, 500), (450, 560), (390, 520)), ((560, 560), (650, 540), (670, 640), (600, 700), (560, 640))):
        c.poly(pts, hexc("#6DBB6A"), INKC, 3)
    c.arc((290, 520, 730, 600), 0, 180, (255, 255, 255, 140), 4)
    c.limb([(360, 790), (320, 640), (360, 520)], 70, SKIN_T, INKC)
    c.limb([(660, 790), (710, 640), (660, 520)], 70, SKIN_T, INKC)
    c.poly([(390, 770), (650, 770), (690, 1050), (350, 1050)], hexc("#F0E6D2"), INKC, 5)
    c.ell((418, 720, 632, 820), SKIN_T, INKC, 5)
    c.ell((470, 590, 580, 700), SKIN_T, INKC, 5)
    c.poly(ell_pts(525, 625, 56, 44, 180, 360, 20), hexc("#3A2A1E"), INKC, 3)
    c.ell((494, 636, 508, 650), INKC); c.ell((542, 636, 556, 650), INKC)
    c.line([(484, 622), (510, 628)], INKC, 4); c.line([(566, 622), (540, 628)], INKC, 4)
    c.arc((496, 650, 556, 686), 200, 340, INKC, 5)
    for x, y in ((610, 600), (640, 650)):
        c.poly([(x, y), (x + 14, y + 30), (x - 14, y + 30)], hexc("#8EC5EA"), INKC, 2)
    c.limb([(450, 1040), (440, 1120)], 70, SKIN_T, INKC); c.limb([(590, 1040), (600, 1120)], 70, SKIN_T, INKC)
    for x in (394, 556):
        c.rrect((x, 1110, x + 104, 1160), 20, hexc("#FF3D6B"), INKC, 4)
    c.line([(150, 1200), (874, 1200)], INKC, 14)
    c.ell((110, 1140, 220, 1260), hexc("#C9CED8"), INKC, 5); c.ell((804, 1140, 914, 1260), hexc("#C9CED8"), INKC, 5)
    img = c.done()
    ctext(img, 512, 70, "ATLAS", "bangers", 860, 210, hexc("#E0314F"), stroke=8, stroke_fill=INKC)
    ctext(img, 512, 250, "FITNESS", "bangers", 860, 100, INKC)
    ctext(img, 512, 1262, "Put in enough X, you get enough Y.", "title", 900, 62, INKC, weight=800)
    ctext(img, 512, 1336, "Atlas holds up the sky so the gods can nap  ·  re-rack your planets", "ui", 900, 26, hexc("#5a3414"), weight=700)
    img = vignette(grain(img, 10), 45)
    save(img, "poster_atlas_fitness_1024x1408.png")

if __name__ == "__main__":
    zeus_mural(); hermes_ad(); atlas_poster()
