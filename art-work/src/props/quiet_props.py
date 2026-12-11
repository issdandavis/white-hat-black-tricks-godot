"""Quiet-object props (punch list #10): the carved bird for the shelf and the Name Log notebook (closed + open).
usage: blender -b --python quiet_props.py"""
import sys, math, bmesh, bpy
sys.path.insert(0, "/workspace/college-hacker-game/art-work/src/props")
import importlib, plib; importlib.reload(plib)
from plib import *
from cafe_props_ring import ring_slab
TX = ROOT + "/textures/"; OUT = "quiet"
import os; os.makedirs(ROOT + "/quiet", exist_ok=True)

def ellipsoid(name, c, rx, ry, rz, m, seg=12, rings=8, rot=(0, 0, 0)):
    prof = [(0, -1)] + [(math.sin(math.pi * (i / rings)), -math.cos(math.pi * (i / rings))) for i in range(1, rings)] + [(0, 1)]
    ob = lathe(name, [(p[0], p[1]) for p in prof], m, c, seg=seg, rot=rot)
    for v in ob.data.vertices: v.co.x *= rx; v.co.y *= ry; v.co.z *= rz
    ob.data.update(); return ob

def bird(dust=False, inspect=False):
    reset(); P = []
    wood = pbr_mat("Bird_Wood", TX + "bird_wood_2k.png", TX + "bird_wood_normal.png", TX + "bird_wood_rough.png", normal_strength=1.0) if inspect else img_mat("Bird_Wood", TX + "wood_light.png", 0.55)
    SG, RG = (22, 12) if inspect else (10, 6)
    dark = hmat("Bird_Groove", "#4A3220", 0.7)
    beak = hmat("Bird_Beak", "#B58450", 0.6)
    # a deliberately faceted, hand-carved look: 10 segments, 6 rings, flat-shaded edges kept sharp
    body = ellipsoid("Body", (0, 0, 46), 22, 33, 28, wood, seg=SG, rings=RG)
    head = ellipsoid("Head", (0, -30, 68), 16, 16, 16, wood, seg=SG, rings=RG)
    P += [body, head]
    P.append(lathe("Beak", [(0, 0), (5.5, 2), (0.6, 17), (0, 18)], beak, c=(0, -43, 67), seg=12 if inspect else 6, rot=(90, 0, 0)))
    P.append(box("Tail", (0, 38, 50), (20, 32, 4.5), wood, bevel=1.2, seg=1, rot=(-18, 0, 0)))
    for sx in (-1, 1):
        P.append(box(f"WingPlate{sx}", (sx * 20, 2, 50), (5, 38, 22), wood, bevel=1.3, seg=1, rot=(8, 0, sx * -4)))
        for k in range(3):   # carved wing lines (grooves)
            P.append(box(f"Groove{sx}{k}", (sx * 22.8, 2 + k * 4 - 3, 53 - k * 1.5), (0.8, 30 - k * 5, 1.4), dark, rot=(8, 0, 0)))
        P.append(lathe(f"Eye{sx}", [(0, 0), (2.4, 0.3), (2.2, 1.0), (0, 1.1)], hmat("Bird_Eye", "#150E0A", 0.4), c=(sx * 13.2, -35, 71), seg=8, rot=(0, sx * 90, 0)))
        P.append(cyl(f"Leg{sx}", (sx * 9, -2, 8.5), 1.5, 17, hmat("Bird_Leg", "#2C1E14", 0.7), seg=6))
        P.append(box(f"Foot{sx}", (sx * 9, -5, 0.8), (7, 12, 1.6), hmat("Bird_Leg2", "#2C1E14", 0.7), bevel=0.3, seg=1))
    # dust: thin warm-grey caps on the back and tail. Hidden by default in the glb? no: both are in the glb as node 'Dust' for Gamer Grok to show more over time.
    dm = hmat("Bird_Dust", "#B8A58A", 0.95, alpha=0.42)
    dustb = ellipsoid("Dust_Back", (0, 3, 50.5), 25, 30, 12, dm, seg=10, rings=4)
    dustt = box("Dust_Tail", (0, 38, 52.4), (18, 30, 0.8), dm, rot=(-18, 0, 0))
    P += [dustb, dustt]
    nm = "carved_bird_inspect" if inspect else "carved_bird"
    return export(nm, OUT, P, pivot_mm="centre" if inspect else None, extra={"slot": "shelf in Jules's room (quiet objects, same spot every scene)", "note": "about 115 mm long, 50 mm wide, 84 mm tall. Child meshes Dust_Back and Dust_Tail are a translucent dust layer: show or fade them in a little more each scene (it only moves at its story beat)."})

def notebook_closed(inspect=False):
    """A5 portrait hardcover, 148 wide x 210 tall x 14 thick, lying on its back cover; spine on the left, elastic band down the right, label on the upper cover."""
    reset(); P = []
    cover = pbr_mat("NB_Cover", TX + "nb_cover_2k.png", TX + "nb_cover_normal.png", None, 0.85, 1.2) if inspect else img_mat("NB_Cover", TX + "notebook_cover.png", 0.85)
    paper = hmat("NB_Paper", "#E9E1CB", 0.9)
    L, W, H = 148, 210, 14       # x = width, y = height of the cover (Blender +Y = top of the book)
    P.append(slab("CoverBack", rrect_pts(L, W, 3, 4), 0, 1.6, cover, bevel=0.5))
    P.append(slab("CoverFront", rrect_pts(L, W, 3, 4), H - 1.6, H, cover, bevel=0.5))
    P.append(box("Spine", (-L / 2 + 1.2, 0, H / 2), (3.0, W, H), cover, bevel=1.0, seg=2))
    if inspect:   # stepped page block: reads as a stack of sheets from the side
        n = 6
        for k in range(n):
            z0 = 1.6 + k * (H - 3.2 - 1.2) / n
            P.append(box(f"PagesStep{k}", (1.5 + (0.12 if k % 2 else 0), 0, z0 + (H - 4.4) / n / 2), (L - 8 - (0.25 if k % 2 else 0), W - 6 - (0.25 if k % 2 else 0), (H - 4.4) / n + 0.05), paper, bevel=0.1, seg=1))
    else:
        P.append(box("Pages", (1.5, 0, H / 2), (L - 8, W - 6, H - 3.2), paper, bevel=0.3, seg=1))
    P.append(box("Band", (L / 2 - 24, 0, H / 2), (13, W + 0.6, H + 0.6), hmat("NB_Band", "#6F2E2A", 0.6), bevel=0.4, seg=1))
    P.append(decal("Label", (-8, 52, H + 0.02), 70, 35, img_mat("NB_Label", TX + ("nb_label_1k.png" if inspect else "notebook_label.png"), 0.7), facing="+Z", rot=0))
    P.append(tube_path("Ribbon", [(-20, -60, H / 2 - 0.5), (-20, -W / 2 - 4, 5), (-22, -W / 2 - 24, 0.7)], 0.6, hmat("NB_Ribbon", "#C9A24A", 0.5), ring=4))
    return export("notebook_name_log_closed_inspect" if inspect else "notebook_name_log_closed", OUT, P, pivot_mm=(0, 0, 7) if inspect else None, extra={"slot": "desk / shelf (quiet objects)", "note": "A5 portrait hardcover notebook, 148 x 210 x 14 mm, lying flat, spine on the left, elastic band down the right, label that says 'names' (v2: was drawn landscape; now portrait so it matches the page art)."})

def notebook_open(inspect=False):
    """Lying open: two portrait pages side by side, 296 x 210 mm, gutter down the middle."""
    reset(); P = []
    cover = pbr_mat("NB_Cover", TX + "nb_cover_2k.png", TX + "nb_cover_normal.png", None, 0.85, 1.2) if inspect else img_mat("NB_Cover", TX + "notebook_cover.png", 0.85)
    paperm = hmat("NB_Paper", "#E9E1CB", 0.9)
    L, W = 148, 210
    P.append(slab("CoverOpen", rrect_pts(2 * L + 4, W + 4, 4, 4), 0, 1.6, cover, bevel=0.5))
    for sx, tx_ in ((-1, "nb_page_blank_2k.png" if inspect else "notebook_page_blank.png"), (1, "nb_page_name_log_1k.png" if inspect else "notebook_page_name_log.png")):
        P.append(box(f"Block{sx}", (sx * (L / 2 + 1), 0, 1.6 + 3.5), (L - 4, W - 4, 7), paperm, bevel=0.3, seg=1))
        P.append(decal(f"Page{sx}", (sx * (L / 2 + 1), 0, 1.6 + 7.02), L - 6, W - 6, img_mat(f"NB_Page{sx}", TX + tx_, 0.8), facing="+Z", rot=0))
    P.append(box("Gutter", (0, 0, 1.6 + 2.2), (3, W - 4, 4.4), hmat("NB_Gutter", "#CFC6AE", 0.9), bevel=0.4, seg=1))
    return export("notebook_name_log_open_inspect" if inspect else "notebook_name_log_open", OUT, P, pivot_mm="centre" if inspect else None, extra={"slot": "desk (open to the Name Log page)", "note": "A5 notebook lying open, 300 x 214 mm; the right page is our own Name Log art (posters/quiet_name_log_page), the left page is blank ruled paper. v2: pages are portrait and upright (v1 had them turned sideways)."})

bird(); notebook_closed(); notebook_open()
bird(inspect=True); notebook_closed(inspect=True); notebook_open(inspect=True)
