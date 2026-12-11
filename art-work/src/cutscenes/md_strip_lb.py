"""Last bus at the Cafe Row stop (file 02 section F + file 04 B/C): background still, four panels (clean 2208x1242 + 1920x1080 + lettered), 800 px strip.
usage: python3 md_strip_lb.py   (needs the Krita/paint outputs for lb_bg, lb1, lb2, lb3, lb4)"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageDraw
import md_lettering as L
from md_lettering import INK, CREAM, GOLD, CORAL
from md_strip import letter, frame_full, save_png
from md_strip8 import art
from artlib import font

OUT = "/workspace/college-hacker-game/art-work/cutscenes/last_bus_stop"
NIGHT = (30, 28, 52)
for d in ("panels", "layers", "krita", "raw"): os.makedirs(f"{OUT}/{d}", exist_ok=True)

def master_lb3():
    """the dead rider counter: tall insert centred on a night-paper panel"""
    a = art("lb3"); M = Image.new("RGB", (2208, 1242), NIGHT)
    h = 1242 - 72; w = int(a.width * h / a.height); a = a.resize((w, h), Image.LANCZOS)
    x = (2208 - w) // 2; M.paste(a, (x, 36)); ImageDraw.Draw(M).rectangle([x, 36, x + w - 1, 36 + h - 1], outline=INK, width=8)
    return M

PANELS = [
    ("lb_panel_01_night_creature", lambda: art("lb1"), dict(bubbles=[("Look at you. A night creature.", (0.70, 0.16), (0.585, 0.33), 300, "round")],
                                                         caps=[("Cafe Row stop · 11:31 PM · last bus 23:45", (0.02, 0.03), 700)])),
    ("lb_panel_02_sit_anywhere", lambda: art("lb2"), dict(bubbles=[("Harbor loop. Sit anywhere.", (0.80, 0.14), (0.93, 0.40), 280, "round"),
                                                                  ("Closers ride the last bus. Every night. Count us.", (0.25, 0.14), (0.40, 0.33), 320, "round")])),
    ("lb_panel_03_counts_zero", master_lb3, dict(bubbles=[("See the rider counter by the door? Dead for weeks. Beeps, then nothing.", (0.17, 0.20), (0.30, 0.30), 330, "round"),
                                                        ("So it counts zero.", (0.83, 0.42), (0.72, 0.48), 240, "round"),
                                                        ("It counts zero with confidence. Like the dean.", (0.18, 0.72), (0.30, 0.66), 320, "round")],
                                                 sfx=[("beep.", (0.66, 0.16), 6)])),
    ("lb_panel_04_eleven_minutes", lambda: art("lb4"), dict(bubbles=[("This is my favorite part of the day. Nobody needs anything from me for eleven minutes.", (0.76, 0.17), (0.58, 0.42), 380, "round"),
                                                                    ("Want me to stop talking?", (0.20, 0.17), (0.37, 0.42), 250, "round"),
                                                                    ("You weren't talking. ...Keep doing that.", (0.74, 0.86), (0.58, 0.55), 340, "round")])),
]

def main():
    bg = art("lb_bg"); save_png(bg, f"{OUT}/bg_cafe_row_stop_last_bus_2208x1242.png"); save_png(bg.resize((1920, 1080), Image.LANCZOS), f"{OUT}/bg_cafe_row_stop_last_bus_1920x1080.png")
    Ms = {}
    for name, mk, spec in PANELS:
        M = mk(); Ms[name] = M
        save_png(M, f"{OUT}/panels/{name}_2208x1242.png"); save_png(M.resize((1920, 1080), Image.LANCZOS), f"{OUT}/panels/{name}_1920x1080.png")
        save_png(letter(M, (0, 0, 1, 1), (1920, 1080), spec), f"{OUT}/panels/{name}_lettered_1920x1080.png")
    W = 800; B = []; sx = 1.45
    def gap(h): return Image.new("RGBA", (W, h), NIGHT + (255,))
    t = gap(190); d = ImageDraw.Draw(t)
    d.text((40, 24), "LAST BUS", font=font("bangers", 96), fill=CREAM)
    d.text((44, 124), "Cafe Row stop  ·  11:31 PM  ·  Gus doesn't wait.", font=font("ui", 20), fill=(190, 180, 220))
    d.rectangle([40, 168, 200, 174], fill=CORAL); d.rectangle([200, 168, 260, 174], fill=GOLD); B.append(t)
    B.append(frame_full(letter(bg, (0, 0, 1, 1), (W, 450), {}, sx_font=sx))); B.append(gap(80))
    sp = dict(PANELS[0][2]); sp["caps"] = []
    B.append(frame_full(letter(Ms["lb_panel_01_night_creature"], (0.1, 0, 0.9, 1), (W, 500), sp, sx_font=sx))); B.append(gap(80))
    B.append(frame_full(letter(Ms["lb_panel_02_sit_anywhere"], (0, 0, 1, 1), (W, 450), PANELS[1][2], sx_font=sx))); B.append(gap(60))
    B.append(frame_full(letter(Ms["lb_panel_03_counts_zero"], (0.2, 0, 0.8, 1), (W, 750), dict(bubbles=[
        ("See the rider counter by the door? Dead for weeks. Beeps, then nothing.", (0.30, 0.10), (0.38, 0.26), 300, "round"),
        ("So it counts zero.", (0.72, 0.56), (0.62, 0.50), 220, "round"),
        ("It counts zero with confidence. Like the dean.", (0.33, 0.86), (0.40, 0.70), 300, "round")], sfx=[("beep.", (0.66, 0.16), 6)]), sx_font=sx)))
    B.append(gap(200))       # a long dark gap: the quiet part starts here
    B.append(frame_full(letter(Ms["lb_panel_04_eleven_minutes"], (0.05, 0, 0.95, 1), (W, 560), PANELS[3][2], sx_font=sx))); B.append(gap(80))
    q = None

    H = sum(b.height for b in B); S = Image.new("RGBA", (W, H), NIGHT + (255,)); y = 0
    for b in B: S.alpha_composite(b, (0, y)); y += b.height
    save_png(S, f"{OUT}/last_bus_strip_800w.png"); print("strip height", H)

if __name__ == "__main__":
    main()
