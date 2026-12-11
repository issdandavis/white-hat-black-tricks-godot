from posterlib import *

def name_log():
    W, H = 1024, 1408
    img = Image.new("RGBA", (W, H), hexc("#F3EEDF"))
    d = ImageDraw.Draw(img)
    # ruled lines + margin
    for y in range(190, H - 60, 64):
        d.line([(60, y), (W - 50, y)], fill=(120, 150, 190, 120), width=2)
    d.line([(150, 0), (150, H)], fill=(210, 90, 90, 150), width=3)
    for y in (200, 700, 1200):  # binder holes
        d.ellipse([28, y - 22, 72, y + 22], fill=hexc("#8f8a7c"))
        d.ellipse([34, y - 18, 68, y + 18], fill=hexc("#cfc9b8"))
    INK = hexc("#1d2a4a")
    ctext(img, 560, 54, "Name Log", "marker", 700, 92, INK)
    d.line([(190, 160), (860, 160)], fill=INK, width=4)
    entries = [
        ("Mrs. Okafor, night custodian", 255), ("Riley Cho, 2nd-floor hall", 235), ("Lena Brandt", 255),
        ("Tomás Reyes, late-bus rider", 225), ("Walt, 3rd-floor lab", 200), ("Imani Brooks", 170),
        ("J. Park", 135), ("Nate", 95), ("", 0), ("", 0),
    ]
    y = 205
    for i, (t, a) in enumerate(entries):
        if t:
            ltext_layer = Image.new("RGBA", (W, 80), (0, 0, 0, 0))
            ImageDraw.Draw(ltext_layer).text((170, 6), t, font=font("hand", 54, 600), fill=(29, 42, 74, a))
            # a little hand wobble
            ltext_layer = ltext_layer.rotate(random.Random(i).uniform(-0.8, 0.8), resample=Image.BICUBIC)
            img.alpha_composite(ltext_layer, (0, y - 4))
        y += 64
    # the numbers that came after the names
    d = ImageDraw.Draw(img)
    ctext_f = font("mono", 40)
    for i, n in enumerate(("#4469", "#4470")):
        d.text((190, y + i * 64), n, font=ctext_f, fill=(90, 90, 100, 130))
    # stamped record number that gets a name written beside it
    stamp = Image.new("RGBA", (360, 120), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([4, 4, 356, 116], radius=10, outline=(150, 40, 40, 215), width=6)
    sd.text((180, 62), "RECORD 4471", font=font("typewriter", 48), fill=(150, 40, 40, 215), anchor="mm")
    rotated(img, stamp, 380, y + 160, -4, shadow=False)
    ltext(img, 190, y + 250, "His name was Nate Briggs.", "hand", 62, INK, weight=700)
    ltext(img, 190, y + 318, "He worked nights. He fixed my wifi once.", "hand", 46, hexc("#3b4a6a"))
    # coffee ring + tape corner
    ring = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    rd.ellipse([8, 8, 250, 250], outline=(140, 95, 50, 70), width=10)
    img.alpha_composite(ring, (700, 1050))
    tape(img, 880, 40, 200, 50, 35)
    img = vignette(grain(img, 7), 40)
    save(img, "quiet_name_log_page_1024x1408.png")

def write_up():
    W, H = 1024, 1408
    img = Image.new("RGBA", (W, H), hexc("#FBFAF6"))
    d = ImageDraw.Draw(img)
    TX = hexc("#2a2a2e")
    d.rectangle([60, 70, 964, 76], fill=TX)
    ltext(img, 70, 90, "HARBORNET NETWORK SERVICES", "typewriter", 44, TX)
    ltext(img, 70, 140, "INCIDENT SUMMARY · CONFIDENTIAL", "typewriter", 30, hexc("#55555c"))
    d.line([(60, 200), (964, 200)], fill=TX, width=3)
    rows = [("DATE:", "Tuesday, 02:14 AM"), ("SYSTEM:", "HarborNet housing records"), ("EMPLOYEE:", None), ("SHIFT:", "Overnight, IT support")]
    y = 230
    for k, v in rows:
        d.text((70, y), k, font=font("typewriter", 32), fill=TX)
        if v:
            d.text((300, y), v, font=font("typewriter", 32), fill=TX)
        else:
            d.rectangle([300, y - 2, 640, y + 38], fill=hexc("#101014"))
        y += 56
    y += 20
    d.line([(60, y), (964, y)], fill=TX, width=2)
    y += 26
    body = ("FINDINGS: Unusual activity on HarborNet was traced to a login belonging to the employee named above. "
            "Per policy, the account holder is held responsible for activity on the account.\n\n"
            "ACTION: Written up. Overnight shifts suspended pending review.\n\n"
            "NOTE: No further investigation is required.")
    d2 = ImageDraw.Draw(img)
    f = font("typewriter", 30)
    for para in body.split("\n\n"):
        for ln in wrap(para, f, 840, d2):
            d2.text((70, y), ln, font=f, fill=TX); y += 42
        y += 24
    # signature block
    d.line([(70, 1290), (440, 1290)], fill=TX, width=2)
    d.text((70, 1300), "Director of Operations", font=font("typewriter", 26), fill=hexc("#55555c"))
    # margin notes in ink pen
    PEN = hexc("#1b3fa6")
    d.line([(650, 366), (700, 366)], fill=PEN, width=5)
    d.polygon([(648, 366), (676, 352), (676, 380)], fill=PEN)
    ltext(img, 700, 336, "Nate Briggs.", "hand", 48, PEN, weight=700)
    ltext(img, 120, 900, "it wasn't him.", "hand", 110, PEN, weight=700)
    d.line([(125, 1022), (560, 1014)], fill=PEN, width=6)
    ltext(img, 130, 1050, "check the logs. someone used his login.\nthey could ask him or blame him.\nblaming was cheaper.", "hand", 56, PEN, weight=500)
    # paperclip
    clip = Image.new("RGBA", (70, 190), (0, 0, 0, 0))
    cd = ImageDraw.Draw(clip)
    cd.rounded_rectangle([8, 8, 62, 182], radius=26, outline=hexc("#9aa0a8"), width=6)
    cd.rounded_rectangle([22, 40, 48, 170], radius=12, outline=hexc("#9aa0a8"), width=5)
    rotated(img, clip, 900, 90, 6, shadow=True)
    # coffee ring
    ring = Image.new("RGBA", (240, 240), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse([8, 8, 232, 232], outline=(140, 95, 50, 80), width=9)
    img.alpha_composite(ring, (640, 1110))
    img = vignette(grain(img, 6), 35)
    save(img, "quiet_printed_write_up_1024x1408.png")

def carved_bird():
    W = H = 1024
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (58, 44, 36), (30, 24, 22))
    c.img = img; c.d = ImageDraw.Draw(img)
    # warm side light
    lt = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
    ImageDraw.Draw(lt).ellipse([-300, -200, 1300, 1400], fill=(255, 190, 110, 70))
    img.alpha_composite(lt.filter(ImageFilter.GaussianBlur(160)))
    c.d = ImageDraw.Draw(img)
    # shelf plank
    c.rrect((0, 720, 1024, 1024), 0, hexc("#6B4A32"))
    c.rrect((0, 720, 1024, 760), 0, hexc("#8A6244"))
    for i in range(9):
        y = 780 + i * 28
        c.line([(0, y), (1024, y + (i % 3) * 6 - 6)], (60, 40, 28, 90), 3)
    # books leaning on the left
    for i, (col, w_) in enumerate((("#3A4C6E", 60), ("#7A3A3A", 70), ("#46604A", 54))):
        x = 40 + sum(w for _, w in (("", 60), ("", 70))[:i])
        c.rrect((x, 360 + i * 10, x + w_, 720), 6, hexc(col))
    # bird: simple, hand-carved
    bx, by = 560, 700
    body = ell_pts(bx, by - 150, 150, 110, 0, 360, 60)
    c.poly(body, hexc("#C79A62"), hexc("#3a2a1e"), 4)
    c.poly(ell_pts(bx + 120, by - 230, 70, 64, 0, 360, 40), hexc("#CFA46C"), hexc("#3a2a1e"), 4)
    c.poly([(bx + 176, by - 236), (bx + 250, by - 214), (bx + 176, by - 202)], hexc("#B58650"), hexc("#3a2a1e"), 4)
    c.ell((bx + 130, by - 252, bx + 150, by - 232), hexc("#2a1c12"))
    # tail
    c.poly([(bx - 130, by - 120), (bx - 280, by - 90), (bx - 270, by - 150), (bx - 140, by - 170)], hexc("#B58650"), hexc("#3a2a1e"), 4)
    # wing carving lines + chisel marks
    for i in range(4):
        c.arc((bx - 110 + i * 20, by - 220 + i * 12, bx + 60 - i * 8, by - 70), 190, 330, (80, 52, 30, 200), 4)
    for _ in range(40):
        r = random.Random(_)
        x, y = bx + r.uniform(-120, 100), by - 150 + r.uniform(-70, 80)
        c.line([(x, y), (x + 9, y - 4)], (255, 225, 170, 90), 2)
    # feet
    for dx in (-30, 40):
        c.line([(bx + dx, by - 50), (bx + dx, by + 18)], hexc("#3a2a1e"), 6)
    # gentle shadow + a little dust
    img = c.done()
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([300, 690, 860, 740], fill=(0, 0, 0, 120))
    img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(12)))
    # re-draw bird feet over the shadow: acceptable (feet drawn first)
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    for _ in range(25):
        x, y = rnd.randrange(W), rnd.randrange(600)
        d.ellipse([x, y, x + 2, y + 2], fill=(255, 230, 190, 40))
    img = vignette(grain(img, 9), 90)
    save(img, "quiet_carved_bird_on_shelf_1024x1024.png")

if __name__ == "__main__":
    name_log(); write_up(); carved_bird()
