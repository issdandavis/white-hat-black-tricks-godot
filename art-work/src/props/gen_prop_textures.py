"""Own procedural textures for the props (numpy + Pillow). Fonts: DejaVu Sans (free Bitstream Vera licence) for plain label text only."""
import numpy as np, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = "/workspace/college-hacker-game/art-work/props/textures"; os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)
F = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)

def wood(name, base, dark, w=1024, h=512, ring=26):
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    n = rng.normal(size=(h, 1)); n = np.convolve(n[:, 0], np.ones(5) / 5, "same")[:, None]
    wob = 0.015 * np.sin(x * 9 + y * 3) + 0.01 * np.sin(x * 23)
    g = np.sin((y + wob) * ring * np.pi * 2) * 0.5 + 0.5; g = 0.55 * g + 0.45 * (n - n.min()) / (np.ptp(n) + 1e-6)
    g = g + rng.normal(scale=0.03, size=(h, w))
    g = np.clip(g, 0, 1)[..., None]; b = np.array(base) / 255; d = np.array(dark) / 255
    Image.fromarray((np.clip(b * g + d * (1 - g), 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/{name}.png")

def towel(name, c1, c2, w=512, h=512):
    a = np.zeros((h, w, 3)); a[:] = np.array(c1) / 255
    for y0 in (60, 96, 400, 436):
        a[y0:y0 + 14, :] = np.array(c2) / 255
    # woven noise
    a += rng.normal(scale=0.025, size=(h, w, 1)) + 0.02 * np.sin(np.arange(w) * 1.7)[None, :, None] * np.sin(np.arange(h) * 1.7)[:, None, None]
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(f"{OUT}/{name}.png")

def label(name, size, bg, lines, fg=(20, 20, 20), border=None, sizes=None, bold=None, pad=20):
    im = Image.new("RGB", size, bg); d = ImageDraw.Draw(im)
    if border: d.rectangle([4, 4, size[0] - 5, size[1] - 5], outline=border, width=4)
    y = pad
    for i, t in enumerate(lines):
        s = (sizes or [40] * len(lines))[i]; f = F(s, (bold or [False] * len(lines))[i])
        d.text((pad, y), t, font=f, fill=fg); y += int(s * 1.25)
    im.save(f"{OUT}/{name}.png")

wood("wood_tray", (128, 92, 64), (72, 46, 30))
wood("wood_walnut", (140, 92, 58), (78, 46, 26), ring=40)
wood("wood_light", (206, 168, 120), (170, 128, 84), ring=18)
towel("towel_rust", (236, 228, 214), (176, 86, 54))
towel("towel_slate", (226, 230, 232), (70, 90, 120))
# cafe menu card: plain words only, no logos
im = Image.new("RGB", (420, 592), (244, 238, 224)); d = ImageDraw.Draw(im)
d.rectangle([14, 14, 405, 577], outline=(176, 86, 54), width=4)
d.text((40, 40), "TODAY", font=F(54, True), fill=(60, 40, 30)); d.text((40, 110), "at the counter", font=F(26), fill=(110, 80, 60))
for i, (a, b) in enumerate((("Drip", "2.50"), ("Latte", "4.25"), ("Tea", "2.75"), ("Cocoa", "3.50"), ("Cold brew", "3.75"))):
    yy = 190 + i * 62; d.text((40, yy), a, font=F(34), fill=(40, 30, 24)); d.text((300, yy), b, font=F(34), fill=(40, 30, 24))
    d.line([40, yy + 46, 380, yy + 46], fill=(200, 188, 168), width=2)
im.save(f"{OUT}/menu_card.png")
# shipping box labels (store + short order number as Peyton's spec says)
label("box_label_ifixit", (512, 256), (250, 250, 246), ["iFixit", "Order M00IL8P50", "Toolkit + wrist strap", "ARRIVING SOON"], sizes=[64, 36, 28, 28], bold=[True, False, False, True], border=(30, 30, 30))
label("box_label_sonnet", (512, 256), (250, 250, 246), ["Sonnet", "Order GNZEZ75PF", "M.2 SSD · SIGNATURE REQ.", "ARRIVING SOON"], sizes=[64, 36, 28, 28], bold=[True, False, False, True], border=(30, 30, 30))
# small component labels (plain generic text, no maker logos)
label("lbl_sodimm", (512, 160), (232, 232, 230), ["16GB DDR4-3200 SODIMM", "1.2V  260-pin  CL22"], sizes=[34, 28], pad=16)
label("lbl_nvme_a", (512, 128), (30, 90, 160), ["NVMe PCIe 4.0 x4", "2TB  M.2 2280"], fg=(240, 240, 240), sizes=[34, 28], pad=14)
label("lbl_nvme_b", (512, 128), (20, 20, 22), ["PCIe 4.0 NVMe", "2TB  M.2 2280"], fg=(235, 235, 235), sizes=[34, 28], pad=14)
label("lbl_psu", (512, 256), (28, 28, 30), ["1000W", "80 PLUS GOLD", "FULLY MODULAR  ATX 3.1"], fg=(210, 210, 214), sizes=[60, 30, 26], bold=[True, False, False], pad=18)
label("lbl_ram", (512, 96), (40, 42, 46), ["DDR5-6000  CL30  2x32GB"], fg=(210, 214, 220), sizes=[30], pad=16)
label("lbl_case_tag", (256, 128), (240, 240, 240), ["2TB  USB-C", "Portable SSD"], sizes=[32, 28], pad=14)
print("textures ok")

# gold contact-finger strip (u runs along the edge) and a brushed-metal streak map
im = Image.new("RGB", (512, 32), (30, 24, 8)); d = ImageDraw.Draw(im)
for x in range(0, 512, 4): d.rectangle([x, 0, x + 2, 31], fill=(214, 172, 74))
im.save(f"{OUT}/gold_fingers.png")
a = rng.normal(size=(256, 256)); a = np.cumsum(a, axis=1); a = (a - a.min()) / np.ptp(a)
Image.fromarray((200 + 40 * a).astype(np.uint8)).convert("RGB").save(f"{OUT}/brushed.png")
# IHS etch (model number only, no maker logo)
im = Image.new("RGB", (512, 512), (176, 178, 182)); d = ImageDraw.Draw(im)
im.paste(Image.fromarray((np.clip(rng.normal(176, 6, (512, 512)), 0, 255)).astype(np.uint8)).convert("RGB"))
d = ImageDraw.Draw(im); d.text((256, 190), "RYZEN 9", font=F(52, True), fill=(88, 90, 96), anchor="mm"); d.text((256, 265), "9950X", font=F(64, True), fill=(88, 90, 96), anchor="mm")
d.text((256, 330), "AM5", font=F(32), fill=(110, 112, 118), anchor="mm")
im.save(f"{OUT}/ihs_etch.png")
print("textures 2 ok")
