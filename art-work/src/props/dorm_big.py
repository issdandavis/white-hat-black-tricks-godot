"""Dorm props, part B: the planned GPU-build parts + the Fractal case. Flat resting pose (Z up), front -Y, origin bottom centre.
Case is the exception: standing, front -Y (= +Z in Godot), open on its left side (-X), board tray on +X.
usage: blender -b --python dorm_big.py"""
import sys, math, random, bmesh, bpy
sys.path.insert(0, "/workspace/college-hacker-game/art-work/src/props")
import importlib, plib; importlib.reload(plib)
from plib import *
from cafe_props_ring import ring_slab
TX = ROOT + "/textures/"; OUT = "dorm"

def fan(prefix, c, R, hub, n, z, blade_m, hub_m, tilt=22, thick=1.4):
    P = []
    P.append(lathe(prefix + "Hub", [(0, z), (hub, z), (hub, z + 3.5), (hub * 0.8, z + 4.5), (0, z + 4.5)], hub_m, c=(c[0], c[1], 0), seg=24))
    for k in range(n):
        pts = [(hub - 1, -2.6), (hub + (R - hub) * 0.45, -6.4), (R - 1.5, -5.2), (R - 0.4, 0.2), (R - 3, 7.2), (hub + (R - hub) * 0.45, 7.6), (hub - 1, 2.8)]
        b = slab(f"{prefix}Blade{k}", pts, 0, thick, blade_m, bevel=0.2)
        b.location = Vector((c[0], c[1], z + 1.0)) * MM; b.rotation_euler = (math.radians(tilt), 0, 2 * math.pi * k / n); P.append(b)
    return P

def gpu():
    reset(); P = []
    white = hmat("GPU_White", "#CED2D5", 0.38, 0.1)
    white2 = hmat("GPU_White_Dark", "#AEB3B7", 0.45, 0.1)
    fin = hmat("GPU_Fins", "#4B4F55", 0.5, 0.8)
    well = hmat("GPU_FanWell", "#0F1012", 0.7)
    blade = hmat("GPU_Blade", "#D8DADB", 0.42)
    steel = hmat("GPU_Bracket", "#B9BDC2", 0.35, 1.0)
    black = hmat("GPU_Black", "#101113", 0.55)
    L, W, H = 303, 121, 49
    xs = lambda a: a
    # backplate (bottom), heatsink block, shroud top
    P.append(slab("Backplate", rrect_pts(L - 26, W - 6, 4, 5), 0, 2.4, white2, c=(8, 0, 0), bevel=0.5))
    P.append(box("Fins", (8, 0, 22), (L - 32, W - 14, 38), fin, bevel=0.5, seg=1))
    P.append(slab("Shroud", rrect_pts(L - 22, W - 4, 6, 6), 36, 42, white, c=(8, 0, 0), bevel=1.0))
    P.append(ring_slab("ShroudRim", rrect_pts(L - 20, W - 6, 6, 6), rrect_pts(L - 34, W - 22, 6, 6), 40, 49.0, white2, c=(8, 0, 0), bevel=0.6))
    P.append(box("PCBEdge", (8, -W / 2 + 7.5, 14), (L - 40, 3, 9), hmat("GPU_PCB", "#16181B", 0.5), bevel=0.3, seg=1))
    # three fans: wells + frame rings + blades (blades sit above the well, below the rim top)
    fx = [8 - 92, 8, 8 + 92]
    circ = lambda r, n=40: [(r * math.cos(a_), r * math.sin(a_)) for a_ in [j * 2 * math.pi / n for j in range(n)]]
    for i, x in enumerate(fx):
        P.append(cyl(f"Well{i}", (x, 0, 42.2), 43.5, 0.4, well, seg=40))
        P.append(ring_slab(f"Ring{i}", circ(44.5), circ(42.2), 41.8, 48.7, white2, c=(x, 0, 0)))
        P += fan(f"F{i}_", (x, 0), 41, 10.5, 11, 44.2, blade, white, tilt=20)
    # PCIe bracket (left end, -X), steel, with 4 port boxes
    P.append(box("Bracket", (-L / 2 + 3.2, 0, 20), (1.6, W, 40), steel, bevel=0.3, seg=1))
    P.append(box("BracketFoot", (-L / 2 + 8, W / 2 - 3, 36), (11, 3, 6), steel, bevel=0.3, seg=1))
    for i in range(4):
        pw = 15.5 if i < 3 else 14
        P.append(box(f"Port{i}", (-L / 2 + 0.2, -20 + i * 18 - 7, 14 + 0.0 + (3 if i == 3 else 0)), (3.4, pw, 8.8), black, bevel=0.5, seg=1))
    # PCIe edge fingers (front edge, -Y) and the 16-pin power plug (back edge, near the far end)
    P.append(box("Fingers", (-L / 2 + 62, -W / 2 + 0.8, 8), (89, 1.4, 4.5), hmat("GPU_Gold", "#C9A24A", 0.35, 1.0), bevel=0.2, seg=1))
    P.append(box("Power16", (L / 2 - 28, W / 2 - 3, 36), (24, 8.5, 10), black, bevel=0.8, seg=1))
    P.append(box("PowerLatch", (L / 2 - 28, W / 2 - 6.5, 41.5), (18, 2.5, 2.5), hmat("GPU_Latch", "#2A2C30", 0.5), bevel=0.4, seg=1))
    return export("gpu-msi-rtx5080", OUT, P, extra={"slot": "pc_case/gpu (gpu_build)", "size_source": "MSI spec 303 x 121 x 49 mm. White 3-fan card, generic design, no logo.", "mount_note": "fans face +Z (up) here. Installed in the case the card hangs fans-down: use the slot_gpu marker in the case glb."})

def cpu():
    reset(); P = []
    sub = hmat("CPU_Substrate", "#27483A", 0.5)
    ihs = img_mat("CPU_IHS", TX + "ihs_etch.png", 0.35, 0.9)
    ihs_edge = hmat("CPU_IHS_Edge", "#B3B6BB", 0.3, 1.0)
    P.append(box("Substrate", (0, 0, 0.65), (40, 40, 1.3), sub, bevel=0.3, seg=1))
    pts = [(-16, -17.5), (-6, -17.5), (-5, -19), (5, -19), (6, -17.5), (16, -17.5), (17.5, -16), (17.5, -6), (19, -5), (19, 5), (17.5, 6), (17.5, 16),
           (16, 17.5), (6, 17.5), (5, 19), (-5, 19), (-6, 17.5), (-16, 17.5), (-17.5, 16), (-17.5, 6), (-19, 5), (-19, -5), (-17.5, -6), (-17.5, -16)]
    P.append(slab("IHS", pts, 1.3, 5.2, ihs_edge, bevel=0.5))
    P.append(decal("IHSTop", (0, 0, 5.2 + 0.02), 28, 28, ihs, facing="+Z"))
    cap = hmat("CPU_Cap", "#8A7448", 0.4, 0.6)
    for k in range(10): P.append(box(f"Cap{k}", (-18 + k * 4, -19.0, 1.7), (2.2, 1.2, 0.9), cap, bevel=0.1, seg=1))
    return export("cpu-ryzen9-9950x", OUT, P, extra={"slot": "pc_case/cpu (gpu_build)", "size_source": "estimate: AM5 package 40 x 40 mm, ~5.2 mm tall (not on AMD's page). Bare CPU, no logo."})

def aio():
    reset(); P = []
    blk = hmat("AIO_Black", "#17181B", 0.5); grey = hmat("AIO_Grey", "#3A3D43", 0.45, 0.4); blade = hmat("AIO_Blade", "#202226", 0.5)
    L, W, H = 275, 120, 27
    P.append(box("Radiator", (0, 0, H / 2 + 25), (L, W, H), blk, bevel=2, seg=2))
    for i in range(2):
        cx = -68 + i * 136
        P.append(ring_slab(f"FanFrame{i}", rrect_pts(120, 120, 8, 5), [(58 * math.cos(a), 58 * math.sin(a)) for a in [j * 2 * math.pi / 40 for j in range(40)]], 0, 25, grey, c=(cx, 0, 0), bevel=0.8))
        P += fan(f"A{i}_", (cx, 0), 55, 20, 9, 8, blade, grey, tilt=24, thick=1.2)
        for q in (-1, 1):
            for r_ in (-1, 1): P.append(cyl(f"Scr{i}{q}{r_}", (cx + q * 52, r_ * 52, 25.2), 2.2, 0.6, hmat("AIO_Screw", "#0C0D0E", 0.6), seg=8))
    P.append(cyl("Pump", (-L / 2 - 38, 0, 40), 30, 56, blk, seg=36, bevel=2))
    P.append(cyl("PumpCap", (-L / 2 - 38, 0, 69), 26, 4, grey, seg=36))
    P.append(tube_path("TubeA", [(-L / 2, -22, 55), (-L / 2 - 14, -26, 55), (-L / 2 - 26, -18, 55)], 6.5, blk, ring=10))
    P.append(tube_path("TubeB", [(-L / 2, 22, 55), (-L / 2 - 14, 26, 55), (-L / 2 - 26, 18, 55)], 6.5, blk, ring=10))
    return export("cpu-ryzen9-9950x_aio240", OUT, P, extra={"slot": "pc_case/cpu (gpu_build), optional", "size_source": "estimate only: the item says 'with bundled 240mm AIO' but AMD's page gives no AIO size. 275 x 120 x 27 mm radiator is typical, not a measurement."})

def motherboard():
    reset(); P = []
    pcbm = hmat("MB_PCB", "#202329", 0.55)
    sink = hmat("MB_Heatsink", "#4A4F58", 0.35, 0.8)
    gold = hmat("MB_Accent", "#B79A5A", 0.4, 0.8)
    slot = hmat("MB_Slot", "#0B0C0D", 0.6)
    steel = hmat("MB_Steel", "#B9BDC2", 0.35, 1.0)
    L, W = 305, 244; T = 1.6
    P.append(slab("PCB", [(-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2)], 0, T, pcbm, bevel=0.3))
    # AM5 socket
    P.append(box("SocketFrame", (-22, 56, T + 2.4), (74, 76, 4.8), steel, bevel=1, seg=1))
    P.append(box("SocketWell", (-22, 56, T + 4.9), (46, 46, 0.4), hmat("MB_SocketWell", "#2B2216", 0.6)))
    P.append(box("SocketLever", (-22 - 38, 56 - 20, T + 5.5), (3, 36, 3), steel, bevel=0.5, seg=1))
    # VRM heatsinks: top edge and the left (I/O side) block, plus I/O shroud with gold trim
    P.append(box("VRMTop", (-30, 106, T + 16), (150, 20, 32), sink, bevel=1.2, seg=2))
    P.append(box("VRMLeft", (-92, 56, T + 18), (22, 100, 36), sink, bevel=1.2, seg=2))
    P.append(box("IOShroud", (-120, 58, T + 14), (62, 128, 28), hmat("MB_Shroud", "#1A1C20", 0.4, 0.5), bevel=1.5, seg=2))
    P.append(box("ShroudTrim", (-88.8, 58, T + 20), (1.2, 112, 2.2), gold, bevel=0.2, seg=1))
    P.append(box("VRMTrim", (-30, 96.4, T + 22), (140, 1.0, 2.0), gold, bevel=0.2, seg=1))
    # rear ports sticking out of the shroud's left edge
    pc = [("#2C7BE0", 22), ("#2C7BE0", 22), ("#16181B", 22), ("#16181B", 22), ("#CFCFCF", 18), ("#16181B", 22)]
    for i, (c_, w_) in enumerate(pc):
        P.append(box(f"Port{i}", (-L / 2 + 6, -50 + i * 24, T + 8), (11, 16, 14), hmat("MB_Port_" + c_, c_, 0.5), bevel=0.4, seg=1))
    # DIMM slots (4) standing along Y, pitch 8.5 mm; slots A2/B2 are #2 and #4 from the CPU
    for i in range(4):
        P.append(box(f"DIMM{i}", (40 + i * 8.5, 48, T + 3.5), (6.2, 138, 7), slot, bevel=0.4, seg=1))
        P.append(box(f"DIMMClip{i}", (40 + i * 8.5, 48 + 70.5, T + 4), (5, 3, 8), hmat("MB_Latch", "#26282C", 0.5), bevel=0.4, seg=1))
    # 24-pin ATX plug + 8-pin EPS
    P.append(box("ATX24", (143, 54, T + 8), (11, 56, 16), hmat("MB_White", "#D6D8DA", 0.6), bevel=0.8, seg=1))
    P.append(box("EPS", (-30, 116.5, T + 5), (28, 9, 10), hmat("MB_Black2", "#18191B", 0.6), bevel=0.8, seg=1))
    # PCIe x16 slots (3) lying along X, plus an x1; one M.2 open socket, one covered M.2, chipset sink, bottom headers
    for i, (y, ln) in enumerate(((-30, 89), (-72, 89), (-108, 60))):
        P.append(box(f"PCIe{i}", (-143 + ln / 2, y, T + 5.5), (ln, 5.4, 11), slot, bevel=0.4, seg=1))
        P.append(box(f"PCIeArm{i}", (-143 + ln / 2, y, T + 11.6), (ln + 4, 7, 1.2), hmat("MB_SlotArm", "#202228", 0.35, 0.8), bevel=0.2, seg=1))
    P.append(box("M2_open", (20, -42 + 2, T + 1.2), (22, 5, 2.4), steel, bevel=0.3, seg=1))
    P.append(cyl("M2_standoff", (20 + 70.0 + 0 - 70.0 + 0, -42, T + 2), 0.0001, 0.001, steel, seg=3))
    P.append(box("M2_plate2", (20, -86, T + 3.2), (92, 26, 4.8), sink, bevel=0.8, seg=2))
    P.append(box("M2_plate2trim", (20, -86, T + 5.7), (92, 2.4, 0.8), gold, bevel=0.2, seg=1))
    P.append(box("ChipsetSink", (100, -88, T + 5), (46, 46, 8), sink, bevel=1.0, seg=2))
    P.append(box("ChipsetTrim", (100, -88, T + 9.2), (30, 2.0, 0.6), gold, bevel=0.1, seg=1))
    for k in range(9): P.append(box(f"Header{k}", (-60 + k * 20, -W / 2 + 8, T + 4), (16, 7, 8), hmat("MB_Header", "#1C1D1F", 0.6), bevel=0.4, seg=1))
    P.append(box("PowerBtn", (128, -W / 2 + 6, T + 3), (14, 6, 6), hmat("MB_Black3", "#26272A", 0.6), bevel=0.4, seg=1))
    P.append(box("CMOS", (60, -W / 2 + 44, T + 1.6), (20, 20, 3.2), steel, bevel=1, seg=2))
    return export("mobo-asus-proart-x870e", OUT, P, extra={"slot": "pc_case/board (gpu_build)", "size_source": "ASUS ATX 305 x 244 mm. Height is NOT published: ~38 mm with heatsinks is our estimate. Generic dark board, no logo.",
                                                          "board_flat": "I/O edge at -X, CPU/top edge at +Y, face +Z"})

def ram(single=False):
    reset(); P = []
    pcbm = hmat("RAM_PCB", "#0F1012", 0.5)
    hs = hmat("RAM_Spreader", "#4A4E56", 0.38, 0.85)
    hs2 = hmat("RAM_Spreader_Top", "#383B42", 0.4, 0.8)
    gold = hmat("RAM_Gold", "#C9A24A", 0.35, 1.0)
    for n, y0 in ((("ram_1", 0),) if single else (("ram_1", -20), ("ram_2", 20))):
        L, W = 137.8, 34
        P.append(box(n + "_PCB", (0, y0, 4), (L, W, 1.2), pcbm, bevel=0.2, seg=1))
        for side, z in ((1, 6.3), (-1, 1.7)):
            pts = [(-L / 2 + 2, -W / 2 + 4), (L / 2 - 2, -W / 2 + 4), (L / 2 - 2, W / 2 - 6), (L / 2 - 8, W / 2 - 1), (-L / 2 + 8, W / 2 - 1), (-L / 2 + 2, W / 2 - 6)]
            o = slab(f"{n}_Sink{side}", pts, 0, 3.0 if side > 0 else 2.4, hs, c=(0, y0, z - 1.2 if side > 0 else z - 1.2), bevel=0.6)
            P.append(o)
        P.append(box(n + "_Top", (0, y0 + W / 2 - 2.8, 6.0 + 1.1), (L - 24, 3.4, 2.0), hs2, bevel=0.4, seg=1))
        P.append(decal(n + "_Label", (0, y0 - 2, 7.3 + 0.02 + 0.0), 70, 8, img_mat("Lbl_" + n, TX + "lbl_ram.png", 0.5), facing="+Z"))
        P.append(decal(n + "_Fingers", (0, y0 - W / 2 + 2.0, 4 + 0.62), 120, 3.2, img_mat("Fingers_" + n, TX + "gold_fingers.png", 0.35, 1.0), facing="+Z"))
    if single: return export("ram-klevv-64gb-ddr5_module", OUT, P, extra={"slot": "pc_case/ram_1 or ram_2: one stick", "size_source": "KLEVV 137.8 x 34 x 8 mm"})
    return export("ram-klevv-64gb-ddr5", OUT, P, extra={"slot": "pc_case/ram_1 + pc_case/ram_2 (gpu_build)", "size_source": "KLEVV 137.8 x 34 x 8 mm per module. Kit = 2 modules (nodes ram_1, ram_2 are 40 mm apart); the single-stick file is ram-klevv-64gb-ddr5_module.glb, which the case slots use. Charcoal heat spreaders, no logo."})

def psu():
    reset(); P = []
    body = hmat("PSU_Black", "#1A1B1E", 0.5, 0.2)
    dark = hmat("PSU_Vent", "#08090A", 0.7)
    grey = hmat("PSU_Grey", "#2B2D32", 0.5, 0.5)
    L, W, H = 180, 150, 86
    P.append(box("Body", (0, 0, (H - 0.8) / 2), (L - 1.2, W - 0.6, H - 0.8), body, bevel=3.5, seg=3))
    # fan grille on top: recessed disc + rings + spokes
    P.append(cyl("FanWell", (-8, 0, H - 0.9), 62, 0.4, dark, seg=48))
    for r_ in (14, 30, 46, 60):
        P.append(ring_slab(f"GrilleRing{r_}", [(-8 + r_ * math.cos(a), r_ * math.sin(a)) for a in [j * 2 * math.pi / 48 for j in range(48)]],
                           [(-8 + (r_ - 1.8) * math.cos(a), (r_ - 1.8) * math.sin(a)) for a in [j * 2 * math.pi / 48 for j in range(48)]], H - 1.6, H - 0.1, grey))
    for k in range(8):
        sp = box(f"Spoke{k}", (-8, 0, H - 0.9), (122, 1.8, 1.6), grey, rot=(0, 0, k * 22.5)); P.append(sp)
    # back: AC inlet + switch, +X end
    P.append(box("ACInlet", (L / 2 - 0.3, -26, H / 2 + 6), (1.2, 28, 22), dark, bevel=0.5, seg=1))
    P.append(box("ACInner", (L / 2 - 0.1, -26, H / 2 + 6), (1.0, 20, 14), hmat("PSU_Pins", "#303236", 0.5), bevel=0.2, seg=1))
    P.append(box("Switch", (L / 2 - 0.2, 30, H / 2 - 10), (1.4, 12, 18), hmat("PSU_Switch", "#0E0F10", 0.5), bevel=0.8, seg=1))
    # side connector panel on -Y: 8 modular ports
    P.append(box("PortPanel", (30, -W / 2 + 0.2, H / 2), (110, 0.8, 76), dark, bevel=0.4, seg=1))
    sp_ = [(-22, 18, 24), (-22, 3, 24), (14, 18, 20), (14, -2, 20), (40, 24, 20), (40, 5, 20), (60, 24, 20), (60, 5, 20)]
    for i, (x, z, w) in enumerate(sp_):
        P.append(box(f"Port{i}", (x + 10, -W / 2 + 0.2, H / 2 + z - 12 + 10), (w * 0.8, 1.2, 12), hmat("PSU_Port", "#26282C", 0.6), bevel=0.4, seg=1))
    # label panel on +Y
    P.append(decal("Label", (0, W / 2 - 1.18, H / 2), 100, 50, img_mat("Lbl_PSU", TX + "lbl_psu.png", 0.5), facing="+Y"))
    return export("psu-corsair-rm1000x-shift", OUT, P, extra={"slot": "pc_case/psu (gpu_build)", "size_source": "Corsair 180 x 150 x 86 mm. Generic black ATX PSU with a side connector panel, no logo."})

def case():
    reset(); P = []
    W, D, H = 240, 503, 509
    white = hmat("Case_Chalk", "#CDCFCC", 0.5, 0.1)
    whiteD = hmat("Case_ChalkShade", "#B9BCBA", 0.55, 0.1)
    walnut = img_mat("Case_Walnut", TX + "wood_walnut.png", 0.5)
    black = hmat("Case_Black", "#141517", 0.6)
    mesh = hmat("Case_Mesh", "#1B1C1E", 0.7)
    inner = hmat("Case_Inner", "#2A2C2F", 0.8)
    feet = 14
    T = 4
    # shell: right wall (+X, board tray), bottom, top frame, back panel, front frame
    P.append(box("TrayWall", (W / 2 - 1.0 - 1.5, 0, feet + (H - feet) / 2), (3.0, D, H - feet), hmat("Case_Tray", "#8A8E92", 0.7, 0.1), bevel=0.5, seg=1))
    P.append(box("TrayOuter", (W / 2 - 0.75, 0, feet + (H - feet) / 2), (1.5, D, H - feet), white, bevel=0.3, seg=1))
    P.append(box("Floor", (0, 0, feet + 2), (W, D, 4), hmat("Case_Floor", "#7B7F83", 0.7, 0.1), bevel=1.5, seg=1))
    P.append(box("RoofFrameFront", (0, -D / 2 + 20, H - 3), (W, 40, 6), white, bevel=1.5, seg=1))
    P.append(box("RoofFrameBack", (0, D / 2 - 30, H - 3), (W, 60, 6), white, bevel=1.5, seg=1))
    P.append(box("RoofRailL", (-W / 2 + 6, 0, H - 3), (12, D, 6), white, bevel=1.5, seg=1))
    P.append(box("RoofMesh", (0, 0, H - 4), (W - 24, D - 100, 2), mesh))
    P.append(box("BackPanel", (0, D / 2 - 2.5, feet + (H - feet) / 2), (W, 5, H - feet), whiteD, bevel=1.2, seg=1))
    P.append(box("BackFrameL", (-W / 2 + 6, D / 2 - 12, feet + (H - feet) / 2), (12, 24, H - feet), white, bevel=1.2, seg=1))
    # front: white frame + walnut slats
    P.append(box("FrontFrameL", (-W / 2 + 8, -D / 2 + 6, feet + (H - feet) / 2), (16, 12, H - feet), white, bevel=1.5, seg=1))
    P.append(box("FrontFrameR", (W / 2 - 8, -D / 2 + 6, feet + (H - feet) / 2), (16, 12, H - feet), white, bevel=1.5, seg=1))
    P.append(box("FrontFrameB", (0, -D / 2 + 6, feet + 20), (W, 12, 40), white, bevel=1.5, seg=1))
    n = 14; x0 = -W / 2 + 24; span = W - 48
    for i in range(n):
        P.append(box(f"Slat{i}", (x0 + span * (i + 0.5) / n, -D / 2 + 6, feet + 40 + (H - feet - 46) / 2), (span / n * 0.58, 14, H - feet - 52), walnut, bevel=1.0, seg=1))
    # inside: PSU shroud (white) at the bottom rear, rear fan, I/O cutouts, PCIe slot covers
    P.append(box("PSUShroud", (0, D / 2 - 160, feet + 4 + 50), (W - 14, 300, 100), hmat("Case_Shroud", "#A9ADB0", 0.55, 0.1), bevel=1.5, seg=1))
    P.append(box("PSUShroudTop", (0, D / 2 - 160, feet + 4 + 100.5), (W - 18, 292, 1.0), inner))
    P.append(ring_slab("RearFanRing", rrect_pts(140, 140, 12, 5), [(63 * math.cos(a), 63 * math.sin(a)) for a in [j * 2 * math.pi / 36 for j in range(36)]], 0, 4, black,
                       c=(0, 0, 0), bevel=0.5))
    rf = P[-1]; rf.rotation_euler = (math.radians(90), 0, 0); rf.location = Vector((0, D / 2 - 6, 394)) * MM
    for i in range(7):
        P.append(box(f"SlotCover{i}", (0 - W / 2 + 0.0 + 0, D / 2 - 6, feet + 230 + 0), (0.01, 0.01, 0.01), black))
    for i in range(7):
        P.append(box(f"PCIeBlank{i}", (-W / 2 + 6.0, D / 2 - 4.5 - 0, feet + 115 + i * 20.3 + 10), (10, 3, 17), black, bevel=0.5, seg=1))
    P.append(box("IOOpening", (W / 2 - 55 - 2, D / 2 - 4.5, H - 130), (70, 3, 170), inner))
    # feet
    for sx in (-1, 1):
        for sy in (-1, 1): P.append(cyl(f"Foot{sx}{sy}", (sx * (W / 2 - 30), sy * (D / 2 - 40), feet / 2), 14, feet, black, seg=16, bevel=1.5))
    # power button on the top front edge
    P.append(cyl("PowerBtn", (0, -D / 2 + 20, H - 1.0), 9, 2.0, black, seg=20, bevel=0.6))
    # ---- slot markers (empties). Blender case coordinates: x width (+X = board tray side), y depth (front = -Y), z up.
    import mathutils as mu
    def R(c1, c2, c3): return mu.Matrix(((c1[0], c2[0], c3[0]), (c1[1], c2[1], c3[1]), (c1[2], c2[2], c3[2])))
    BX = 110.0                        # board back face; its PCB face is at BX-1.6 (8 mm off the tray, inner tray face at +118)
    y0 = (D / 2 - 14) - 152.5         # board centre along y: board-local bx -> y_case = y0 - bx   (I/O edge 14 mm off the back wall)
    zc = 328.0                        # board centre height: board-local by -> z_case = zc + by
    Rb = R((0, -1, 0), (0, 0, 1), (-1, 0, 0))   # board-flat x -> front (-Y), y -> up, z (face) -> -X (toward the open side)
    FACE = BX - 1.6
    slots = {}
    def board_pt(bx, by, bz): return mu.Vector((BX - bz, y0 - bx, zc + by))
    def mk(name, anchor, target, Rm):
        """place so that model point `anchor` lands on case point `target`; marker = part origin (bottom centre of the glb)."""
        loc = target - Rm @ mu.Vector(anchor)
        e = bpy.data.objects.new("slot_" + name, None); e.empty_display_type = "ARROWS"; e.empty_display_size = 0.02
        bpy.context.scene.collection.objects.link(e); e.matrix_world = mu.Matrix.Translation(loc * MM) @ Rm.to_4x4()
        slots[name] = {"origin_mm_blender": [round(v, 2) for v in loc]}
        return e
    mk("board", (0, 0, 0), mu.Vector((BX, y0, zc)), Rb)
    mk("cpu", (0, 0, 0), board_pt(-22, 56, 4.8), Rb)
    Rr = R((0, 0, 1), (-1, 0, 0), (0, -1, 0))   # RAM: length -> up, finger edge (-y) -> toward the board (+X), thickness -> -Y
    for nm, ym, bxs in (("ram_1", -20, 40 + 8.5), ("ram_2", 20, 40 + 8.5 * 3)):
        mk(nm, (0, -17, 4.0), mu.Vector((FACE - 5.0, y0 - bxs, zc + 48)), Rr)
    Rg = R((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # GPU: bracket end (-x) -> rear (+Y), fingers (-y) -> +X, fans (+z) -> down
    mk("gpu", (-89.5, -60.5, 8.0), mu.Vector((FACE - 5.5, y0 - (-143 + 44.5), zc - 30)), Rg)
    mk("m2_1", (0, 0, 0), board_pt(56, -42, 1.6 + 0.6), Rb)
    mk("m2_2", (0, 0, 0), board_pt(56, -86, 1.6 + 0.6), Rb)
    Rp = R((0, 1, 0), (1, 0, 0), (0, 0, -1))    # PSU: AC end -> rear, connector side (-y) -> open side (-X), fan face down
    mk("psu", (0, 0, 43.0), mu.Vector((0, D / 2 - 5 - 90 - 2, feet + 4 + 43 + 0.5)), Rp)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    info = export("case-fractal-north-xl", OUT, meshes, extra={"slot": "floor (gpu_build tower)", "size_source": "Fractal 503 x 240 x 509 mm (L x W x H). Chalk White + walnut front, as on the maker's page (colour NOT a confirmed purchase). Left side open. Blender x=240 width, y=503 depth.",
                                                              "markers": "empties slot_board, slot_cpu, slot_ram_1, slot_ram_2, slot_gpu, slot_m2_1, slot_m2_2, slot_psu (child nodes of the glb root)"})
    return info

def case_side_panel():
    reset(); P = []
    W, D, H = 240, 503, 509
    P.append(box("PanelFrame", (0, 0, 255), (4, 470, 470), hmat("Panel_Frame", "#E7E8E6", 0.5, 0.1), bevel=1))
    P.append(box("PanelMesh", (0, 0, 255), (2.4, 440, 440), hmat("Panel_Mesh", "#2A2C2F", 0.7, 0.0, alpha=0.32)))
    return export("case-fractal-north-xl_side_panel", OUT, P, extra={"note": "optional mesh left side panel, 4 mm thick; hang it at x = -118 mm on the case, or leave it off for the open-side look"})

gpu(); cpu(); aio(); motherboard(); ram(); ram(True); psu(); case(); case_side_panel()
