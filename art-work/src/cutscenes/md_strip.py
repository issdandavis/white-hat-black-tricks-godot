"""Moving-day test: lettered 16:9 panels (1920x1080), per-panel 2208x1242 clean art, and the 800 px vertical webtoon strip.
usage: python3 md_strip.py   (needs the painted panels from md_paint.py in /workspace/cs_moving_day_work/renders)
Anchors are normalised (0..1) positions on the 2208x1242 master art, so every crop/size lands in the right place."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import md_lettering as L
from md_lettering import INK, CREAM, GOLD, CORAL, NAVY
from artlib import font

R = "/workspace/cs_moving_day_work/renders"; PS = "/workspace/cs_moving_day_work/passes"
OUT = "/workspace/college-hacker-game/art-work/cutscenes/moving_day_test"
os.makedirs(OUT + "/panels", exist_ok=True); os.makedirs(OUT + "/layers", exist_ok=True); os.makedirs(OUT + "/inserts", exist_ok=True)
def load(n): return Image.open(f"{R}/{n}_painted.png").convert("RGB")

# ------------------------------------------------------------------ dialogue / anchors (normalised on the master art)
P1 = dict(
    bubbles=[("Cafe Row! Community coll— sorry. 'Harbor State UNIVERSITY.'", (0.20, 0.20), (0.335, 0.60), 330)],
    caps=[("Harbor End · Front St / Cafe Row · 5:42 PM", (0.02, 0.03), 760)])
P6 = dict(
    bubbles=[("Pivot. PIVOT!", (0.17, 0.17), (0.31, 0.37), 260, "jag"), ("Why is it heavier going UP?", (0.60, 0.13), (0.47, 0.30), 300, "round")],
    sfx=[("THUNK!", (0.68, 0.55), -9)],
    caps=[])
P8 = dict(
    bubbles=[("Theo. 3A. I come bearing ambrosia. It's cream soda. The gods were flexible.", (0.83, 0.17), (0.70, 0.34), 360, "round"),
             ("Take the soda, new kid. You owe me a latte.", (0.28, 0.17), (0.455, 0.40), 300, "round")],
    caps=[("The couch is wedged on the landing like a sword in a stone.", (0.02, 0.92))])

def to_px(a, crop, size):
    """normalised master coords -> output pixel coords for a crop box (normalised) and an output size"""
    cx0, cy0, cx1, cy1 = crop
    return ((a[0] - cx0) / (cx1 - cx0) * size[0], (a[1] - cy0) / (cy1 - cy0) * size[1])

def letter(img, crop, size, spec, scale=1.0, sx_font=1.0):
    """crop the master and letter it. returns RGBA"""
    W, H = img.size
    box = (int(crop[0] * W), int(crop[1] * H), int(crop[2] * W), int(crop[3] * H))
    im = img.crop(box).resize(size, Image.LANCZOS).convert("RGBA")
    k = size[0] / 1920.0 * sx_font
    for b in spec.get("bubbles", []):
        text, c, t, mw = b[0], b[1], b[2], b[3]; shape = b[4] if len(b) > 4 else "round"
        cx, cy = to_px(c, crop, size); tx, ty = to_px(t, crop, size)
        if -0.05 * size[0] < cx < 1.05 * size[0]:
            L.bubble(im, text, (cx, cy), (tx, ty), maxw=mw * k * 1.0, size=max(18, int(34 * k)), shape=shape, shout=(shape == "jag"), bw=max(3, int(4.5 * k)), tail_w=max(12, 24 * k))
    for s in spec.get("sfx", []):
        cx, cy = to_px(s[1], crop, size); L.sfx(im, s[0], (cx, cy), size=int(96 * k), rot=s[2], stroke=max(4, int(8 * k)))
    for c in spec.get("caps", []):
        x, y = to_px(c[1], crop, size); L.caption(im, c[0], (x, y), maxw=int((c[2] if len(c) > 2 else 520) * k), size=max(16, int(26 * k)), anchor="lb" if c[1][1] > 0.6 else "lt", bw=max(2, int(3 * k)))
    return im

def save_png(im, path): im.convert("RGB").save(path, optimize=True); print("WROTE", path, im.size)

def main():
    p1, p6, p8 = load("p1"), load("p6"), load("p8"); bg = load("bg")
    # ---- clean art (no text): master 2208x1242 + 1920x1080 copy
    for name, im in (("panel_01_wide_arrival", p1), ("panel_06_couch_jam", p6), ("panel_08_landing_hold", p8)):
        save_png(im, f"{OUT}/panels/{name}_2208x1242.png"); save_png(im.resize((1920, 1080), Image.LANCZOS), f"{OUT}/panels/{name}_1920x1080.png")
    save_png(bg, f"{OUT}/bg_cafe_row_golden_hour_2208x1242.png"); save_png(bg.resize((1920, 1080), Image.LANCZOS), f"{OUT}/bg_cafe_row_golden_hour_1920x1080.png")
    # ---- inserts
    chibi = L.chibi_insert(f"{R}/p6face_painted.png", f"{PS}/p6face_chars_mask.npy", size=(520, 520), crop=(0.20, 0.0, 0.80, 1.0))
    toad = L.toad_couch((560, 400))
    chibi.convert("RGB").save(f"{OUT}/inserts/insert_chibi_jules_shock.png"); toad.convert("RGB").save(f"{OUT}/inserts/insert_couch_toad.png")
    # ---- lettered landscape panels (1920x1080); panel 6 carries both comedy inserts, panel 8 carries the choice buttons
    full = (0, 0, 1, 1); sz = (1920, 1080)
    a = letter(p1, full, sz, P1); save_png(a, f"{OUT}/panels/panel_01_wide_arrival_lettered_1920x1080.png")
    b = letter(p6, full, sz, P6)
    tf = L.frame(toad.resize((420, 300)), rot=3); b.alpha_composite(tf, (1450, 20))
    cf = L.frame(chibi.resize((400, 400)), rot=-4); b.alpha_composite(cf, (1450, 640))
    L.caption(b, "...It's stuck.", (60, 880), maxw=420, size=34, fontname="patrick"); L.caption(b, "It's not stuck. It lives here now.", (60, 960), maxw=640, size=34, fontname="patrick")
    save_png(b, f"{OUT}/panels/panel_06_couch_jam_lettered_1920x1080.png")
    c = letter(p8, full, sz, P8)
    choices(c, sz); save_png(c, f"{OUT}/panels/panel_08_landing_hold_lettered_1920x1080.png")
    strip(p1, p6, p8, chibi, toad)

def choices(im, sz):
    d = ImageDraw.Draw(im, "RGBA"); f = font("ui", 36)
    for i, t in enumerate(("Keep wrestling the couch.", "Sit and meet him.")):
        x0 = sz[0] - 700; y0 = sz[1] - 230 + i * 100
        d.rounded_rectangle([x0 + 8, y0 + 10, x0 + 640 + 8, y0 + 78 + 10], radius=16, fill=(20, 12, 30, 120))
        d.rounded_rectangle([x0, y0, x0 + 640, y0 + 78], radius=16, fill=CREAM, outline=INK, width=4)
        d.rounded_rectangle([x0 + 14, y0 + 16, x0 + 62, y0 + 62], radius=10, fill=GOLD if i == 0 else CORAL, outline=INK, width=3)
        d.text((x0 + 38 - d.textlength(str(i + 1), font=font("bangers", 36)) / 2, y0 + 16), str(i + 1), font=font("bangers", 36), fill=INK)
        d.text((x0 + 84, y0 + 20), t, font=f, fill=INK)

def strip(p1, p6, p8, chibi, toad):
    W = 800; blocks = []
    PAPER = (250, 240, 218)
    gap = lambda h: Image.new("RGBA", (W, h), PAPER + (255,))
    # --- title card
    t = Image.new("RGBA", (W, 190), PAPER + (255,)); d = ImageDraw.Draw(t)
    d.text((40, 24), "MOVING DAY", font=font("bangers", 96), fill=INK, stroke_width=0)
    d.text((44, 124), "Harbor End  ·  Cafe Row  ·  golden hour. Scroll down, one beat at a time.", font=font("ui", 20), fill=(110, 90, 120))
    d.rectangle([40, 168, 40 + 160, 174], fill=CORAL); d.rectangle([200, 168, 200 + 60, 174], fill=GOLD)
    blocks.append(t)
    # --- panel 1: the wide arrival (full width, 16:9 + a little extra height so the bus call has room)
    cap = Image.new("RGBA", (W, 56), PAPER + (255,)); L.caption(cap, "Harbor End · Front St / Cafe Row · 5:42 PM", (40, 14), maxw=720, size=22, anchor="lt", bw=2); blocks.append(cap)
    p1s = dict(P1); p1s["caps"] = []
    a = letter(p1, (0, 0, 1, 1), (W, 450), p1s, sx_font=1.45); blocks.append(frame_full(a))
    blocks.append(gap(120))
    # --- panel 6 main: couch jam (crop to 800x640), bubbles, SFX, the chibi insert breaking the frame
    crop6 = (0.12, 0.0, 0.88, 1.0)
    sp = dict(P6); sp["bubbles"] = [("Pivot. PIVOT!", (0.20, 0.10), (0.31, 0.37), 250, "jag"), ("Why is it heavier going UP?", (0.62, 0.10), (0.47, 0.28), 280, "round")]
    m = letter(p6, crop6, (W, 700), sp, sx_font=1.45)
    cf = L.frame(chibi.resize((260, 260)), rot=-5, bw=5); m.alpha_composite(cf, (W - 255, 700 - 255))
    blocks.append(frame_full(m)); blocks.append(gap(26))
    # --- the toad beat: small panel + the punchline caption (a comedy punchline sits BELOW the setup so you can't skip ahead)
    r = Image.new("RGBA", (W, 330), PAPER + (255,)); r.alpha_composite(L.frame(toad.resize((420, 300)), rot=-2), (14, 0))
    L.bubble(r, "...It's stuck.", (600, 90), (480, 150), maxw=250, size=34); L.bubble(r, "It's not stuck. It lives here now.", (590, 230), (540, 200), maxw=300, size=32, shape="round")
    blocks.append(r); blocks.append(gap(150))
    # --- panel 8: the landing hold (crop wide-ish, then the choices on a calm band: no chibi on the hold)
    crop8 = (0.10, 0.0, 0.94, 1.0)
    sp8 = dict(P8); sp8["bubbles"] = [("Theo. 3A. I come bearing ambrosia. It's cream soda. The gods were flexible.", (0.80, 0.12), (0.70, 0.34), 330, "round"),
                                       ("Take the soda, new kid. You owe me a latte.", (0.27, 0.12), (0.455, 0.40), 280, "round")]
    sp8["caps"] = []
    h8 = int(round(W * (1242 * (crop8[3] - crop8[1])) / (2208 * (crop8[2] - crop8[0]))))
    e = letter(p8, crop8, (W, h8), sp8, sx_font=1.45)
    blocks.append(frame_full(e))
    cb = Image.new("RGBA", (W, 300), (36, 30, 58, 255)); d = ImageDraw.Draw(cb)
    L.caption(cb, "The couch is wedged on the landing like a sword in a stone.", (40, 24), maxw=700, size=24, fill=(36, 30, 58), border=GOLD, ink=CREAM)
    for i, tx in enumerate(("Keep wrestling the couch.", "Sit and meet him.")):
        y0 = 108 + i * 84
        d.rounded_rectangle([40, y0, 760, y0 + 66], radius=14, fill=CREAM, outline=GOLD, width=4)
        d.rounded_rectangle([54, y0 + 12, 96, y0 + 54], radius=9, fill=GOLD if i == 0 else CORAL, outline=INK, width=3)
        d.text((75 - d.textlength(str(i + 1), font=font("bangers", 32)) / 2, y0 + 12), str(i + 1), font=font("bangers", 32), fill=INK)
        d.text((116, y0 + 16), tx, font=font("ui", 30), fill=INK)
    blocks.append(cb)
    blocks.append(gap(60))
    H = sum(b.height for b in blocks); S = Image.new("RGBA", (W, H), PAPER + (255,)); y = 0
    for b in blocks: S.alpha_composite(b, (0, y)); y += b.height
    save_png(S, f"{OUT}/webtoon_strip_800w.png"); print("strip height", H)

def frame_full(im):
    d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width - 1, im.height - 1], outline=INK, width=5); return im

if __name__ == "__main__":
    main()
