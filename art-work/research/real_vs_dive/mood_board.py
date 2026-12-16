"""Real world vs Dive world mood board, built only from code-drawn shapes (no outside art). Graphy 2, Dec 11 2026."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Ellipse, Circle, FancyBboxPatch
rng = np.random.default_rng(7)
W, H = 1000, 620
fig = plt.figure(figsize=(18, 10.6), dpi=120)
axR = fig.add_axes([0.01, 0.20, 0.44, 0.72]); axT = fig.add_axes([0.45, 0.20, 0.10, 0.72]); axD = fig.add_axes([0.55, 0.20, 0.44, 0.72])
for a in (axR, axT, axD): a.set_xlim(0, W); a.set_ylim(0, H); a.axis("off")

def grad(ax, top, bot, y0=0, y1=H, x0=0, x1=W, z=0):
    g = np.linspace(0, 1, 256)[:, None]; c = np.array(top)[None, None, :]*(1-g[..., None]) + np.array(bot)[None, None, :]*g[..., None]
    ax.imshow(c, extent=[x0, x1, y0, y1], origin="upper", aspect="auto", zorder=z)

# ---------------- REAL WORLD (golden hour over a PNW harbour town) ----------------
grad(axR, (0.62, 0.70, 0.78), (0.98, 0.80, 0.55), y0=260, y1=H)
# low cloud band
for i in range(14):
    axR.add_patch(Ellipse((rng.uniform(0, W), rng.uniform(470, 560)), rng.uniform(160, 340), rng.uniform(18, 40), fc=(1, 0.93, 0.85, 0.35), ec="none", zorder=1))
# mountains (layered, snow caps)
def ridge(ax, base, amp, col, snow=None, seed=0, z=2):
    r = np.random.default_rng(seed); xs = np.linspace(0, W, 60); ys = base + amp*np.abs(np.sin(xs/140+seed)) + r.normal(0, amp*0.12, xs.size)
    ax.add_patch(Polygon(np.c_[np.r_[xs, W, 0], np.r_[ys, 0, 0]], fc=col, ec="none", zorder=z))
    if snow is not None:
        for x, y in zip(xs, ys):
            if y > base+amp*0.78: ax.add_patch(Polygon([(x-14, y-16), (x, y+2), (x+14, y-16)], fc=snow, ec="none", zorder=z+0.1))
ridge(axR, 330, 150, (0.55, 0.60, 0.70), snow=(0.96, 0.95, 0.97), seed=1, z=2)
ridge(axR, 300, 70, (0.36, 0.44, 0.42), seed=3, z=3)
# forested ravine hill
for i in range(260):
    x = rng.uniform(0, W); y = rng.uniform(250, 330)
    axR.add_patch(Polygon([(x-7, y), (x, y+rng.uniform(18, 30)), (x+7, y)], fc=(0.17, 0.27+rng.uniform(0, .06), 0.22), ec="none", zorder=4))
# water
grad(axR, (0.80, 0.70, 0.55), (0.24, 0.34, 0.40), y0=0, y1=250, z=5)
for i in range(70):
    y = rng.uniform(10, 240); axR.plot([rng.uniform(0, W)]*2 + np.array([0, rng.uniform(20, 70)]), [y, y], color=(1, 0.85, 0.6, 0.35), lw=1, zorder=6)
# pier + observation tower
axR.add_patch(Rectangle((560, 150), 360, 10, fc=(0.35, 0.28, 0.22), zorder=7))
for x in range(565, 920, 24): axR.add_patch(Rectangle((x, 95), 4, 55, fc=(0.25, 0.2, 0.17), zorder=6.5))
axR.add_patch(Polygon([(860, 160), (874, 300), (890, 300), (904, 160)], fc=(0.48, 0.45, 0.42), zorder=7.2))
axR.add_patch(Rectangle((862, 300), 44, 14, fc=(0.30, 0.30, 0.32), zorder=7.3))
# brick downtown row on the bluff, warm windows
x = 20
while x < 540:
    w = rng.uniform(60, 110); h = rng.uniform(70, 130); base = 170
    col = [(0.55, 0.30, 0.22), (0.62, 0.42, 0.30), (0.78, 0.74, 0.66), (0.40, 0.42, 0.44)][rng.integers(4)]
    axR.add_patch(Rectangle((x, base), w, h, fc=col, ec=(0, 0, 0, 0.15), lw=0.6, zorder=8))
    for wx in np.arange(x+8, x+w-12, 16):
        for wy in np.arange(base+18, base+h-14, 24):
            lit = rng.random() < 0.45
            axR.add_patch(Rectangle((wx, wy), 9, 13, fc=(1, 0.78, 0.45) if lit else (0.20, 0.24, 0.28), zorder=8.1))
    x += w + rng.uniform(2, 10)
axR.add_patch(Rectangle((0, 150), 560, 20, fc=(0.45, 0.45, 0.47), zorder=8.5))  # seawall
# grounded figure: ~7.5 heads tall, believable build, slightly big expressive head (Fable charm in face, not toon)
def person(ax, x, y, hgt, skin, jacket, pants, hair, z=9):
    hd = hgt/7.3
    ax.add_patch(Rectangle((x-hd*0.55, y), hd*0.45, hd*3.4, fc=pants, zorder=z)); ax.add_patch(Rectangle((x+hd*0.1, y), hd*0.45, hd*3.4, fc=pants, zorder=z))
    ax.add_patch(FancyBboxPatch((x-hd*0.85, y+hd*3.3), hd*1.7, hd*2.7, boxstyle="round,pad=0,rounding_size=%f" % (hd*0.35), fc=jacket, zorder=z+0.1))
    ax.add_patch(Ellipse((x, y+hd*6.6), hd*1.05, hd*1.25, fc=skin, zorder=z+0.2))
    ax.add_patch(Ellipse((x, y+hd*7.0), hd*1.12, hd*0.6, fc=hair, zorder=z+0.3))
    ax.add_patch(Ellipse((x-hd*0.2, y+hd*6.6), hd*0.12, hd*0.16, fc=(0.1, 0.1, 0.1), zorder=z+0.4)); ax.add_patch(Ellipse((x+hd*0.2, y+hd*6.6), hd*0.12, hd*0.16, fc=(0.1, 0.1, 0.1), zorder=z+0.4))
    ax.plot([x-hd*0.22, x, x+hd*0.25], [y+hd*6.25, y+hd*6.18, y+hd*6.3], color=(0.4, 0.15, 0.15), lw=1.5, zorder=z+0.4)  # crooked grin
person(axR, 650, 160, 150, (0.86, 0.66, 0.52), (0.30, 0.20, 0.14), (0.20, 0.25, 0.36), (0.35, 0.20, 0.10))
person(axR, 720, 160, 140, (0.55, 0.38, 0.28), (0.55, 0.12, 0.15), (0.25, 0.25, 0.28), (0.08, 0.06, 0.05))
axR.add_patch(Ellipse((690, 160), 170, 14, fc=(0, 0, 0, 0.25), zorder=8.9))   # contact shadow
axR.text(20, 590, "REAL WORLD  ·  Harbor End", fontsize=17, weight="bold", color="white", zorder=20)
axR.text(20, 565, "grounded PBR · PNW overcast → golden hour · real proportions, expressive faces", fontsize=10, color="white", zorder=20)

# ---------------- TRANSITION (the dive) ----------------
grad(axT, (0.98, 0.80, 0.55), (0.10, 0.05, 0.20))
for i in range(900):
    y = rng.uniform(0, H); t = y/H  # top = real, bottom = dive
    x = rng.uniform(0, W); s = rng.uniform(6, 26)*(0.4+t)
    col = [(1.0, 0.80, 0.25), (0.19, 0.85, 0.80), (0.55, 0.30, 0.95)][rng.integers(3)] if rng.random() < t else (0.62, 0.42, 0.30)
    axT.add_patch(Rectangle((x, y), s*4, s, fc=col, alpha=0.25+0.6*t, ec="none", zorder=2))
axT.text(W/2, H-40, "THE DIVE", ha="center", fontsize=12, weight="bold", color="k", zorder=5)
axT.text(W/2, 40, "1.2 s:\nscreen\npixel-sorts,\ncolour\ndrains to\nviolet,\nthen\nre-builds", ha="center", fontsize=7.5, color="white", zorder=5)

# ---------------- DIVE WORLD (Aethermoor / CampusOS) ----------------
VIO, GOLD, TEAL = (0.48, 0.27, 0.92), (1.0, 0.80, 0.25), (0.15, 0.85, 0.78)
grad(axD, (0.07, 0.03, 0.16), (0.28, 0.10, 0.42))
for i in range(160):
    axD.add_patch(Circle((rng.uniform(0, W), rng.uniform(250, H)), rng.uniform(0.8, 2.4), fc=(1, 1, 1, rng.uniform(0.3, 0.9)), zorder=1))
# floor grid in perspective
for i in range(-20, 21):
    axD.plot([W/2 + i*12, W/2 + i*110], [250, -60], color=TEAL, alpha=0.35, lw=1, zorder=2)
for k in range(12):
    y = 250 - (k**1.6)*6; axD.plot([0, W], [y, y], color=TEAL, alpha=0.35, lw=1, zorder=2)
axD.add_patch(Rectangle((0, 0), W, 250, fc=(0.10, 0.04, 0.22, 0.55), zorder=1.5))
# floating chunky platforms + crystal spires (big readable shapes)
for (x, y, w, h) in [(80, 330, 220, 40), (380, 420, 160, 34), (640, 300, 260, 46), (520, 520, 120, 26)]:
    axD.add_patch(Polygon([(x, y), (x+w, y), (x+w-30, y-h), (x+30, y-h)], fc=(0.25, 0.14, 0.45), ec=GOLD, lw=2.2, zorder=3))
    axD.add_patch(Rectangle((x+6, y-4), w-12, 6, fc=TEAL, alpha=0.9, zorder=3.1))
for (x, h) in [(160, 160), (720, 210), (800, 140)]:
    axD.add_patch(Polygon([(x-22, 330 if x < 300 else 300), (x, (330 if x < 300 else 300)+h), (x+22, 330 if x < 300 else 300)], fc=(0.62, 0.40, 1.0, 0.85), ec=GOLD, lw=1.5, zorder=3.2))
# big gold gate (Aethermoor threshold)
axD.add_patch(Ellipse((W/2, 330), 230, 300, fc="none", ec=GOLD, lw=9, zorder=4)); axD.add_patch(Ellipse((W/2, 330), 200, 270, fc=(1, 0.8, 0.25, 0.12), ec=TEAL, lw=2, zorder=4))
# avatars: exaggerated (3.2 heads tall), emissive trims
def avatar(ax, x, y, hgt, body, trim, z=6):
    hd = hgt/3.2
    ax.add_patch(Polygon([(x-hd*0.7, y), (x+hd*0.7, y), (x+hd*0.45, y+hd*1.9), (x-hd*0.45, y+hd*1.9)], fc=body, ec=trim, lw=2.5, zorder=z))
    ax.add_patch(Circle((x, y+hd*2.5), hd*0.75, fc=body, ec=trim, lw=2.5, zorder=z+0.1))
    ax.add_patch(Ellipse((x-hd*0.28, y+hd*2.55), hd*0.32, hd*0.42, fc=trim, zorder=z+0.2)); ax.add_patch(Ellipse((x+hd*0.28, y+hd*2.55), hd*0.32, hd*0.42, fc=trim, zorder=z+0.2))
    ax.add_patch(Polygon([(x-hd*0.5, y+hd*3.1), (x, y+hd*3.7), (x+hd*0.5, y+hd*3.1)], fc=trim, zorder=z+0.1))
avatar(axD, 420, 170, 150, (0.20, 0.12, 0.38), GOLD); avatar(axD, 560, 170, 135, (0.14, 0.22, 0.30), TEAL)
for x in (420, 560): axD.add_patch(Ellipse((x, 170), 90, 12, fc=(*TEAL, 0.6), zorder=5.9))
axD.text(20, 590, "DIVE WORLD  ·  Aethermoor / CampusOS", fontsize=17, weight="bold", color="white", zorder=20)
axD.text(20, 565, "stylised shapes · emissive violet / gold / teal (only here) · avatars 3–4 heads tall", fontsize=10, color="white", zorder=20)

# ---------------- palettes + rules strip ----------------
pal = fig.add_axes([0.01, 0.02, 0.98, 0.16]); pal.set_xlim(0, 100); pal.set_ylim(0, 10); pal.axis("off")
real = ["#5B6E7A", "#9DB0BC", "#3D5A3A", "#8C5A3C", "#C9B79C", "#E9A23B", "#FFCC40", "#FF3D6B"]
reallab = ["overcast\nslate", "low\ncloud", "fir", "wet\nbrick", "sandstone", "sodium /\ngolden", "interact\ngold", "interact\ncoral"]
dive = ["#12082A", "#3A1A66", "#7B45EB", "#A070FF", "#FFCC40", "#26D9C7", "#E8F7FF"]
divelab = ["void", "deep\nviolet", "violet\nemissive", "crystal", "gate\ngold", "teal\ncircuit", "spark\nwhite"]
for i, (c, l) in enumerate(zip(real, reallab)):
    pal.add_patch(Rectangle((1+i*5.4, 4), 5, 5, fc=c, ec="k", lw=0.4)); pal.text(3.5+i*5.4, 2.6, l, ha="center", va="top", fontsize=7)
for i, (c, l) in enumerate(zip(dive, divelab)):
    pal.add_patch(Rectangle((56+i*5.8, 4), 5.3, 5, fc=c, ec="k", lw=0.4)); pal.text(58.6+i*5.8, 2.6, l, ha="center", va="top", fontsize=7)
pal.text(1, 9.8, "Real palette: muted, damp, warm windows; gold/coral ONLY as small interact glints", fontsize=8, va="bottom", weight="bold")
pal.text(56, 9.8, "Dive palette: violet / gold / teal emissive (Aethermoor-only rule)", fontsize=8, va="bottom", weight="bold")
fig.suptitle("White Hat, Black Tricks: REAL vs DIVE (one cast, two looks), Graphy 2, Dec 11 2026  ·  all shapes drawn in code, no outside art", fontsize=13, weight="bold", y=0.975)
fig.savefig("real_vs_dive_mood.png"); print("wrote real_vs_dive_mood.png")
