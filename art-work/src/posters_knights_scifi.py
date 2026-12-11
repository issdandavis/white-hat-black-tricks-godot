from posterlib import *

PARCH = hexc("#F2E2B8")

def note(w, h, color, lines, angle, tilt_fonts, border=None):
    """a pinned note: lines = [(text, fontname, size, color)]"""
    layer = Image.new("RGBA", (w, h), color)
    d = ImageDraw.Draw(layer)
    # ragged edge
    for i in range(0, w, 14):
        d.polygon([(i, 0), (i + 7, 7), (i + 14, 0)], fill=(0, 0, 0, 0))
    d.rectangle([0, 0, w - 1, h - 1], outline=(0, 0, 0, 40), width=2)
    y = 40
    for t, fn, sz, col in lines:
        f = fit(d, t, fn, w - 50, sz)
        for ln in t.split("\n"):
            d.text((w // 2, y), ln, font=f, fill=col, anchor="ma")
            y += int(f.size * 1.12)
        y += 8
    return layer

def quest_board():
    W = H = 1024
    c = Canvas(W, H, s=1)
    img = Image.new("RGBA", (W, H), hexc("#C9A06A"))
    rnd = random.Random(5)
    d = ImageDraw.Draw(img)
    # cork speckle
    for _ in range(9000):
        x, y = rnd.randrange(W), rnd.randrange(H)
        r = rnd.choice((1, 2, 3))
        d.ellipse([x, y, x + r, y + r], fill=rnd.choice(((160, 115, 70, 255), (220, 180, 130, 255), (130, 90, 55, 255))))
    # wooden frame
    for i, col in enumerate(("#5A3A22", "#7A4E2C")):
        d.rectangle([i * 8, i * 8, W - 1 - i * 8, H - 1 - i * 8], outline=hexc(col), width=26 - i * 10)
    d.rectangle([0, 0, W, 70], fill=hexc("#5A3A22"))
    ctext(img, 512, 4, "QUEST BOARD", "cinzel", 800, 58, hexc("#F5D77A"), weight=800)
    notes = [
        (300, 300, "#F2E2B8", -3, 200, 290, [("WANTED", "bangers", 58, "#B3261E"), ("brave hero to fix\nthe milk frother", "patrick", 36, "#3b2a1a"), ("REWARD:\n1 free scone", "marker", 32, "#3b2a1a")]),
        (300, 270, "#EDE3C8", 3, 530, 280, [("LOST", "bangers", 58, "#B3261E"), ("one raft.\nLast seen going\ndownriver", "patrick", 34, "#3b2a1a"), ("(the river won)", "hand", 30, "#6b5a3a")]),
        (230, 230, "#FFD9E2", 5, 820, 270, [("WRITERS' GUILD", "marker", 28, "#3b2a1a"), ("Woods hold up\na sentence.\nWe hold up\nthe woods.", "hand", 34, "#3b2a1a")]),
        (320, 330, "#F6E9C6", 3, 200, 650, [("DRAGON SIGHTING", "bangers", 44, "#B3261E"), ("It's the espresso machine.\nPlease be patient.", "patrick", 32, "#3b2a1a"), ("Nobody has been\nburned. Much.", "hand", 32, "#6b5a3a")]),
        (320, 320, "#F0DFB0", -3, 550, 650, [("KNIGHTS WANTED", "bangers", 44, "#2d5a8a"), ("Trivia night, Tuesday.\nKnights, squires,\nserfs, everybody.", "patrick", 32, "#3b2a1a"), ("Nobles pay for the pretzels", "hand", 28, "#6b5a3a")]),
        (230, 220, "#D8EBD0", -4, 840, 640, [("Either study a major\nor live as a minor.", "patrick", 30, "#3b2a1a"), ("Tuition due Friday.", "hand", 28, "#6b5a3a")]),
        (380, 180, "#E8E1F5", 2, 520, 905, [("Open mic: bard needed", "patrick", 34, "#3b2a1a"), ("(Homer's been talking\nsmack again)", "hand", 30, "#6b5a3a")]),
    ]
    for (w, h, col, ang, cx, cy, lines) in notes:
        layer = note(w, h, hexc(col), [(t, fn, sz, hexc(cc)) for t, fn, sz, cc in lines], ang, True)
        rotated(img, layer, cx, cy, ang)
        pin(img, cx, cy - h // 2 + 14)
    # pins are approximate; fine for a painted board
    img = vignette(grain(img, 8), 60)
    save(img, "board_cafe_quest_board_1024x1024.png")

def joust_poster():
    W, H = 1024, 1408
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (36, 52, 96), (112, 80, 130))
    c.img = img; c.d = ImageDraw.Draw(img)
    for i in range(60):
        r = random.Random(i)
        star(c, r.randrange(40, 984), r.randrange(40, 900), r.choice((3, 4, 6)), (255, 240, 200, 200))
    # banner pennants
    for i in range(8):
        x = 60 + i * 120
        c.poly([(x, 30), (x + 90, 30), (x + 45, 130)], hexc("#FF3D6B" if i % 2 == 0 else "#FFCC40"), INKC, 4)
    # two knights charging on stick horses
    def knight(cx, face, col):
        f = face
        c.limb([(cx - f * 40, 1010), (cx - f * 40, 1130)], 40, hexc("#3A3D44"), INKC)
        c.limb([(cx + f * 20, 1010), (cx + f * 30, 1140)], 40, hexc("#3A3D44"), INKC)
        c.poly([(cx - 80, 800), (cx + 80, 800), (cx + 90, 1020), (cx - 90, 1020)], hexc("#B8BFCB"), INKC, 5)
        c.rrect((cx - 90, 930, cx + 90, 960), 8, hexc("#7A8190"))
        c.poly([(cx - f * 80, 810), (cx - f * 150, 980), (cx - f * 90, 1030), (cx - f * 60, 900)], col, INKC, 4)
        # bucket helmet
        c.poly([(cx - 78, 560), (cx + 78, 560), (cx + 60, 760), (cx - 60, 760)], hexc("#C9CED8"), INKC, 5)
        c.rrect((cx - 88, 548, cx + 88, 580), 10, hexc("#9AA3B3"), INKC, 4)
        c.arc((cx + 60 if f > 0 else cx - 140, 600, cx + 140 if f > 0 else cx - 60, 700), 270 if f > 0 else 90, 90 if f > 0 else 270, INKC, 5)
        c.rrect((cx - 56, 640, cx + 56, 676), 10, INKC)
        for ex in (-22, 22):
            c.ell((cx + ex + f * 6 - 11, 648, cx + ex + f * 6 + 11, 670), (255, 255, 255, 255)); c.ell((cx + ex + f * 12 - 5, 652, cx + ex + f * 12 + 5, 666), INKC)
        c.line([(cx, 548), (cx, 470)], col, 16)
        # lance
        c.line([(cx + f * 10, 880), (cx + f * 250, 770)], hexc("#C79A62"), 16)
        c.poly([(cx + f * 250, 752), (cx + f * 330, 770), (cx + f * 250, 788)], hexc("#C9CED8"), INKC, 3)
        c.limb([(cx + f * 50, 840), (cx + f * 90, 880)], 34, hexc("#B8BFCB"), INKC)
        # stick horse: pole to the ground, head on top, held at the hip
        hx, hy = cx + f * 150, 930
        c.line([(hx, hy), (hx - f * 40, 1170)], hexc("#C79A62"), 14)
        c.poly([(hx - f * 10, hy - 20), (hx + f * 90, hy - 40), (hx + f * 110, hy + 10), (hx + f * 60, hy + 40), (hx - f * 20, hy + 36)], hexc("#F2E2B8"), INKC, 4)
        c.poly([(hx - f * 6, hy - 18), (hx + f * 4, hy - 64), (hx + f * 26, hy - 28)], hexc("#F2E2B8"), INKC, 3)
        c.ell((hx + f * 50 - 7, hy - 14, hx + f * 50 + 7, hy), INKC)
        c.line([(hx - f * 14, hy - 10), (hx - f * 30, hy + 36)], hexc("#B3261E"), 16)
    knight(250, 1, hexc("#FF3D6B")); knight(790, -1, hexc("#FFCC40"))
    # bucket plume tag
    img = c.done()
    ctext(img, 512, 150, "JOUST NIGHT", "bangers", 900, 180, hexc("#FFCC40"), stroke=8, stroke_fill=INKC)
    ctext(img, 512, 320, "Friday · 8 pm · Student Union lawn", "cinzel", 900, 42, hexc("#FFFFFF"), weight=800)
    ctext(img, 512, 1230, "BRING A HORSE OR BE THE HORSE", "bangers", 900, 74, hexc("#FFFFFF"), stroke=5, stroke_fill=INKC)
    ctext(img, 512, 1310, "Bucket accepted as helmet  ·  nobles pay full price, peasants get pretzels", "ui", 900, 28, hexc("#E8DDF5"), weight=700)
    img = vignette(grain(img, 10), 55)
    save(img, "poster_joust_night_1024x1408.png")

def rocket_ride():
    W = H = 1024
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (22, 28, 70), (60, 40, 110))
    c.img = img; c.d = ImageDraw.Draw(img)
    for i in range(70):
        r = random.Random(i + 9)
        star(c, r.randrange(30, 994), r.randrange(30, 994), r.choice((3, 5, 7)), (255, 255, 255, 200))
    c.rrect((24, 24, 1000, 1000), 30, (0, 0, 0, 0), None) if False else None
    # rocket
    cx = 400
    c.oy = 70
    c.poly([(cx - 90, 380), (cx - 190, 640), (cx - 90, 600)], hexc("#FF3D6B"), INKC, 6)
    c.poly([(cx + 90, 380), (cx + 190, 640), (cx + 90, 600)], hexc("#FF3D6B"), INKC, 6)
    c.poly(ell_pts(cx, 300, 100, 180, 180, 360, 30) + [(cx + 100, 300), (cx + 110, 640), (cx - 110, 640), (cx - 100, 300)], hexc("#F4F6FA"), INKC, 6)
    c.poly(ell_pts(cx, 300, 100, 180, 180, 360, 30), hexc("#FF3D6B"), INKC, 6)
    c.ell((cx - 54, 400, cx + 54, 508), hexc("#8EC5EA"), INKC, 6)
    c.arc((cx - 40, 412, cx + 20, 470), 200, 270, (255, 255, 255, 220), 8)
    c.rrect((cx - 70, 560, cx + 70, 590), 6, hexc("#FFCC40"), INKC, 3)
    c.poly([(cx - 70, 640), (cx + 70, 640), (cx + 30, 780), (cx, 740), (cx - 30, 780)], hexc("#FFCC40"), INKC, 5)
    c.poly([(cx - 40, 650), (cx + 40, 650), (cx + 0, 740)], hexc("#FF8A3D"))
    c.oy = 0
    c.ell((660, 560, 960, 860), hexc("#FFCC40"), INKC, 8)
    c.ell((680, 580, 940, 840), hexc("#FFE08A"), INKC, 3)
    img = c.done()
    ctext(img, 512, 30, "ROCKET RIDE", "bangers", 900, 140, hexc("#FFCC40"), stroke=8, stroke_fill=INKC)
    ctext(img, 810, 615, "50¢", "bangers", 230, 150, hexc("#23262d"))
    ctext(img, 512, 950, "Space, the moon, or the end of the block. Mostly the block.  ·  riders under 40 lbs", "ui", 900, 28, hexc("#C9C2F0"), weight=700)
    img = vignette(grain(img, 8), 50)
    save(img, "sign_rocket_ride_1024x1024.png")

def harbor_transit():
    W, H = 2048, 512
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (24, 40, 86), (14, 22, 52))
    c.img = img; c.d = ImageDraw.Draw(img)
    for i in range(50):
        r = random.Random(i + 40)
        star(c, r.randrange(20, 2028), r.randrange(10, 500), r.choice((2, 3, 4)), (255, 255, 255, 170))
    # bus
    c.rrect((1280, 220, 1960, 400), 30, hexc("#F4F6FA"), INKC, 5)
    c.rrect((1280, 340, 1960, 366), 4, hexc("#FF3D6B"))
    for i in range(6):
        c.rrect((1310 + i * 105, 245, 1395 + i * 105, 310), 10, hexc("#8EC5EA"), INKC, 3)
    for x in (1400, 1840):
        c.ell((x - 46, 360, x + 46, 452), INKC); c.ell((x - 22, 384, x + 22, 428), hexc("#C9CED8"))
    c.poly([(1700, 220), (1740, 190), (1790, 190), (1830, 220)], hexc("#C9CED8"), INKC, 3)  # roof pod
    # tiny saucer escort
    c.poly(ell_pts(1620, 110, 90, 28, 0, 360, 30), hexc("#C9CED8"), INKC, 4)
    c.poly(ell_pts(1620, 96, 44, 34, 180, 360, 20), hexc("#8EC5EA"), INKC, 4)
    img = c.done()
    ctext(img, 640, 40, "HARBOR TRANSIT", "bebas", 1100, 190, hexc("#FFFFFF"))
    ctext(img, 640, 250, "Ride the bus or walk the hill.", "title", 1100, 120, hexc("#FFCC40"), weight=800)
    ctext(img, 640, 420, "Even an NBA player can't hit every shot. Next bus: soon-ish.", "ui", 1100, 34, hexc("#B7C2E6"), weight=700)
    img = vignette(grain(img, 8), 45)
    save(img, "ad_harbor_transit_2048x512.png")

def chalkboard():
    W, H = 1024, 1024
    img = Image.new("RGBA", (W, H), hexc("#2B3A33"))
    d = ImageDraw.Draw(img)
    rnd = random.Random(2)
    dust = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dust)
    for _ in range(40):  # chalk dust smears
        x, y = rnd.randrange(W), rnd.randrange(H)
        dd.ellipse([x - 90, y - 40, x + 90, y + 40], fill=(255, 255, 255, 9))
    img = Image.alpha_composite(img, dust.filter(ImageFilter.GaussianBlur(30)))
    d = ImageDraw.Draw(img)
    for i, col in enumerate(("#8B5E3C", "#A9784B")):
        d.rectangle([i * 10, i * 10, W - 1 - i * 10, H - 1 - i * 10], outline=hexc(col), width=26 - i * 12)
    CH = hexc("#F5F1E4"); YE = hexc("#FFD76A"); PK = hexc("#FF9DB4")
    ctext(img, 512, 60, "TODAY", "marker", 800, 110, YE)
    d.line([(150, 190), (874, 190)], fill=CH, width=5)
    items = [("Ambrosia Latte", "the gods kept it to themselves. we didn't.", CH), ("Black Hole Cold Brew", "drink it or orbit it", CH),
             ("The Knight Shift", "for whoever's working the late one", CH), ("Scone of Destiny", "1 free per hero!!", PK)]
    y = 230
    for a, b, col in items:
        ctext(img, 512, y, a, "hand", 800, 84, col, weight=700)
        ctext(img, 512, y + 86, b, "hand", 800, 46, hexc("#C9D5CE"), weight=500)
        y += 170
    # doodles
    d.polygon([(900, 840), (940, 840), (922, 880), (952, 880), (890, 960), (905, 905), (880, 905)], outline=YE, width=4)
    d.ellipse([90, 860, 190, 960], outline=CH, width=4); d.ellipse([60, 890, 220, 930], outline=CH, width=3)
    ctext(img, 512, 946, "Put in enough coffee, you get enough essay.", "hand", 800, 38, hexc("#A9B8B0"))
    img = vignette(grain(img, 12), 55)
    save(img, "board_cafe_chalkboard_1024x1024.png")

if __name__ == "__main__":
    quest_board(); joust_poster(); rocket_ride(); harbor_transit(); chalkboard()
