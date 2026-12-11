"""Jules, drawn in code. Units: figure is 1000 tall, centre x = 350 (canvas 700 x 1040)."""
from artlib import *

OUT = hexc("#16181d")
SKIN = hexc("#9E6B4D")
SKIN_D = shade(SKIN, -0.18)
HAIR = hexc("#1C1820")
HOODIE = hexc("#3A3D44")
TEE = hexc("#D9D8D3")
JEANS = hexc("#2A3142")
SHOE = hexc("#3B3D42")
SOLE = hexc("#ECEAE4")
CAP = hexc("#26324A")
PACK = hexc("#23262B")
CORAL = hexc("#FF3D6B")
GOLD = hexc("#FFCC40")
CX = 350

def legs_front(c, bare=False, jeans=JEANS, shoe=SHOE, wide=1.0):
    for sx in (-1, 1):
        x = CX + sx * 62
        col = SKIN if bare else jeans
        c.poly([(x - 52 * wide, 505), (x + 52 * wide, 505), (x + 42 * wide, 930), (x - 42 * wide, 930)], col, OUT)
        if not bare:
            c.line([(x - sx * 14, 530), (x - sx * 6, 920)], shade(col, -0.25), 3)     # inseam shade
            c.line([(x + sx * 30, 760), (x + sx * 26, 790)], shade(col, 0.12), 3)     # knee crease
    for sx in (-1, 1):
        x = CX + sx * 64
        c.rrect((x - 56 + sx * 8, 918, x + 56 + sx * 8, 990), 30, shoe, OUT)
        c.rrect((x - 56 + sx * 8, 962, x + 56 + sx * 8, 992), 14, SOLE, OUT)
        c.line([(x - 18 + sx * 8, 935), (x + 18 + sx * 8, 935)], shade(shoe, 0.25), 3)
        c.line([(x - 12 + sx * 8, 947), (x + 12 + sx * 8, 947)], shade(shoe, 0.25), 3)

def hoodie_front(c, top=HOODIE, arms=True, hem=520, tee=True, pocket=True, drawstrings=True):
    if arms:
        for sx in (-1, 1):
            sh = (CX + sx * 125, 222)
            el = (CX + sx * 150, 365)
            wr = (CX + sx * 152, 478)
            c.limb([sh, el, wr], 64, top, OUT)
            c.limb([(CX + sx * 152, 468), (CX + sx * 152, 486)], 62, shade(top, -0.2), OUT, 2)      # cuff
    c.ell((CX + 125 - 42 + 0, 192, CX + 125 + 42, 262), top, None)
    c.ell((CX - 125 - 42, 192, CX - 125 + 42, 262), top, None)
    c.poly([(CX - 128, 215), (CX - 100, 190), (CX + 100, 190), (CX + 128, 215), (CX + 120, hem), (CX - 120, hem)], top, OUT)
    # side shading
    c.poly([(CX + 70, 200), (CX + 128, 215), (CX + 120, hem), (CX + 60, hem)], shade(top, -0.14))
    # hem rib
    c.poly([(CX - 120, hem - 30), (CX + 120, hem - 30), (CX + 121, hem), (CX - 121, hem)], shade(top, -0.15), OUT, 2)
    if tee:   # collar of the plain tee
        c.poly([(CX - 38, 190), (CX + 38, 190), (CX + 22, 232), (CX - 22, 232)], TEE, OUT, 2)
    # hood (down): a soft roll around the neck
    c.ell((CX - 66, 165, CX + 66, 215), shade(top, 0.04), OUT, 2)
    c.ell((CX - 40, 178, CX + 40, 216), TEE if tee else SKIN, None)
    c.line([(CX - 40, 190), (CX - 22, 226), (CX, 238)], OUT, 2)
    c.line([(CX + 40, 190), (CX + 22, 226), (CX, 238)], OUT, 2)
    if drawstrings:
        for sx in (-1, 1):
            c.line([(CX + sx * 20, 222), (CX + sx * 22, 300)], shade(top, 0.45), 4)
            c.ell((CX + sx * 20 - 4, 296, CX + sx * 20 + 4, 308), shade(top, 0.55), OUT, 1)
    if pocket:
        c.poly([(CX - 78, 380), (CX + 78, 380), (CX + 92, 470), (CX - 92, 470)], shade(top, -0.07), OUT, 2)
        c.line([(CX - 82, 400), (CX - 66, 462)], shade(top, -0.28), 3)
        c.line([(CX + 82, 400), (CX + 66, 462)], shade(top, -0.28), 3)
    for sx in (-1, 1):   # hands
        c.ell((CX + sx * 152 - 30, 486, CX + sx * 152 + 30, 548), SKIN, OUT, 3)
        c.ell((CX + sx * 152 + (6 if sx < 0 else -30), 492, CX + sx * 152 + (30 if sx < 0 else -6), 520), SKIN_D, None)

def face_front(c, eyes=True, mood="neutral"):
    c.ell((CX - 66, 44, CX + 66, 150), SKIN, OUT, 3)               # jaw/face
    c.ell((CX - 76, 74, CX - 56, 112), SKIN, OUT, 3)               # ears
    c.ell((CX + 56, 74, CX + 76, 112), SKIN, OUT, 3)
    c.rrect((CX - 26, 132, CX + 26, 190), 12, SKIN_D, OUT, 3)      # neck
    c.ell((CX - 66, 44, CX + 66, 150), SKIN, OUT, 3)
    # light stubble shade on jaw
    c.poly(ell_pts(CX, 100, 62, 50, 20, 160, 20) + [(CX - 48, 130)], shade(SKIN, -0.08))
    for sx in (-1, 1):
        ex = CX + sx * 26
        c.ell((ex - 14, 90, ex + 14, 110), (250, 248, 244, 255), OUT, 2)
        c.ell((ex - 7 + sx * 1, 92, ex + 7 + sx * 1, 108), hexc("#3A2418"), None)
        c.ell((ex - 3, 94, ex + 1, 99), (255, 255, 255, 255), None)
        by = 80 if mood != "deadpan" else 84
        c.line([(ex - sx * 14, by + 4 * (1 if mood == "smug" and sx < 0 else 0)), (ex + sx * 14, by - 3)], HAIR, 6)
    c.line([(CX, 104), (CX - 4, 124), (CX + 6, 126)], shade(SKIN, -0.3), 3)         # nose
    if mood == "smug":
        c.arc((CX - 22, 112, CX + 24, 148), 20, 150, hexc("#4a2a22"), 4)
    else:
        c.arc((CX - 20, 118, CX + 20, 146), 25, 155, hexc("#4a2a22"), 4)

def cap_front(c, col=CAP):
    pts = [(x, y) for x, y in ell_pts(CX, 52, 70, 64, 180, 360, 40)]
    c.poly(pts + [(CX + 70, 56), (CX - 70, 56)], col, OUT, 3)
    c.poly([(CX + 20, 0), (CX + 70, 52), (CX + 70, 56), (CX + 30, 56)], shade(col, -0.2))   # shade on one side
    c.line([(CX, -10), (CX, 56)], shade(col, -0.25), 2)                                    # seam
    c.ell((CX - 6, -14, CX + 6, -3), shade(col, 0.1), OUT, 2)                              # button
    c.poly(ell_pts(CX, 58, 74, 18, 0, 180, 30), shade(col, -0.12), OUT, 3)               # brim seen from front
    c.poly(ell_pts(CX, 60, 74, 12, 0, 180, 30), shade(col, -0.32))

def hair_sides(c):
    for sx in (-1, 1):
        c.poly([(CX + sx * 62, 62), (CX + sx * 70, 100), (CX + sx * 60, 96), (CX + sx * 56, 70)], HAIR)

def jules_front(c, mood="neutral", with_pack_straps=True, hat=True):
    legs_front(c)
    hoodie_front(c)
    if with_pack_straps:
        for sx in (-1, 1):   # backpack straps over the shoulders
            c.poly([(CX + sx * 86, 196), (CX + sx * 64, 196), (CX + sx * 60, 330), (CX + sx * 84, 330)], PACK, OUT, 2)
            c.rrect((CX + sx * 72 - 7, 262, CX + sx * 72 + 7, 280), 3, shade(PACK, 0.3), OUT, 1)
        c.line([(CX - 80, 290), (CX - 62, 290)], shade(PACK, 0.4), 3)
        c.rrect((CX - 8, 296, CX + 8, 308), 3, shade(PACK, 0.2), OUT, 1)
        c.line([(CX - 74, 300), (CX + 74, 300)], shade(PACK, 0.1), 3)  # sternum strap
    face_front(c, mood=mood)
    hair_sides(c)
    if hat:
        cap_front(c)

# ------------------------------------------------------------------ side (facing right)
def jules_side(c):
    # back leg, then front leg
    c.poly([(CX - 52, 505), (CX + 36, 505), (CX + 20, 930), (CX - 40, 930)], shade(JEANS, -0.1), OUT)
    c.poly([(CX - 38, 505), (CX + 52, 505), (CX + 54, 700), (CX + 40, 930), (CX - 26, 930)], JEANS, OUT)
    c.line([(CX + 10, 700), (CX + 38, 712)], shade(JEANS, 0.12), 3)
    for off, col in ((-12, shade(SHOE, -0.1)), (8, SHOE)):
        c.rrect((CX - 44 + off, 920, CX + 96 + off, 990), 32, col, OUT)
        c.rrect((CX - 44 + off, 964, CX + 96 + off, 994), 14, SOLE, OUT)
        c.line([(CX + 40 + off, 938), (CX + 70 + off, 948)], shade(col, 0.25), 3)
    # backpack (behind the torso)
    c.rrect((CX - 158, 210, CX - 42, 462), 38, PACK, OUT)
    c.rrect((CX - 150, 330, CX - 96, 440), 20, shade(PACK, 0.07), OUT, 2)          # front pocket (outer)
    c.line([(CX - 140, 232), (CX - 60, 232)], shade(PACK, 0.4), 3)                  # top zip line
    c.rrect((CX - 118, 236, CX - 108, 262), 4, CORAL, OUT, 2)                       # ONE coral zip pull
    c.line([(CX - 150, 420), (CX - 104, 420)], shade(PACK, 0.3), 2)
    # torso
    c.poly([(CX - 62, 200), (CX + 60, 200), (CX + 78, 300), (CX + 70, 520), (CX - 66, 520), (CX - 72, 300)], HOODIE, OUT)
    c.poly([(CX + 30, 210), (CX + 60, 200), (CX + 78, 300), (CX + 70, 520), (CX + 30, 520)], shade(HOODIE, -0.14))
    c.poly([(CX - 66, 490), (CX + 70, 490), (CX + 70, 520), (CX - 66, 520)], shade(HOODIE, -0.15), OUT, 2)
    # strap over the shoulder
    c.poly([(CX - 30, 200), (CX + 2, 200), (CX - 20, 340), (CX - 62, 340)], PACK, OUT, 2)
    # hood roll + tee collar
    c.ell((CX - 34, 168, CX + 52, 224), shade(HOODIE, 0.04), OUT, 2)
    c.ell((CX - 18, 178, CX + 34, 214), TEE, None)
    # neck
    c.rrect((CX - 20, 134, CX + 28, 190), 12, SKIN_D, OUT, 3)
    # arm hangs a little forward
    c.limb([(CX + 2, 228), (CX + 14, 365), (CX + 30, 478)], 62, HOODIE, OUT)
    c.limb([(CX + 28, 468), (CX + 31, 486)], 60, shade(HOODIE, -0.2), OUT, 2)
    c.ell((CX + 2, 486, CX + 62, 548), SKIN, OUT, 3)
    # head (profile, facing right)
    c.ell((CX - 62, 46, CX + 62, 150), SKIN, OUT, 3)
    c.poly([(CX + 56, 92), (CX + 74, 108), (CX + 70, 116), (CX + 54, 120)], SKIN, OUT, 3)                     # nose
    c.line([(CX + 38, 132), (CX + 56, 130)], hexc("#4a2a22"), 4)                               # mouth
    c.ell((CX + 24, 92, CX + 46, 110), (250, 248, 244, 255), OUT, 2)                           # eye
    c.ell((CX + 33, 94, CX + 45, 108), hexc("#3A2418"), None)
    c.line([(CX + 22, 82), (CX + 50, 80)], HAIR, 6)
    c.poly(ell_pts(CX - 36, 96, 28, 40, 0, 360, 24), HAIR)                                      # hair behind the ear
    c.ell((CX - 30, 80, CX - 4, 118), SKIN, OUT, 3)                                            # ear
    # cap, brim forward
    pts = ell_pts(CX - 2, 58, 66, 66, 180, 360, 40)
    c.poly(pts + [(CX + 64, 66), (CX - 68, 66)], CAP, OUT, 3)
    c.poly([(CX - 66, 56), (CX - 68, 60), (CX - 58, 80), (CX - 46, 66)], shade(CAP, -0.2), OUT, 2)      # back band
    c.poly([(CX + 52, 58), (CX + 122, 74), (CX + 112, 88), (CX + 40, 74)], shade(CAP, -0.1), OUT, 3)
    c.ell((CX - 8, -14, CX + 4, -3), shade(CAP, 0.1), OUT, 2)

# ------------------------------------------------------------------ back
def jules_back(c):
    legs_front(c)
    hoodie_front(c, tee=False, pocket=False, drawstrings=False)
    # backpack, big, covers the back
    c.rrect((CX - 100, 200, CX + 100, 478), 46, PACK, OUT)
    c.poly([(CX + 40, 214), (CX + 98, 240), (CX + 98, 440), (CX + 40, 470)], shade(PACK, -0.15))   # shade side
    c.arc((CX - 78, 214, CX + 78, 330), 200, 340, shade(PACK, 0.4), 4)                                 # main zip arc
    c.line([(CX - 86, 262), (CX + 86, 262)], shade(PACK, 0.3), 3)
    c.rrect((CX - 68, 322, CX + 68, 440), 30, shade(PACK, 0.07), OUT, 2)                               # big front pocket
    c.line([(CX - 58, 345), (CX + 58, 345)], shade(PACK, 0.4), 3)
    c.rrect((CX + 8, 336, CX + 20, 366), 4, CORAL, OUT, 2)                                             # ONE coral zip pull
    for sx in (-1, 1):
        c.rrect((min(CX + sx * 100, CX + sx * 76), 330, max(CX + sx * 100, CX + sx * 76), 440), 18, shade(PACK, 0.05), OUT, 2)  # side pockets
    c.arc((CX - 22, 176, CX + 22, 232), 180, 360, shade(PACK, 0.3), 6)                                  # carry handle
    for sx in (-1, 1):  # shoulder straps seen from behind
        c.poly([(CX + sx * 92, 196), (CX + sx * 68, 196), (CX + sx * 78, 262), (CX + sx * 98, 262)], PACK, OUT, 2)
    # head from behind
    c.rrect((CX - 26, 132, CX + 26, 192), 12, SKIN_D, OUT, 3)
    c.ell((CX - 66, 44, CX + 66, 150), HAIR, OUT, 3)
    for sx in (-1, 1):
        c.ell((CX + sx * 66 - 10, 78, CX + sx * 66 + 10, 114), SKIN, OUT, 3)
    c.poly([(CX - 60, 100), (CX + 60, 100), (CX + 44, 146), (CX - 44, 146)], HAIR)
    c.line([(CX - 30, 138), (CX + 30, 138)], shade(HAIR, 0.25), 3)
    pts = ell_pts(CX, 54, 70, 66, 180, 360, 40)
    c.poly(pts + [(CX + 70, 70), (CX - 70, 70)], CAP, OUT, 3)
    c.poly([(CX + 20, 0), (CX + 70, 56), (CX + 70, 70), (CX + 30, 70)], shade(CAP, -0.2))
    c.line([(CX, -10), (CX, 70)], shade(CAP, -0.25), 2)
    c.rrect((CX - 44, 70, CX + 44, 88), 6, shade(CAP, -0.1), OUT, 2)                    # adjustable strap
    c.rrect((CX - 8, 70, CX + 8, 88), 3, hexc("#8d8f94"), OUT, 1)
    c.ell((CX - 6, -14, CX + 6, -3), shade(CAP, 0.1), OUT, 2)
