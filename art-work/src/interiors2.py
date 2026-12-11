"""Six more shop-window interior cards for Old Mill Square (punch list #32): public library, SPINS records, Night Owl Diner,
Harbor Bakery, the old video store (now vape + phone), the Lyric theater lobby. 1024x512, same style and pipeline as interiors.py
(Pillow, 2x supersample, lit from inside; warm light is amber #FFA45A-ish after amber_shift; interior paint chroma up to ~0.16).
usage: python3 interiors2.py -> ../city/interiors/interior_<name>_1024x512.png + INTERIORS_SHEET_MILL_SQUARE.png"""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw
import artlib
from interiors import Scene, C, sc, S, OUT, person
def checker(s, y0, vpx, cols, n=16, rows=8, x0=512, y_far=0, a=("#E8E1CC", "#B8443B")):
    for i in range(-n, n):
        for j in range(rows):
            def P(u, v):
                yv = y0 + (512 - y0) * v / rows; sp = (v / rows); return (x0 + u * 46 * (1 + sp * 2.6), yv)
            if (i + j) % 2 == 0: s.poly([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], C(a[0]))
            else: s.poly([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], C(a[1]))

def pendant(s, x, y, col="#FFB35A", r=18, drop=60):
    s.line([(x, 0), (x, y - drop)], C("#2A1C16"), 1.5)
    s.poly([(x - r, y - drop + 12), (x + r, y - drop + 12), (x + r * 0.6, y - drop), (x - r * 0.6, y - drop)], C("#2A1C16"))
    s.glow(lambda d: d.ellipse([(x - r) * S, (y - drop + 6) * S, (x + r) * S, (y - drop + 22) * S], fill=C(col, 255)), 16, 1.1)

def library():
    s = Scene(11)
    s.room((512, 225), (190, 120, 834, 385), C("#2F5A4A"), C("#5A3B28"), C("#E8DDC0"), side=C("#2A4F41"))
    s.vgrad((190, 120, 834, 385), C("#356A55"), C("#27483C"))
    cols = ["#E85B4F", "#F2C45A", "#3AC1D6", "#E8E1CC", "#7B5CC9", "#E5776A", "#2F7FB0", "#E8A33B", "#8BC76B"]
    rnd = random.Random(5)
    for sh in range(4):                                  # back-wall shelves full of books
        yb = 138 + sh * 62
        s.rect((190, yb + 50, 834, yb + 58), C("#7A4A2A"))
        x = 196
        while x < 826:
            w = rnd.randint(9, 19); h = rnd.randint(34, 49); s.rect((x, yb + 50 - h, x + w - 1, yb + 50), C(cols[rnd.randrange(len(cols))]), 1); x += w
    for side in (-1, 1):                                 # receding side shelves
        for k in range(6):
            xa = 190 - side * 0 if side < 0 else 834
            t0, t1 = k / 6, (k + 1) / 6
            xs0 = (0 + (190 - 0) * t0) if side < 0 else (1024 - (1024 - 834) * t0); xs1 = (190 * t1) if side < 0 else (1024 - (1024 - 834) * t1)
            s.poly([(xs0, 20 + 100 * t0 * 0.9), (xs1, 20 + 100 * t1 * 0.9 + 6), (xs1, 480 - 95 * t1), (xs0, 480 - 95 * t0 * 0.9)], C(cols[(k * 3 + (2 if side > 0 else 0)) % len(cols)], 255) if k % 2 == 0 else C("#7A4A2A"))
    s.poly([(0, 512), (1024, 512), (834, 385), (190, 385)], C("#6A4630"))
    for k in range(-8, 10): s.line([(512 + k * 30, 385), (512 + k * 100, 512)], C("#4A2F20"), 1.5)
    s.rect((330, 345, 690, 372), C("#8A5A32"), 4); s.rect((340, 372, 350, 440), C("#5A3B28")); s.rect((670, 372, 680, 440), C("#5A3B28"))   # reading table
    for lx in (400, 512, 620):                                                                                                       # banker's lamps
        s.rect((lx - 3, 322, lx + 3, 345), C("#2A1C16")); s.ell((lx - 20, 300, lx + 20, 328), C("#1F7A4E"))
        s.glow(lambda d, lx=lx: d.ellipse([(lx - 22) * S, (320) * S, (lx + 22) * S, (336) * S], fill=C("#FFB35A", 255)), 18, 1.2)
    s.glow(lambda d: d.rectangle([190 * S, 120 * S, 834 * S, 385 * S], fill=(255, 180, 90, 60)), 50, 0.3)
    return s.finish("library", 0.5, 5, warm=(1.04, 1.0, 0.95))

def spins():
    s = Scene(12)
    s.room((512, 235), (170, 130, 854, 372), C("#1B1530"), C("#2A1E40"), C("#0E0A1C"), side=C("#16112A"))
    cols = ["#E85B4F", "#F2C45A", "#3AC1D6", "#E8E1CC", "#B26CFF", "#FF6C9B", "#7CFF9A", "#2F7FB0"]
    rnd = random.Random(8)
    for r in range(3):                                   # album wall: 3 rows of sleeves
        for k in range(14):
            x = 180 + k * 48; y = 142 + r * 76
            c = cols[rnd.randrange(len(cols))]; s.rect((x, y, x + 44, y + 70), C(c), 2)
            s.ell((x + 8, y + 12, x + 36, y + 40), C(["#1B1530", "#FFFFFF", "#F2C45A"][rnd.randrange(3)], 230)); s.rect((x + 8, y + 50, x + 36, y + 54), C("#1B1530", 160))
    s.poly([(0, 512), (1024, 512), (854, 372), (170, 372)], C("#2A1E40"))
    for k in range(-9, 11): s.line([(512 + k * 30, 372), (512 + k * 110, 512)], C("#15102A"), 1.5)
    for bx in (200, 430, 660):                           # record crates in the foreground
        s.poly([(bx, 400), (bx + 180, 400), (bx + 200, 470), (bx - 20, 470)], C("#B58B52")); s.rect((bx - 20, 440, bx + 200, 470), C("#8A5A32"))
        for k in range(10): s.rect((bx + 6 + k * 17, 384, bx + 18 + k * 17, 410), C(cols[(k + bx // 10) % len(cols)]), 1)
    s.rect((440, 318, 590, 346), C("#2A2A30"), 4); s.ell((460, 320, 520, 344), C("#0B0B12")); s.ell((486, 328, 494, 336), C("#E85B4F"))   # turntable on the counter
    s.glow(lambda d: [d.line(sc([(250, 112), (770, 112)]), fill=(217, 111, 166, 255), width=6 * S)], 12, 1.0)
    s.text((512, 74), "SPINS", "bangers", 56, C("#D96FA6"), "ma")
    for k in range(18):                                 # string lights
        x = 40 + k * 56; y = 40 + 16 * math.sin(k * 0.9)
        s.glow(lambda d, x=x, y=y: d.ellipse([(x - 4) * S, (y - 4) * S, (x + 4) * S, (y + 4) * S], fill=C(["#FFA45A", "#FF6C9B", "#3AC1D6"][k % 3], 255)), 7, 1.1)
    return s.finish("spins", 0.55, 5, warm=(1.04, 0.98, 0.98))

def diner():
    s = Scene(13)
    s.room((512, 225), (170, 118, 854, 380), C("#D8C79C"), C("#B8443B"), C("#F2E6C2"), side=C("#C9B98C"))
    s.rect((170, 250, 854, 380), C("#E85B4F")); s.rect((170, 244, 854, 252), C("#E8E1CC"))                       # red wainscot band
    s.rect((185, 140, 330, 230), C("#6BA7C9"), 4, outline=C("#E8E1CC"), w=4)                                      # window onto a night street
    s.rect((690, 140, 835, 230), C("#6BA7C9"), 4, outline=C("#E8E1CC"), w=4)
    s.ell((470, 134, 554, 218), C("#F4F1E6"), outline=C("#2A1C16"), w=5); s.line([(512, 176), (512, 148)], C("#2A1C16"), 3); s.line([(512, 176), (532, 184)], C("#2A1C16"), 3)   # round clock
    s.glow(lambda d: d.rectangle([420 * S, 90 * S, 604 * S, 108 * S], fill=(51, 242, 255, 255)), 9, 1.0); s.text((512, 88), "OPEN", "bebas", 22, C("#E8FFFF"), "ma")
    checker(s, 380, 512, None)
    s.rect((150, 340, 880, 372), C("#E8E1CC"), 5); s.rect((150, 372, 880, 440), C("#B8443B"), 3)                  # counter
    for k in range(7):                                                                                           # stools
        x = 190 + k * 100; s.ell((x - 24, 388, x + 24, 410), C("#E85B4F")); s.rect((x - 4, 410, x + 4, 470), C("#8F959B")); s.ell((x - 20, 466, x + 20, 480), C("#8F959B"))
    s.rect((620, 296, 790, 340), C("#DCE8E4", 200), 4, outline=C("#8F959B"), w=3)                                  # pie case
    for k in range(3): s.ell((630 + k * 52, 312, 678 + k * 52, 336), C(["#E8A33B", "#C65B4B", "#F2D9A0"][k]))
    for k in range(6): pendant(s, 230 + k * 120, 130, "#FFB35A", 16, 52)
    s.glow(lambda d: d.rectangle([170 * S, 118 * S, 854 * S, 380 * S], fill=(255, 175, 90, 70)), 50, 0.35)
    return s.finish("diner", 0.5, 5, warm=(1.05, 1.0, 0.94))

def bakery():
    s = Scene(14)
    s.room((512, 225), (170, 115, 854, 380), C("#F6D7DA"), C("#E8E1CC"), C("#FFF3E0"), side=C("#EFC6CB"))
    for r in range(8):                                                                                           # pink wall tiles
        for k in range(32):
            if (r + k) % 2: s.rect((170 + k * 21.4, 115 + r * 18.5, 170 + k * 21.4 + 21.4, 115 + r * 18.5 + 18.5), C("#F3C3CC"))
    for sh in range(2):                                                                                          # bread shelves
        yb = 160 + sh * 70; s.rect((200, yb + 40, 560, yb + 46), C("#8A5A32"))
        for k in range(9):
            x = 214 + k * 38; s.ell((x, yb + 14, x + 32, yb + 42), C(["#C28A4B", "#D9953E", "#B58B52"][k % 3]))
            s.line([(x + 6, yb + 22), (x + 12, yb + 34)], C("#F2D9A0"), 2); s.line([(x + 16, yb + 20), (x + 22, yb + 33)], C("#F2D9A0"), 2)
    s.rect((600, 150, 830, 280), C("#E8E1CC"), 6, outline=C("#B88563"), w=4); s.text((715, 172), "FRESH", "bangers", 30, C("#E85B8F"), "ma"); s.text((715, 212), "TODAY", "bangers", 30, C("#E85B8F"), "ma")   # chalk-ish sign
    s.poly([(0, 512), (1024, 512), (854, 380), (170, 380)], C("#E8E1CC"))
    for k in range(-12, 14): s.line([(512 + k * 28, 380), (512 + k * 100, 512)], C("#CFC8B4"), 1.5)
    s.rect((150, 330, 880, 372), C("#FFFFFF"), 4); s.rect((150, 372, 880, 450), C("#E85B8F"), 3)                  # counter + case
    s.rect((190, 262, 840, 330), C("#DCE8E4", 150), 4, outline=C("#8F959B"), w=3)
    for k in range(10):
        x = 210 + k * 62; kind = k % 3
        s.ell((x, 300, x + 46, 326), C(["#E85B8F", "#F2C45A", "#7DB58C"][kind])); s.ell((x + 8, 292, x + 38, 312), C(["#FFE9F3", "#E8A33B", "#F7FFF4"][kind]))
    for k in range(5): pendant(s, 260 + k * 130, 120, "#FFB35A", 15, 50)
    s.glow(lambda d: d.rectangle([170 * S, 115 * S, 854 * S, 380 * S], fill=(255, 190, 120, 70)), 50, 0.35)
    return s.finish("bakery", 0.5, 5, warm=(1.04, 1.0, 0.97))

def video():
    s = Scene(15)
    s.room((512, 235), (170, 130, 854, 372), C("#2A2640"), C("#3A3550"), C("#15121F"), side=C("#221E36"))
    rnd = random.Random(3)
    for sh in range(4):                                                                                          # old VHS shelves, half emptied
        yb = 140 + sh * 58; s.rect((170, yb + 48, 450, yb + 54), C("#4A3A60"))
        for k in range(17):
            if rnd.random() < 0.25: continue
            x = 176 + k * 16; s.rect((x, yb + 4, x + 13, yb + 48), C("#15121F")); s.rect((x + 2, yb + 12, x + 11, yb + 26), C(["#E85B4F", "#F2C45A", "#3AC1D6", "#B26CFF"][rnd.randrange(4)]))
    s.poly([(0, 512), (1024, 512), (854, 372), (170, 372)], C("#3A3550"))
    for k in range(-9, 11): s.line([(512 + k * 30, 372), (512 + k * 110, 512)], C("#221E36"), 1.5)
    s.rect((480, 150, 840, 330), C("#14111E"), 4, outline=C("#6C9BFF"), w=3)                                      # new phone wall
    for r in range(3):
        for k in range(6):
            x = 496 + k * 56; y = 166 + r * 52; s.rect((x, y, x + 36, y + 42), C("#0B0B12"), 4); s.glow(lambda d, x=x, y=y: d.rectangle([(x + 3) * S, (y + 3) * S, (x + 33) * S, (y + 39) * S], fill=C(["#6C9BFF", "#7CFF9A", "#FF6C9B"][(r + k) % 3], 230)), 6, 0.7)
    s.rect((150, 340, 880, 372), C("#5A4A7A"), 5); s.rect((150, 372, 880, 440), C("#2A2640"), 3)
    for k in range(6):                                                                                           # vape display on the counter
        x = 520 + k * 52; s.rect((x, 300, x + 10, 340), C(["#7CFF9A", "#3AC1D6", "#FF6C9B", "#F2C45A"][k % 4]), 3)
    s.glow(lambda d: d.line(sc([(480, 114), (840, 114)]), fill=(60, 255, 190, 255), width=5 * S), 10, 1.1); s.text((660, 90), "VAPE + PHONE", "bebas", 30, C("#C8FFE8"), "ma")
    s.text((310, 108), "VIDEO VAULT", "bebas", 20, C("#8F7FB0", 150), "ma")                                       # the old sign, faded
    s.glow(lambda d: d.rectangle([170 * S, 130 * S, 854 * S, 372 * S], fill=(120, 140, 255, 50)), 50, 0.3)
    return s.finish("video", 0.6, 6, warm=(0.98, 1.0, 1.04))

def lyric():
    s = Scene(16)
    s.room((512, 230), (170, 112, 854, 382), C("#7A1F2E"), C("#9A2B3A"), C("#2A0F18"), side=C("#6A1A28"))
    s.vgrad((170, 112, 854, 382), C("#8A2536"), C("#5A1622"))
    s.poly([(0, 512), (1024, 512), (854, 382), (170, 382)], C("#B8283D"))                                          # red carpet
    s.poly([(420, 512), (604, 512), (560, 382), (464, 382)], C("#F2C45A", 90))
    for k in range(-6, 8): s.line([(512 + k * 40, 382), (512 + k * 130, 512)], C("#8A1F32"), 1.5)
    for x, col in ((200, "#F2C45A"), (330, "#3AC1D6"), (700, "#E85B8F"), (830, "#B26CFF")):                         # framed show posters
        s.rect((x - 46, 150, x + 46, 290), C("#2A0F18"), 3, outline=C("#F2C45A"), w=4); s.rect((x - 38, 158, x + 38, 282), C(col), 2)
        s.ell((x - 20, 180, x + 20, 220), C("#FFFFFF", 230)); s.rect((x - 28, 240, x + 28, 248), C("#2A0F18", 200)); s.rect((x - 22, 256, x + 22, 262), C("#2A0F18", 160))
    s.rect((440, 180, 584, 330), C("#3A1620"), 5, outline=C("#F2C45A"), w=4)                                       # theatre doors
    s.rect((446, 186, 510, 324), C("#2A0F18"), 3); s.rect((514, 186, 578, 324), C("#2A0F18"), 3)
    s.rect((150, 338, 330, 372), C("#2A0F18"), 4); s.rect((150, 372, 330, 440), C("#E8A33B"), 3)                      # ticket / snack counter
    s.rect((390, 300, 440, 372), C("#E85B4F"), 5); s.rect((396, 262, 434, 300), C("#DCE8E4", 200), 4)                 # popcorn machine
    for k in range(10): s.ell((402 + (k % 5) * 6, 266 + (k // 5) * 12, 412 + (k % 5) * 6, 276 + (k // 5) * 12), C("#FFF3C0"))
    s.glow(lambda d: [d.line(sc([(170, 100), (854, 100)]), fill=(255, 164, 90, 255), width=5 * S)], 10, 1.0)
    for k in range(13): s.glow(lambda d, k=k: d.ellipse([(190 + k * 50 - 5) * S, 98 * S, (190 + k * 50 + 5) * S, 108 * S], fill=C("#FFF1C0", 255)), 8, 1.2)   # marquee bulbs
    s.text((512, 40), "THE LYRIC", "cinzel", 34, C("#FFE9B0"), "ma", weight=700)
    s.glow(lambda d: d.ellipse([430 * S, 10 * S, 594 * S, 90 * S], fill=(255, 170, 90, 255)), 40, 0.7)             # chandelier-ish glow
    return s.finish("lyric", 0.5, 5, warm=(1.04, 1.0, 0.94))

if __name__ == "__main__":
    names = [("library", library()), ("spins", spins()), ("diner", diner()), ("bakery", bakery()), ("video", video()), ("lyric", lyric())]
    sheet = Image.new("RGB", (2048 + 60, 3 * 600 + 70), (22, 22, 28)); d = ImageDraw.Draw(sheet)
    d.text((20, 14), "Old Mill Square shop-window cards (6 x 1024x512) · original, drawn by code · amber window light #FFA45A", font=artlib.font("ui", 26), fill=(240, 232, 215))
    for i, (n, im) in enumerate(names):
        x = 20 + (i % 2) * 1034; y = 60 + (i // 2) * 600
        sheet.paste(im.resize((1024, 512)), (x, y)); d.text((x, y + 520), f"interior_{n}_1024x512.png", font=artlib.font("ui", 22), fill=(200, 200, 210))
    sheet.save(os.path.join(OUT, "INTERIORS_SHEET_MILL_SQUARE.png")); print("mill square cards ok")
