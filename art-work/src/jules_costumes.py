from jules_figure import *

CREAM = hexc("#F3EFE6")
BLUE_STRIPE = hexc("#BFD3EA")
FOAM = hexc("#B9BEC6")
TAPE = hexc("#6D737C")
NOODLE = hexc("#FFB000")
CARD = hexc("#B98A55")
NAVY = hexc("#1F2A44")

def tee_arms_bare(c, top=TEE):
    for sx in (-1, 1):
        sh = (CX + sx * 125, 222); el = (CX + sx * 148, 365); wr = (CX + sx * 150, 478)
        c.limb([sh, el, wr], 58, SKIN, OUT)
        c.limb([sh, (CX + sx * 134, 270)], 70, top, OUT)         # short sleeve
        c.ell((CX + sx * 150 - 30, 484, CX + sx * 150 + 30, 546), SKIN, OUT, 3)

def torso_plain(c, top=TEE, hem=520):
    c.poly([(CX - 128, 215), (CX - 100, 190), (CX + 100, 190), (CX + 128, 215), (CX + 118, hem), (CX - 118, hem)], top, OUT)
    c.poly([(CX + 70, 200), (CX + 128, 215), (CX + 118, hem), (CX + 60, hem)], shade(top, -0.1))

def head_bare(c, mood="neutral"):
    face_front(c, mood=mood)
    # hair, swept crop
    c.poly(ell_pts(CX, 62, 70, 58, 180, 360, 40) + [(CX + 62, 74), (CX + 20, 60), (CX - 30, 66), (CX - 62, 76)], HAIR, OUT, 3)
    c.poly([(CX - 66, 70), (CX - 56, 100), (CX - 62, 76)], HAIR)

def zeus(c):
    legs_front(c)
    tee_arms_bare(c)
    torso_plain(c)
    # raised right arm holding the cardboard lightning bolt (viewer's left)
    c.limb([(CX - 125, 222), (CX - 200, 170), (CX - 214, 90)], 58, SKIN, OUT)
    c.ell((CX - 242, 40, CX - 188, 100), SKIN, OUT, 3)
    face_front(c, mood="smug")
    head_bare(c, "smug")
    # cotton-ball beard
    for (x, y, r) in [(-40, 128, 20), (-20, 146, 24), (6, 154, 26), (30, 146, 24), (46, 128, 20), (0, 134, 22), (-50, 110, 14), (50, 110, 14)]:
        c.ell((CX + x - r, y - r, CX + x + r, y + r), (252, 252, 250, 255), OUT, 2)
    c.arc((CX - 18, 118, CX + 18, 138), 20, 160, hexc("#4a2a22"), 4)
    # the bedsheet toga: one shoulder, diagonal drape, skirt to the knee
    sheet = [(CX - 128, 205), (CX - 60, 190), (CX + 124, 330), (CX + 130, 470), (CX + 150, 712), (CX - 140, 724), (CX - 128, 470), (CX - 120, 330)]
    c.poly(sheet, CREAM, OUT, 3)
    for i in range(0, 12):   # faint bedsheet stripes
        y = 214 + i * 44
        c.line([(CX - 140 + i * 6, y), (CX + 146, y + 24)], BLUE_STRIPE, 6, False)
    c.poly([(CX - 128, 205), (CX - 60, 190), (CX - 50, 240), (CX - 130, 270)], shade(CREAM, -0.06), OUT, 2)     # knot at the shoulder
    c.ell((CX - 148, 196, CX - 108, 240), shade(CREAM, -0.12), OUT, 2)
    c.poly([(CX + 150, 712), (CX + 120, 740), (CX + 60, 716), (CX + 10, 738), (CX - 50, 718), (CX - 100, 742), (CX - 140, 724)], CREAM, OUT, 3)
    # curtain-tie belt
    c.poly([(CX - 124, 452), (CX + 128, 456), (CX + 128, 480), (CX - 124, 476)], hexc("#C9A227"), OUT, 2)
    c.line([(CX + 60, 478), (CX + 54, 548)], hexc("#C9A227"), 8)
    c.ell((CX + 40, 540, CX + 70, 576), hexc("#E0BE45"), OUT, 2)
    # laurel wreath made of plastic leaves
    for i in range(15):
        a = math.radians(188 + i * 11.5)
        x = CX + 66 * math.cos(a); y = 66 + 40 * math.sin(a)
        rot = a + math.pi / 2
        pts = [(x + math.cos(rot) * 3, y + math.sin(rot) * 3)]
        tip = (x + math.cos(rot + 0.1) * 28, y + math.sin(rot + 0.1) * 28)
        l = [(x - 9 * math.cos(a), y - 9 * math.sin(a)), tip, (x + 9 * math.cos(a), y + 9 * math.sin(a))]
        c.poly(l, hexc("#4C9A3C") if i % 2 else hexc("#6BB04A"), OUT, 1.5)
    # cardboard lightning bolt with gold foil
    bx, by = CX - 215, 20
    bolt = [(bx - 30, by - 20), (bx + 30, by - 60), (bx + 6, by - 8), (bx + 46, by - 14), (bx - 22, by + 60), (bx - 4, by + 8), (bx - 40, by + 12)]
    c.poly([(x + 5, y + 5) for x, y in bolt], CARD, OUT, 3)
    c.poly(bolt, GOLD, OUT, 3)
    c.line([(bx - 20, by - 8), (bx + 12, by - 40)], (255, 244, 190, 255), 4)
    c.line([(bx - 10, by + 22), (bx + 14, by - 2)], shade(GOLD, -0.25), 3)

def knight(c):
    # cape behind
    c.poly([(CX - 110, 200), (CX + 110, 200), (CX + 180, 760), (CX + 90, 790), (CX - 90, 780), (CX - 190, 760)], hexc("#D8456A"), OUT, 3)
    c.poly([(CX + 40, 210), (CX + 110, 200), (CX + 180, 760), (CX + 90, 790)], shade(hexc("#D8456A"), -0.18))
    legs_front(c)
    tee_arms_bare(c, hexc("#8E939B"))
    torso_plain(c, hexc("#8E939B"))
    # pool-noodle arm guards
    for sx in (-1, 1):
        c.limb([(CX + sx * 148, 330), (CX + sx * 150, 450)], 70, NOODLE, OUT)
        c.ell((CX + sx * 150 - 12, 322, CX + sx * 150 + 12, 340), shade(NOODLE, -0.35), None)
    # foam chest plate with duct tape
    plate = [(CX - 100, 205), (CX + 100, 205), (CX + 112, 330), (CX + 86, 470), (CX - 86, 470), (CX - 112, 330)]
    c.poly(plate, FOAM, OUT, 3)
    c.poly([(CX + 30, 208), (CX + 100, 205), (CX + 112, 330), (CX + 86, 470), (CX + 30, 470)], shade(FOAM, -0.12))
    for y in (292, 372, 440):
        c.poly([(CX - 108, y), (CX + 108, y - 6), (CX + 108, y + 14), (CX - 108, y + 20)], TAPE, None)
    c.poly([(CX - 24, 205), (CX + 24, 205), (CX + 30, 470), (CX - 30, 470)], hexc("#D8456A"), OUT, 2)      # tabard stripe
    # gold gull crest on the chest
    c.poly([(CX - 24, 320), (CX - 6, 306), (CX, 322), (CX + 6, 306), (CX + 24, 320), (CX + 8, 326), (CX, 340), (CX - 8, 326)], GOLD, OUT, 2)
    # foam shoulder pauldrons
    for sx in (-1, 1):
        c.ell((CX + sx * 128 - 50, 180, CX + sx * 128 + 50, 258), FOAM, OUT, 3)
        c.line([(CX + sx * 128 - 36, 220), (CX + sx * 128 + 36, 196)], TAPE, 8, False)
    # cardboard shield (viewer's right), foam sword (viewer's left)
    c.limb([(CX + 125, 250), (CX + 190, 370)], 52, SKIN, OUT)
    c.ell((CX + 120, 300, CX + 300, 480), CARD, OUT, 4)
    c.ell((CX + 138, 318, CX + 282, 462), shade(CARD, 0.1), OUT, 2)
    c.poly([(CX + 190, 360), (CX + 204, 350), (CX + 210, 366), (CX + 216, 350), (CX + 230, 360), (CX + 218, 368), (CX + 210, 384), (CX + 202, 368)], hexc("#D8456A"), OUT, 2)
    c.line([(CX + 130, 392), (CX + 290, 388)], TAPE, 6, False)
    c.ell((CX + 150 - 30, 470, CX + 150 + 30, 520), SKIN, OUT, 3)
    c.limb([(CX - 125, 222), (CX - 170, 330), (CX - 176, 440)], 58, SKIN, OUT)
    c.poly([(CX - 196, 120), (CX - 156, 120), (CX - 150, 440), (CX - 202, 440)], hexc("#D7DBE1"), OUT, 3)         # blade
    c.line([(CX - 176, 130), (CX - 176, 430)], TAPE, 4, False)
    c.rrect((CX - 236, 440, CX - 118, 464), 8, GOLD, OUT, 3)
    c.rrect((CX - 190, 462, CX - 162, 540), 8, hexc("#6B3E26"), OUT, 3)
    c.ell((CX - 204, 530, CX - 148, 574), GOLD, OUT, 3)
    c.ell((CX - 180 - 30, 450, CX - 180 + 30, 504), SKIN, OUT, 3)
    # neck + bucket helmet (eyes peek through the slit)
    c.rrect((CX - 26, 132, CX + 26, 192), 12, SKIN_D, OUT, 3)
    c.poly([(CX - 76, -6), (CX + 76, -6), (CX + 88, 160), (CX - 88, 160)], hexc("#A9AFB8"), OUT, 4)
    c.poly([(CX + 30, -6), (CX + 76, -6), (CX + 88, 160), (CX + 40, 160)], shade(hexc("#A9AFB8"), -0.18))
    c.rrect((CX - 86, -14, CX + 86, 14), 8, hexc("#C6CBD2"), OUT, 3)
    c.rrect((CX - 92, 146, CX + 92, 168), 8, hexc("#8C929B"), OUT, 3)
    c.rrect((CX - 70, 62, CX + 70, 96), 6, hexc("#101216"), OUT, 3)
    for sx in (-1, 1):
        c.ell((CX + sx * 26 - 13, 70, CX + sx * 26 + 13, 90), (250, 248, 244, 255), None)
        c.ell((CX + sx * 26 - 6 + sx * 2, 72, CX + sx * 26 + 6 + sx * 2, 88), hexc("#3A2418"), None)
    for (x, y) in [(-66, 22), (-24, 22), (24, 22), (66, 22), (-72, 130), (72, 130)]:
        c.ell((CX + x - 7, y - 7, CX + x + 7, y + 7), hexc("#E3D7B0"), OUT, 2)           # bottle-cap rivets
    c.line([(CX - 60, 112), (CX + 60, 112)], shade(hexc("#A9AFB8"), -0.25), 3, False)
    c.line([(CX - 70, 4), (CX - 78, 150)], shade(hexc("#A9AFB8"), 0.25), 3, False)
    # feather-duster plume
    c.rrect((CX - 8, -60, CX + 8, -10), 4, hexc("#6B3E26"), OUT, 2)
    for i in range(-5, 6):
        c.line([(CX, -60), (CX + i * 12, -120 + abs(i) * 8)], hexc("#FF6F8E") if i % 2 else hexc("#FF3D6B"), 9)

def scifi(c):
    SUIT = NAVY
    # glow layer collects seams
    legs_front(c, jeans=SUIT, shoe=hexc("#242B3A"))
    for sx in (-1, 1):   # sci-fi boots up to the shin
        x = CX + sx * 64
        c.rrect((x - 52 + sx * 8, 840, x + 52 + sx * 8, 990), 26, hexc("#242B3A"), OUT)
        c.rrect((x - 52 + sx * 8, 962, x + 52 + sx * 8, 992), 14, hexc("#CFD5E0"), OUT)
        c.poly([(x - 40 + sx * 8, 930), (x + 40 + sx * 8, 930), (x + 40 + sx * 8, 958), (x - 40 + sx * 8, 958)], GOLD)
    for sx in (-1, 1):
        c.limb([(CX + sx * 125, 222), (CX + sx * 150, 365), (CX + sx * 152, 478)], 62, SUIT, OUT)
        c.limb([(CX + sx * 152, 452), (CX + sx * 152, 492)], 66, hexc("#CFD5E0"), OUT, 2)      # gloves cuff
        c.ell((CX + sx * 152 - 30, 488, CX + sx * 152 + 30, 548), hexc("#CFD5E0"), OUT, 3)
    c.poly([(CX - 128, 215), (CX - 100, 190), (CX + 100, 190), (CX + 128, 215), (CX + 118, 520), (CX - 118, 520)], SUIT, OUT)
    c.poly([(CX + 70, 200), (CX + 128, 215), (CX + 118, 520), (CX + 60, 520)], shade(SUIT, -0.25))
    for sx in (-1, 1):   # shoulder pads
        c.ell((CX + sx * 128 - 46, 184, CX + sx * 128 + 46, 252), hexc("#CFD5E0"), OUT, 3)
        c.ell((CX + sx * 128 - 28, 198, CX + sx * 128 + 28, 238), shade(hexc("#CFD5E0"), -0.12), None)
    c.rrect((CX - 124, 470, CX + 124, 512), 10, hexc("#CFD5E0"), OUT, 3)                       # belt
    c.rrect((CX - 34, 462, CX + 34, 520), 10, hexc("#242B3A"), OUT, 3)
    c.rrect((CX - 62, 190, CX + 62, 232), 14, hexc("#CFD5E0"), OUT, 3)                       # collar ring
    c.rrect((CX - 26, 132, CX + 26, 192), 12, SKIN_D, OUT, 3)
    face_front(c, mood="smug")
    c.rrect((CX - 26, 160, CX + 26, 196), 8, SKIN_D, None)
    # helmet shell (visor flipped up)
    c.poly(ell_pts(CX, 56, 82, 76, 180, 360, 40) + [(CX + 82, 70), (CX - 82, 70)], hexc("#CFD5E0"), OUT, 4)
    c.poly([(CX + 30, -16), (CX + 82, 50), (CX + 82, 70), (CX + 40, 70)], shade(hexc("#CFD5E0"), -0.2))
    c.rrect((CX - 90, 56, CX + 90, 76), 10, hexc("#9AA3B3"), OUT, 3)
    for sx in (-1, 1):
        c.ell((CX + sx * 84 - 16, 70, CX + sx * 84 + 16, 126), hexc("#9AA3B3"), OUT, 3)    # ear caps
    c.poly(ell_pts(CX + 8, -6, 74, 58, 180, 360, 30) + [(CX + 82, 6), (CX - 66, 6)], (120, 215, 255, 170), OUT, 3)  # flipped-up visor
    c.line([(CX - 40, -36), (CX + 20, -50)], (255, 255, 255, 220), 4)
    # glowing seams: coral + gold, with a soft bloom
    base = c.img
    gl = Canvas(c.w, c.h, s=c.s); gl.ox, gl.oy = c.ox, c.oy
    def seams(g, w):
        for sx in (-1, 1):
            g.line([(CX + sx * 120, 232), (CX + sx * 100, 310), (CX + sx * 22, 440)], CORAL, w)     # chest V
            g.line([(CX + sx * 142, 260), (CX + sx * 158, 440)], GOLD, w)                         # sleeve stripe
            g.line([(CX + sx * 114, 520), (CX + sx * 108, 840)], CORAL, w)                        # leg stripe
        g.line([(CX - 60, 30), (CX + 60, 30)], CORAL, w)                                         # helmet stripe
        g.poly([(CX - 20, 330), (CX, 306), (CX + 20, 330), (CX + 12, 360), (CX - 12, 360)], GOLD)  # chest emblem
    seams(gl, 7)
    blur = gl.img.filter(ImageFilter.GaussianBlur(12 * c.s))
    c.img = Image.alpha_composite(base, blur)
    c.img = Image.alpha_composite(c.img, blur)
    c.d = ImageDraw.Draw(c.img)
    seams(c, 5)
    c.rrect((CX - 22, 470, CX + 22, 510), 6, GOLD, OUT, 2)
