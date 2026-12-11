"""'ZEUS: Chief Lightning Officer' portrait poster for Jules's room (punch list #15). Same character as the town mural, in the same cartoon-poster style.
usage: python3 hobby_zeus_poster.py -> ../posters/poster_zeus_chief_lightning_officer_1024x1408.png"""
from posters_gods import *
def main():
    W, H = 1024, 1408
    c = Canvas(W, H, s=2)
    img = vgrad(W * 2, H * 2, (86, 74, 170), (232, 244, 255)); c.img = img; c.d = ImageDraw.Draw(img)
    for i in range(16):                                          # sun rays from behind the head
        a = math.radians(-180 + i * 22.5 + 4)
        c.poly([(512, 640), (512 + 1700 * math.cos(a) - 55, 640 + 1700 * math.sin(a) - 0), (512 + 1700 * math.cos(a) + 55, 640 + 1700 * math.sin(a))], (255, 238, 170, 70))
    for x, y, s in ((140, 250, 1.5), (880, 330, 1.3), (80, 980, 1.2), (900, 1010, 1.4), (500, 1130, 1.8)): cloud(c, x, y, s)
    for x, y, s in ((760, 140, 1.5), (210, 520, 1.0), (850, 760, 0.9)): bolt(c, x, y, s)
    # shoulders and toga
    c.poly([(150, 1130), (230, 930), (400, 830), (624, 830), (794, 930), (874, 1130)], TOGA, INKC, 5)
    c.poly([(400, 830), (512, 1000), (624, 830), (700, 840), (560, 1130), (464, 1130), (324, 840)], hexc("#C9D6EC"), INKC, 4)
    c.rrect((140, 1090, 884, 1140), 14, hexc("#E0A83A"), INKC, 5)   # gold belt
    face_zeus(c, 512, 560, 1.45)
    # the clipboard (held up, sleeves rolled) and a laundry basket with a bolt on the washer lid
    c.rrect((700, 760, 940, 1030), 14, hexc("#E6C28A"), INKC, 5); c.rrect((740, 800, 900, 990), 6, (255, 255, 255, 255), INKC, 3)
    for k in range(6): c.line([(758, 830 + k * 26), (880 - (k % 3) * 20, 830 + k * 26)], INKC, 4)
    c.rrect((780, 740, 860, 780), 10, hexc("#C9CED8"), INKC, 4)
    bolt(c, 884, 876, 0.5)
    c.limb([(740, 1050), (800, 1000), (840, 960)], 56, hexc("#E0A878"), INKC, 4)
    img = c.done()
    ctext(img, 512, 18, "ZEUS", "bangers", 900, 330, hexc("#FFCC40"), stroke=14, stroke_fill=INKC)
    ImageDraw.Draw(img).rounded_rectangle([40, 1150, 984, 1336], radius=22, fill=(255, 255, 255, 235), outline=INKC, width=5)
    ctext(img, 512, 1160, "CHIEF LIGHTNING OFFICER", "cinzel", 880, 66, hexc("#23262d"), weight=800)
    ctext(img, 512, 1236, "Whites stay white. Colors stay cold.\nNobody asks how.", "bangers", 880, 46, hexc("#23262d"), stroke=0)
    d = ImageDraw.Draw(img); d.rounded_rectangle([40, 1348, 984, 1390], radius=10, fill=hexc("#E0314F"), outline=INKC, width=4)
    d.text((512, 1369), "EMPLOYEE OF THE EON  ·  ALL ELEMENTS COVERED", font=font("ui", 24, 800), fill=(255, 255, 255, 255), anchor="mm")
    img = vignette(grain(img, 10), 55)
    save(img, "poster_zeus_chief_lightning_officer_1024x1408.png")
main()
