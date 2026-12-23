# Looks pass §4F: 8 original PG posters (text layouts on #F2EBDD paper, two inks, a small drawing each). Ours.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, textwrap
F = "/usr/share/fonts/truetype/dejavu/"
P = [
 ("athena_study_hall", "ATHENA'S\nSTUDY HALL", "Wisdom is free.\nThe good chairs are not.", "#2F4A6B", "#B5482E", "owl"),
 ("prometheus_fire_safety", "PROMETHEUS\nFIRE SAFETY\nWEEK", "Borrow fire responsibly.\nReturn it by Friday.", "#B5482E", "#2B2A33", "flame"),
 ("knights_of_the_keyboard", "KNIGHTS OF\nTHE KEYBOARD", "NOW RECRUITING\nMust own a sword-shaped mouse.", "#3B5E3A", "#B08A2E", "sword"),
 ("lost_dragon_small", "LOST:\nONE DRAGON\n(SMALL)", "Answers to Kevin. Last seen\nnear the vending machine.", "#7A2E4A", "#2F4A6B", "dragon"),
 ("starhawk_open_mic", "STARHAWK\nSTATION\nOPEN MIC", "Robots welcome.\nNo lasers in the audience.", "#2B2A33", "#C2692E", "star"),
 ("bike_amnesty_night", "CAMPUS BIKE\nAMNESTY NIGHT", "Bring a bike, take a bike,\nask nothing.", "#2F6B66", "#B5482E", "wheel"),
 ("demeter_harvest_swap", "DEMETER'S\nHARVEST SWAP", "Trade a tomato,\nget a tomato.", "#5A6B2E", "#B5482E", "tomato"),
 ("odyssey_express", "ODYSSEY\nEXPRESS", "(SHUTTLE BUS) The ride home takes\nten years unless you leave by 9:40.", "#2F4A6B", "#C28A2E", "bus"),
]
def drawing(d, kind, cx, cy, s, ink, ink2):
    if kind == "owl":
        d.ellipse([cx-s, cy-s*1.1, cx+s, cy+s*1.1], outline=ink, width=10)
        for ex in (-0.42, 0.42):
            d.ellipse([cx+ex*s-s*0.3, cy-s*0.6, cx+ex*s+s*0.3, cy], outline=ink, width=8)
            d.ellipse([cx+ex*s-s*0.08, cy-s*0.38, cx+ex*s+s*0.08, cy-s*0.22], fill=ink)
        d.polygon([(cx, cy+s*0.05), (cx-s*0.12, cy-s*0.12), (cx+s*0.12, cy-s*0.12)], fill=ink2)
    elif kind == "flame":
        d.polygon([(cx, cy-s*1.2), (cx+s*0.7, cy+s*0.2), (cx+s*0.4, cy+s), (cx-s*0.4, cy+s), (cx-s*0.7, cy+s*0.2)], outline=ink, width=10)
        d.polygon([(cx, cy-s*0.4), (cx+s*0.3, cy+s*0.4), (cx, cy+s*0.8), (cx-s*0.3, cy+s*0.4)], fill=ink2)
    elif kind == "sword":
        d.rectangle([cx-s*0.08, cy-s*1.2, cx+s*0.08, cy+s*0.5], outline=ink, width=8)
        d.rectangle([cx-s*0.5, cy+s*0.5, cx+s*0.5, cy+s*0.62], fill=ink2)
        d.ellipse([cx-s*0.3, cy+s*0.62, cx+s*0.3, cy+s*1.25], outline=ink, width=8)   # the mouse pommel
        d.line([cx, cy+s*0.62, cx, cy+s*0.9], fill=ink, width=6)
    elif kind == "dragon":
        d.ellipse([cx-s*0.8, cy-s*0.3, cx+s*0.5, cy+s*0.6], outline=ink, width=10)
        d.ellipse([cx+s*0.3, cy-s*0.8, cx+s*0.9, cy-s*0.2], outline=ink, width=10)
        d.polygon([(cx-s*0.3, cy-s*0.3), (cx-s*0.1, cy-s*1.0), (cx+s*0.15, cy-s*0.3)], outline=ink2, width=8)
        d.line([cx-s*0.8, cy+s*0.2, cx-s*1.2, cy+s*0.6, cx-s*1.0, cy+s*0.9], fill=ink, width=10)
        d.ellipse([cx+s*0.6, cy-s*0.6, cx+s*0.7, cy-s*0.5], fill=ink)
    elif kind == "star":
        import math
        pts = [(cx + (s if i % 2 == 0 else s*0.45) * math.cos(math.pi/2 + i*math.pi/5), cy - (s if i % 2 == 0 else s*0.45) * math.sin(math.pi/2 + i*math.pi/5)) for i in range(10)]
        d.polygon(pts, outline=ink, width=10)
        d.rectangle([cx-s*0.12, cy+s*0.6, cx+s*0.12, cy+s*1.2], fill=ink2)   # mic stand
    elif kind == "wheel":
        for ox in (-0.6, 0.6):
            d.ellipse([cx+ox*s-s*0.5, cy-s*0.1, cx+ox*s+s*0.5, cy+s*0.9], outline=ink, width=10)
        d.line([cx-s*0.6, cy+s*0.4, cx, cy-s*0.2, cx+s*0.6, cy+s*0.4, cx-s*0.1, cy+s*0.4, cx-s*0.6, cy+s*0.4], fill=ink2, width=8)
    elif kind == "tomato":
        d.ellipse([cx-s*0.9, cy-s*0.6, cx+s*0.9, cy+s*0.9], outline=ink2, width=12)
        d.polygon([(cx, cy-s*0.75), (cx+s*0.35, cy-s*0.5), (cx, cy-s*0.45), (cx-s*0.35, cy-s*0.5)], fill=ink)
    elif kind == "bus":
        d.rounded_rectangle([cx-s*1.1, cy-s*0.5, cx+s*1.1, cy+s*0.6], radius=30, outline=ink, width=10)
        for wx in (-0.75, -0.25, 0.25, 0.75):
            d.rectangle([cx+wx*s-s*0.18, cy-s*0.35, cx+wx*s+s*0.18, cy], outline=ink2, width=6)
        for wx in (-0.65, 0.65):
            d.ellipse([cx+wx*s-s*0.2, cy+s*0.45, cx+wx*s+s*0.2, cy+s*0.85], fill=ink)
for name, title, sub, ink, ink2, kind in P:
    W, H = 1024, 1408
    im = Image.new("RGB", (W, H), "#F2EBDD")
    d = ImageDraw.Draw(im)
    rnd = random.Random(name)
    for _ in range(9000):     # paper fibre
        x, y = rnd.randrange(W), rnd.randrange(H); g = rnd.randint(-14, 8)
        d.point((x, y), fill=(242+g if g < 0 else 242, 235+g, 221+g))
    d.rectangle([40, 40, W-40, H-40], outline=ink, width=8)
    tf = ImageFont.truetype(F + "DejaVuSerif-Bold.ttf", 104)
    y = 110
    for line in title.split("\n"):
        w = d.textlength(line, font=tf)
        if w > W - 140:
            tf2 = ImageFont.truetype(F + "DejaVuSerif-Bold.ttf", int(104 * (W - 140) / w)); w = d.textlength(line, font=tf2)
        else:
            tf2 = tf
        d.text(((W - w) / 2, y), line, font=tf2, fill=ink); y += 122
    drawing(d, kind, W / 2, y + 290, 190, ink, ink2)
    y += 600
    sf = ImageFont.truetype(F + "DejaVuSans.ttf", 46)
    for line in sub.split("\n"):
        w = d.textlength(line, font=sf)
        if w > W - 140:
            sf2 = ImageFont.truetype(F + "DejaVuSans.ttf", int(46 * (W - 140) / w)); w = d.textlength(line, font=sf2)
        else:
            sf2 = sf
        d.text(((W - w) / 2, y), line, font=sf2, fill=ink2); y += 62
    d.text((70, H - 110), "HARBOR STATE · STUDENT BOARD", font=ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 30), fill=ink)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(f"/workspace/looks-pass-work/posters/poster_{name}_1024x1408.png")
    print(name)
