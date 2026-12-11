"""Moving Day, all eight panels: clean masters (2208x1242), 1920x1080 copies, lettered 1920x1080 panels, and the 800 px vertical strip.
Final painted art comes from the Krita stage (md_krita.py -> /workspace/cs_moving_day_work/krita/<tag>_krita.png), falling back to md_paint's PNG.
usage: python3 md_strip8.py      Anchors are normalised (0..1) on each 2208x1242 master."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import md_lettering as L
from md_lettering import INK, CREAM, GOLD, CORAL, NAVY
from md_strip import letter, frame_full, choices, save_png, P1, P8
from artlib import font

W_ = "/workspace/cs_moving_day_work"; R = f"{W_}/renders"; K = f"{W_}/krita"; PS = f"{W_}/passes"
OUT = "/workspace/college-hacker-game/art-work/cutscenes/moving_day_test"
PAPER = (250, 240, 218)
for d in ("panels", "inserts", "layers", "krita"): os.makedirs(f"{OUT}/{d}", exist_ok=True)

def art(tag):
    p = f"{K}/{tag}_krita.png"
    return Image.open(p if os.path.exists(p) else f"{R}/{tag}_painted.png").convert("RGB")

# ------------------------------------------------------------------ panel masters (clean art, no text)
def master_p3():
    """two tight inserts side by side on paper: the FREE sign, then the stamp"""
    a, b = art("p3a"), art("p3b"); M = Image.new("RGB", (2208, 1242), PAPER)
    g = 36; w = (2208 - 3 * g) // 2; h = 1242 - 2 * g
    for i, im in enumerate((a, b)):
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        y0 = (im.height - h) // 2; im = im.crop((0, y0, w, y0 + h))
        x = g + i * (w + g); M.paste(im, (x, g)); ImageDraw.Draw(M).rectangle([x, g, x + w - 1, g + h - 1], outline=INK, width=8)
    return M

def master_p6():
    """the wide jam with two real-size face insets so both expressions read in the panel itself"""
    M = art("p6").convert("RGBA")
    for tag, xy, rot in (("p6m", (40, 40), 3), ("p6j", (1640, 40), -3)):
        f = art(tag).resize((500, 500), Image.LANCZOS).convert("RGBA")
        M.alpha_composite(L.frame(f, bw=8, rot=rot), xy)
    return M.convert("RGB")

PANELS = [  # name, master builder, lettering spec
    ("panel_01_wide_arrival", lambda: art("p1"), P1),
    ("panel_02_feet_on_the_curb", lambda: art("p2"), dict(bubbles=[("Bye, dorm. Hello, apartment above a laundromat.", (0.12, 0.09), (0.215, 0.20), 320, "round")])),
    ("panel_03_the_quest_sign", master_p3, dict(bubbles=[
        ("'Free if you can get it upstairs.' That's not a sign. That's a quest.", (0.25, 0.83), (0.25, 1.02), 380, "round"),
        ("'Property of Harbor Community College.' It's older than the university. It's a relic.", (0.75, 0.83), (0.75, 1.02), 420, "round")])),
    ("panel_04_its_perfect", lambda: art("p4"), dict(bubbles=[("It's hideous.", (0.82, 0.18), (0.66, 0.50), 260, "round"), ("...It's perfect.", (0.84, 0.42), (0.66, 0.58), 260, "round")])),
    ("panel_05_mara_in_the_doorway", lambda: art("p5"), dict(bubbles=[
        ("You're the new kid above the laundromat? That couch is NOT making it up those stairs.", (0.70, 0.15), (0.585, 0.30), 420, "round"),
        ("Bet you a latte.", (0.16, 0.60), (0.12, 0.40), 240, "round"),
        ("Oh, you're on.", (0.78, 0.48), (0.62, 0.40), 230, "round")])),
    ("panel_06_couch_jam", master_p6, dict(bubbles=[("Pivot. PIVOT!", (0.33, 0.12), (0.22, 0.20), 260, "jag"), ("Why is it heavier going UP?", (0.62, 0.12), (0.76, 0.22), 300, "round")],
                                          sfx=[("THUNK!", (0.58, 0.48), -9)])),
    ("panel_07_ambrosia", lambda: art("p7"), dict(bubbles=[("Halt! Who disturbs the landing?", (0.22, 0.14), (0.40, 0.30), 300, "jag"),
                                                            ("Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all.", (0.78, 0.16), (0.58, 0.30), 380, "round")])),
    ("panel_08_landing_hold", lambda: art("p8"), P8),
]

def main():
    masters = {}
    for name, mk, spec in PANELS:
        M = mk(); masters[name] = M
        save_png(M, f"{OUT}/panels/{name}_2208x1242.png"); save_png(M.resize((1920, 1080), Image.LANCZOS), f"{OUT}/panels/{name}_1920x1080.png")
        im = letter(M, (0, 0, 1, 1), (1920, 1080), spec)
        if name == "panel_06_couch_jam":
            toad = L.toad_couch((560, 400)); toad.convert("RGB").save(f"{OUT}/inserts/insert_couch_toad.png")
            im.alpha_composite(L.frame(toad.resize((400, 286)), rot=3), (1460, 720))
            L.caption(im, "...It's stuck.", (60, 900), maxw=420, size=34, fontname="patrick"); L.caption(im, "It's not stuck. It lives here now.", (60, 980), maxw=640, size=34, fontname="patrick")
        if name == "panel_08_landing_hold": choices(im, (1920, 1080))
        save_png(im, f"{OUT}/panels/{name}_lettered_1920x1080.png")
    for t in ("p6m", "p6j"): art(t).save(f"{OUT}/inserts/insert_{'mara' if t == 'p6m' else 'jules'}_face_p6.png")
    strip(masters)

def gap(h): return Image.new("RGBA", (800, h), PAPER + (255,))

def strip(Ms):
    W = 800; B = []
    t = Image.new("RGBA", (W, 190), PAPER + (255,)); d = ImageDraw.Draw(t)
    d.text((40, 24), "MOVING DAY", font=font("bangers", 96), fill=INK)
    d.text((44, 124), "Harbor End  ·  Cafe Row  ·  golden hour into evening. Eight beats.", font=font("ui", 20), fill=(110, 90, 120))
    d.rectangle([40, 168, 200, 174], fill=CORAL); d.rectangle([200, 168, 260, 174], fill=GOLD); B.append(t)
    sx = 1.45
    # 1
    cap = gap(56); L.caption(cap, "Harbor End · Front St / Cafe Row · 5:42 PM", (40, 14), maxw=720, size=22, anchor="lt", bw=2); B.append(cap)
    p1s = dict(P1); p1s["caps"] = []; B.append(frame_full(letter(Ms["panel_01_wide_arrival"], (0, 0, 1, 1), (W, 450), p1s, sx_font=sx))); B.append(gap(90))
    # 2: closer, a little zoom toward the couch
    B.append(frame_full(letter(Ms["panel_02_feet_on_the_curb"], (0.05, 0.0, 0.95, 0.9), (W, 450), PANELS[1][2], sx_font=sx))); B.append(gap(40))
    # 3: the two inserts, full width, then a held beat of paper
    B.append(letter(Ms["panel_03_the_quest_sign"], (0, 0, 1, 1), (W, 450), dict(bubbles=[]), sx_font=sx))
    c3 = gap(230)
    L.bubble(c3, "'Free if you can get it upstairs.' That's not a sign. That's a quest.", (200, 80), (200, -10), maxw=330, size=22)
    L.bubble(c3, "'Property of Harbor Community College.' It's older than the university. It's a relic.", (600, 120), (600, -10), maxw=340, size=22)
    B.append(c3); B.append(gap(110))
    # 4: the close-up, tall crop, no gag
    B.append(frame_full(letter(Ms["panel_04_its_perfect"], (0.18, 0.0, 0.92, 1.0), (W, 750), dict(bubbles=[("It's hideous.", (0.80, 0.10), (0.70, 0.27), 230, "round"), ("...It's perfect.", (0.80, 0.80), (0.68, 0.62), 230, "round")]), sx_font=sx)))
    B.append(gap(110))
    # 5
    B.append(frame_full(letter(Ms["panel_05_mara_in_the_doorway"], (0.05, 0.0, 0.95, 1.0), (W, 560), PANELS[4][2], sx_font=sx))); B.append(gap(90))
    # 6: the jam with the face insets, then the toad beat
    B.append(frame_full(letter(Ms["panel_06_couch_jam"], (0.0, 0.0, 1.0, 1.0), (W, 450), PANELS[5][2], sx_font=sx))); B.append(gap(26))
    r = gap(330); r.alpha_composite(L.frame(L.toad_couch((420, 300)), rot=-2), (14, 0))
    L.bubble(r, "...It's stuck.", (600, 90), (480, 150), maxw=250, size=34); L.bubble(r, "It's not stuck. It lives here now.", (590, 230), (540, 200), maxw=300, size=32)
    B.append(r); B.append(gap(120))
    # 7: Theo breaks the frame (his raised cans go over the top border)
    sp7 = dict(bubbles=[("Halt! Who disturbs the landing?", (0.27, 0.42), (0.40, 0.43), 260, "jag"),
                        ("Ah. A couch. Wedged at the narrows. Many have tried. The landing takes them all.", (0.75, 0.56), (0.58, 0.47), 300, "round")])
    B.append(gap(40)); B.append(frame_break(Ms["panel_07_ambrosia"], sp7, sx)); B.append(gap(90))
    # 8: the hold + choices
    crop8 = (0.10, 0.0, 0.94, 1.0)
    sp8 = dict(P8); sp8["caps"] = []
    sp8["bubbles"] = [("Theo. 3A. I come bearing ambrosia. It's cream soda. The gods were flexible.", (0.80, 0.12), (0.70, 0.34), 330, "round"),
                      ("Take the soda, new kid. You owe me a latte.", (0.27, 0.12), (0.455, 0.40), 280, "round")]
    h8 = int(round(W * 1242 / (2208 * (crop8[2] - crop8[0]))))
    B.append(frame_full(letter(Ms["panel_08_landing_hold"], crop8, (W, h8), sp8, sx_font=sx)))
    cb = Image.new("RGBA", (W, 300), (36, 30, 58, 255)); d = ImageDraw.Draw(cb)
    L.caption(cb, "The couch is wedged on the landing like a sword in a stone.", (40, 24), maxw=700, size=24, fill=(36, 30, 58), border=GOLD, ink=CREAM)
    for i, tx in enumerate(("Keep wrestling the couch.", "Sit and meet him.")):
        y0 = 108 + i * 84
        d.rounded_rectangle([40, y0, 760, y0 + 66], radius=14, fill=CREAM, outline=GOLD, width=4)
        d.rounded_rectangle([54, y0 + 12, 96, y0 + 54], radius=9, fill=GOLD if i == 0 else CORAL, outline=INK, width=3)
        d.text((75 - d.textlength(str(i + 1), font=font("bangers", 32)) / 2, y0 + 12), str(i + 1), font=font("bangers", 32), fill=INK)
        d.text((116, y0 + 16), tx, font=font("ui", 30), fill=INK)
    B.append(cb); B.append(gap(60))
    H = sum(b.height for b in B); S = Image.new("RGBA", (W, H), PAPER + (255,)); y = 0
    for b in B: S.alpha_composite(b, (0, y)); y += b.height
    save_png(S, f"{OUT}/webtoon_strip_800w.png"); print("strip height", H)

def frame_break(M, spec, sx, W=800, extra=110):
    """panel 7: crop the master so the frame's top border cuts through Theo's raised cans, then put Theo's pixels back over the border and above it"""
    mask = np.load(f"{PS}/p7_chars_mask.npy").astype(np.float32)          # Theo (+ cans are not in it; we take a small box round the hands too)
    crop = (0.16, 0.32, 0.84, 1.0)
    Wm, Hm = M.size; box = (int(crop[0] * Wm), int(crop[1] * Hm), int(crop[2] * Wm), int(crop[3] * Hm))
    h = int(round(W * (box[3] - box[1]) / (box[2] - box[0]))); k = W / (box[2] - box[0])
    panel = frame_full(letter(M, crop, (W, h), spec, sx_font=sx))
    out = Image.new("RGBA", (W, h + extra), PAPER + (255,)); out.alpha_composite(panel, (0, extra))
    # the part of Theo above the crop top, plus a little inside, over the border
    top = max(0, box[1] - int(extra / k)); sub = M.crop((box[0], top, box[2], box[1] + int(30 / k))).resize((W, extra + 30), Image.LANCZOS).convert("RGBA")
    m = mask[top:box[1] + int(30 / k), box[0]:box[2]]
    m = ndi_dilate(m)
    mi = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((W, extra + 30), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    # thin ink outline round the cut-out so it reads as breaking the frame
    edge = mi.filter(ImageFilter.MaxFilter(7)); ink = Image.new("RGBA", (W, extra + 30), INK + (255,))
    out.paste(ink, (0, 0), edge); sub.putalpha(mi); out.alpha_composite(sub, (0, 0))
    return out

def ndi_dilate(m):
    from scipy import ndimage as ndi
    return ndi.binary_dilation(m > 0.5, iterations=6).astype(np.float32)

if __name__ == "__main__":
    main()
