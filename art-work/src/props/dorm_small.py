"""Dorm props, part A: small owned/ordered parts + shipping boxes + price tag. Sizes in mm, from /workspace/dorm-sim-assets/HANDOFF.md.
usage: blender -b --python dorm_small.py   Flat resting pose (Z up), front = -Y, origin bottom centre. No photos used as textures."""
import sys, math, random, bmesh, bpy
sys.path.insert(0, "/workspace/college-hacker-game/art-work/src/props")
import importlib, plib; importlib.reload(plib)
from plib import *
TX = ROOT + "/textures/"; OUT = "dorm"
from cafe_props_ring import ring_slab

def pcb(name, L, W, T, m, notch=None):
    ob = box(name, (0, 0, T / 2), (L, W, T), m, bevel=0.25, seg=1); return ob

def crucial():
    reset(); P = []
    green = hmat("PCB_Green", "#1E5B36", 0.45)
    chip = hmat("Chip_Black", "#17181A", 0.4, 0.0, spec=0.6)
    chipz = 0.95; T = 1.0; z0 = chipz
    P.append(box("PCB", (0, 0, z0 + T / 2), (67.6, 30, T), green, bevel=0.2, seg=1))
    P.append(decal("Fingers", (-3.0, -13.2, z0 + T + 0.01), 58, 3.6, img_mat("Gold_Fingers", TX + "gold_fingers.png", 0.35, 1.0), facing="+Z"))
    P.append(decal("FingersBack", (-3.0, -13.2, z0 - 0.01), 58, 3.6, img_mat("Gold_Fingers2", TX + "gold_fingers.png", 0.35, 1.0), facing="-Z"))
    for side, zc in ((1, z0 + T + chipz / 2), (-1, z0 - chipz / 2)):
        for i in range(4):
            P.append(box(f"Chip{side}{i}", (-23 + i * 14.4 + (3 if side < 0 else 0), 3.8, zc), (11.2, 9.6, chipz), chip, bevel=0.2, seg=1))
    P.append(decal("Label", (-3.0, 7.8, z0 + T + chipz + 0.02), 48, 13.5, img_mat("Label_SODIMM", TX + "lbl_sodimm.png", 0.5), facing="+Z"))
    for sx in (-1, 1): P.append(cyl(f"Ear{sx}", (sx * 32.4, 0, z0 + T / 2), 0.9, T + 0.1, hmat("Gold_Pad", "#C8A04A", 0.4, 1.0), seg=10))
    return export("crucial-ddr4-16gb", OUT, P, extra={"slot": "desk -> pc_case/ram_1 (hp_pavilion)", "size_source": "estimate: JEDEC DDR4 SODIMM 67.6 x 30 mm, thickness ~3 mm (not a Crucial measurement)"})

def sandisk():
    reset(); P = []
    body = hmat("SSD_Slate", "#3B4655", 0.55, 0.15)
    top = hmat("SSD_Top", "#465263", 0.5, 0.1)
    rub = hmat("SSD_Bumper", "#232830", 0.85)
    red = hmat("SSD_Loop_Red", "#C23A33", 0.75)
    L, W, H = 96.9, 46.9, 9.91
    P.append(slab("Body", rrect_pts(L, W, 9, 7), 0, H, body, bevel=2.2))
    P.append(slab("TopPlate", rrect_pts(L - 7, W - 7, 6, 7), H - 0.3, H + 0.001, top))
    P.append(slab("Bumper", rrect_pts(L + 0.2, W + 0.2, 9, 7), H * 0.28, H * 0.62, rub, bevel=0.6))
    # lanyard loop at the +X end, flat
    P.append(ring_slab("Loop", rrect_pts(15, 11, 4.5, 5), rrect_pts(8.6, 5.2, 2.2, 5), 2.8, 6.6, red, c=(L / 2 - 5.2, 0, 0)))
    P.append(box("Port", (-L / 2 + 0.2, 0, H / 2), (1.2, 10.5, 3.6), hmat("Port_Dark", "#08090A", 0.8)))
    return export("sandisk-portable-ssd-2tb", OUT, P, extra={"slot": "shelf", "size_source": "SanDisk 96.9 x 46.9 x 9.91 mm for the body; the lanyard loop adds 2.7 mm, so the whole glb is 99.6 mm long"})

def ruggard():
    reset(); P = []
    shell = hmat("Case_EVA", "#2E3238", 0.9)
    lid = hmat("Case_Lid", "#383D45", 0.85)
    zip_ = hmat("Case_Zipper", "#D9B84C", 0.6)
    pull = hmat("Case_Pull", "#111214", 0.6)
    L, W, H = 120, 78, 40
    P.append(slab("Lower", rrect_pts(L, W, 12, 7), 0, 16, shell, bevel=2.5))
    P.append(slab("Lid", rrect_pts(L, W, 12, 7), 17.5, H, lid, bevel=3.5))
    P.append(ring_slab("ZipTape", rrect_pts(L + 0.2, W + 0.2, 12, 7), rrect_pts(L - 5, W - 5, 10, 7), 14.5, 18.5, zip_))
    P.append(slab("LidPanel", rrect_pts(L - 20, W - 20, 8, 7), H - 0.2, H + 0.5, hmat("Case_Panel", "#242830", 0.95), bevel=0.3))
    P.append(box("PullTab", (L / 2 - 5, 0, 18), (14, 5, 4.5), pull, bevel=1.2))
    P.append(ring_slab("Loop", rrect_pts(20, 12, 5, 5), rrect_pts(12, 5, 2.4, 5), 22, 26.5, pull, c=(-L / 2 - 6, -W / 2 + 14, 0)))
    P.append(decal("Tag", (0, 0, H + 0.55), 44, 11, img_mat("Case_Tag", TX + "lbl_case_tag.png", 0.6), facing="+Z"))
    return export("ruggard-case", OUT, P, extra={"slot": "shelf (next to the SanDisk)", "size_source": "NOT PUBLISHED. Generic rugged zip case: body 120 x 78 x 40 mm is our estimate (138 mm long with the carry loop). Model TBD (HCY-SSD1/SSD2/PVB), no candidate picked."})

def ifixit_kit():
    reset(); P = []
    tray = hmat("Kit_Tray", "#18191B", 0.6)
    foam = hmat("Kit_Foam", "#0B0B0C", 0.98)
    blue = hmat("Kit_Blue", "#1F8AE0", 0.45)
    blk = hmat("Kit_Black", "#222427", 0.5)
    steel = hmat("Kit_Steel", "#B8BCC2", 0.3, 1.0)
    S = 175
    P.append(slab("TrayShell", rrect_pts(S, S, 6, 5), 0, 22, tray, bevel=1.5))
    P.append(slab("Foam", rrect_pts(S - 10, S - 10, 3, 4), 21.5, 22.3, foam))
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(cyl(f"Screw{sx}{sy}", (sx * (S / 2 - 3.2), sy * (S / 2 - 3.2), 22.4), 1.6, 0.8, steel, seg=10))
    zt = 22.3
    # driver handle (blue cap + black grip), lying along Y at left
    P.append(cyl("DriverGrip", (-48, 8, zt + 6), 6, 108, blk, axis="Y", seg=18)); P.append(cyl("DriverCap", (-48, 66, zt + 6), 7.5, 10, blue, axis="Y", seg=18))
    P.append(cyl("DriverShaft", (-48, -52, zt + 4), 1.6, 28, steel, axis="Y", seg=8))
    # tall plastic spudger (black stick) and tweezers
    P.append(box("Spudger", (-30, 0, zt + 2.5), (3.4, 128, 4), blk, bevel=0.8, seg=2))
    P.append(box("Tweezer", (-66, -10, zt + 2), (5, 108, 3.2), hmat("Kit_Tweezer", "#202022", 0.4, 0.8), bevel=0.8, seg=1))
    # blue triangular pick (guitar pick shape) x3 sizes
    tri = [(-14, 14), (14, 14), (0, -18)]
    P.append(slab("Pick", [(-16, 13), (16, 13), (6, -17), (-6, -17)], zt, zt + 2.2, blue, c=(-8, 38, 0), bevel=0.6))
    # suction cup + blue handle clip
    P.append(lathe("Suction", [(0, zt), (20, zt), (22, zt + 1.5), (21, zt + 4), (8, zt + 7), (0, zt + 7)], blk, c=(26, 36, 0), seg=28))
    P.append(box("SuctionClip", (26, 36, zt + 9), (20, 24, 10), blue, bevel=2, seg=2))
    # opener (grey blade + black handle), lying long at right
    P.append(box("OpenerBlade", (62, 34, zt + 1), (30, 54, 1.8), hmat("Kit_Blade", "#9EA3AB", 0.3, 0.9), bevel=0.4, seg=1))
    P.append(box("OpenerHandle", (62, -26, zt + 8), (26, 100, 14), blk, bevel=3, seg=3))
    # blue flat spudger and 20 bits in two grids
    P.append(box("BlueSpudger", (-68, 52, zt + 1.6), (13, 62, 3.2), blue, bevel=1, seg=2))
    for r in range(3):
        for c in range(5):
            P.append(cyl(f"Bit{r}{c}", (-8 + c * 9.0 - 4, -42 - r * 11, zt + 3), 2.4, 6, hmat("Kit_Bit", "#2C2E31", 0.4, 0.8), seg=6))
    return export("ifixit-essential-toolkit", OUT, P, extra={"slot": "floor box -> toolbox", "size_source": "NOT PUBLISHED on the product page. 175 x 175 mm tray, 22 mm deep (tools stand to 37 mm) is our estimate. Tools modelled generic, no logo."})

def strap():
    reset(); P = []
    blue = hmat("Strap_Blue", "#2B8FE6", 0.8)
    bluec = hmat("Strap_Cord", "#2584D6", 0.55)
    snap = hmat("Strap_Snap", "#C9CDD2", 0.3, 1.0)
    # elastic band lying as a flat oval ring, 14 mm wide
    ring_o = [(45 * math.cos(a), 24 * math.sin(a)) for a in [i * 2 * math.pi / 40 for i in range(40)]]
    ring_i = [(41.2 * math.cos(a), 20.4 * math.sin(a)) for a in [i * 2 * math.pi / 40 for i in range(40)]]
    P.append(ring_slab("Band", ring_o, ring_i, 0, 14, blue, c=(0, 0, 0), bevel=0.4))
    P.append(box("SnapBlock", (45, 0, 7), (13, 22, 12), blue, bevel=2.5, seg=3))
    P.append(cyl("SnapStud", (45, 0, 14), 4.2, 3, snap, seg=14))
    # coiled cord: helix, 10 turns, laid along +X away from the band
    pts = []
    for i in range(200):
        t = i / 199; a = t * 2 * math.pi * 14
        pts.append((52 + t * 130 + 0, 7 * math.cos(a) + 2, 5 + 4 + 5.2 * math.sin(a)))
    P.append(tube_path("Coil", pts, 0.9, bluec, ring=5))
    P.append(tube_path("Lead", [(48, 8, 12), (62, 24, 9), (90, 40, 6), (120, 46, 4.2)], 0.9, bluec, ring=5))
    P.append(cyl("CordPlug", (182, 2, 9), 3.4, 14, bluec, axis="X", seg=10))
    # croc clip at the end of the lead
    cl = hmat("Strap_Clip", "#B9BDC2", 0.3, 1.0)
    P.append(box("ClipA", (136, 47, 4.2), (24, 6, 3.4), cl, bevel=0.6, seg=1)); P.append(box("ClipB", (136, 47, 7.8), (24, 6, 3.4), cl, bevel=0.6, seg=1, rot=(0, -4, 0)))
    P.append(box("ClipGrip", (124, 47, 5.8), (14, 7, 7.5), bluec, bevel=1.4, seg=2))
    return export("ifixit-antistatic-strap", OUT, P, extra={"slot": "floor box -> toolbox", "size_source": "NOT PUBLISHED. ~234 x 74 x 16 mm laid out (band + coiled cord + clip) is our estimate."})

def m2(name, pcb_col, label_png, label_col, slot, src):
    reset(); P = []
    pc = hmat("PCB_" + name, pcb_col, 0.4)
    P.append(box("PCB", (0, 0, 1.0 + 0.4), (80, 22, 0.8), pc, bevel=0.15, seg=1))
    P.append(box("NAND", (4, 0, 1.3 + 0.75), (66, 19, 1.5), hmat("Label_Under_" + name, label_col, 0.5), bevel=0.3, seg=1))
    P.append(decal("Label", (4, 0, 1.3 + 1.5 + 0.02), 66, 19, img_mat("Lbl_" + name, TX + label_png, 0.45), facing="+Z"))
    P.append(decal("Fingers", (-37.8, -0.0, 1.4 + 0.01), 20, 3.2, img_mat("Fingers_" + name, TX + "gold_fingers.png", 0.35, 1.0), facing="+Z", rot=90))
    P.append(box("UnderChip", (-6, 0, 0.5), (14, 9, 0.9), hmat("Chip_B_" + name, "#17181A", 0.4), bevel=0.2, seg=1))
    P.append(cyl("MountNotch", (38.6, 0, 1.4), 1.2, 0.9, hmat("Notch_" + name, "#0E0F10", 0.8), seg=10))
    return export(name, OUT, P, extra={"slot": slot, "size_source": src})

def ship_box(name, L, W, H, label_png, ln, slot):
    reset(); P = []
    kraft = hmat("Cardboard", "#B58A5D", 0.92)
    tape = hmat("Packing_Tape", "#D2B27E", 0.5)
    dark = hmat("Seam_Dark", "#8F6B45", 0.95)
    P.append(box("Box", (0, 0, H / 2), (L, W, H), kraft, bevel=1.4, seg=2))
    P.append(box("Seam", (0, 0, H + 0.02), (L - 2, 0.8, 0.12), dark))
    P.append(box("Tape", (0, 0, H + 0.1), (L - 1.6, 48, 0.25), tape))
    P.append(box("TapeSide1", (L / 2 + 0.05, 0, H - 22), (0.25, 48, 44), tape)); P.append(box("TapeSide2", (-L / 2 - 0.05, 0, H - 22), (0.25, 48, 44), tape))
    lw = min(L * 0.5, 120); P.append(decal("Label", (L * 0.18, -W * 0.28, H + 0.3), lw, lw / 2, img_mat("Label_" + name, TX + label_png, 0.6), facing="+Z"))
    P.append(box("FlapEdge", (0, -W / 2 + 4, H + 0.03), (L - 2, 0.7, 0.1), dark))
    return export(name, OUT, P, extra={"slot": slot, "size_source": "typical mailer-box size, our estimate", "label": ln})

def price_tag():
    reset(); P = []
    coral = hmat("Tag_Coral", "#FF3D6B", 0.5)
    pts = [(-30, -45), (30, -45), (30, 25), (14, 45), (-14, 45), (-30, 25)]
    P.append(slab("Tag", pts, 0, 1.6, coral, bevel=0.4))
    P.append(cyl("Eyelet", (0, 36, 1.0), 6.5, 2.0, hmat("Tag_Eyelet", "#F2C94C", 0.4, 1.0), seg=16))
    P.append(tube_path("String", [(0, 40, 1.6), (0, 55, 2), (4, 75, 3), (0, 95, 3)], 0.7, hmat("Tag_String", "#E9DCC0", 0.9), ring=5))
    return export("planned_price_tag", OUT, P, extra={"slot": "hangs from the planned outline", "note": "blank coral tag, 60 x 90 mm; Gamer Grok draws price_usd + the word 'planned' (Label3D or a texture) on the front"})

crucial(); sandisk(); ruggard(); ifixit_kit(); strap()
m2("kingston-nv3-2tb", "#2B5A7C", "lbl_nvme_a.png", "#D8DEE6", "floor box -> pc_case/m2_1 (hp_pavilion)", "Kingston: M.2 2280, 80 x 22 x 2.3 mm")
m2("ssd-samsung-990pro-2tb", "#101012", "lbl_nvme_b.png", "#16171A", "pc_case/m2_1 (gpu_build)", "Samsung: 80 x 22 x 2.3 mm")
ship_box("box_ifixit_M00IL8P50", 250, 190, 95, "box_label_ifixit.png", "iFixit · M00IL8P50", "floor (ordered: toolkit + strap share it)")
ship_box("box_sonnet_GNZEZ75PF", 180, 125, 55, "box_label_sonnet.png", "Sonnet · GNZEZ75PF", "floor (ordered: Kingston NV3)")
price_tag()
