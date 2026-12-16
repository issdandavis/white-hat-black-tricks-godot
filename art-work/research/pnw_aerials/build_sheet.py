#!/usr/bin/env python3
"""Build pnw_east_north_aerial_sheet.png from tiles/*.jpg + tiles/meta.json (run fetch_tiles.py first).
Imagery: USGS The National Map NAIP (USDA FSA), public domain. Run: /tmp/r9/venv/bin/python build_sheet.py"""
import json, os, datetime
import numpy as np, tifffile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, "tiles")
meta = json.load(open(os.path.join(T, "meta.json"))); elev = json.load(open(os.path.join(T, "elev_center_m.json")))
FD = "/usr/share/fonts/truetype/dejavu/"
def F(sz, bold=False): return ImageFont.truetype(FD + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)
TS, GAP, M, CAP, HDR = 820, 26, 70, 190, 170
COLS = 4; ROWS = 2
W = M*2 + COLS*TS + (COLS-1)*GAP
SEC_H = HDR + ROWS*(TS+CAP) + (ROWS-1)*GAP
FOOT = 260
H = M + SEC_H*2 + 50 + FOOT
BG = (24, 27, 26); FG = (240, 240, 232); DIM = (170, 176, 168); EAST = (255, 204, 64); NORTH = (110, 205, 255)
img = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(img)

def stats(tid):
    a = tifffile.imread(os.path.join(T, tid + ".tif"))
    r = a[..., 0].astype(float); n = a[..., 3].astype(float)
    nd = (n - r) / np.maximum(n + r, 1)
    return float((nd > 0.3).mean())
def swatches(tid, k=3):
    im = Image.open(os.path.join(T, tid + ".jpg")).convert("RGB").resize((160, 160))
    q = im.quantize(colors=k, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:k*3]; cnt = sorted(q.getcolors(), reverse=True)
    return [tuple(pal[i*3:i*3+3]) for _, i in cnt]
def hexs(c): return "#%02X%02X%02X" % c

STATS = {}
def section(y0, title, sub, colr, ids):
    d.rectangle([M, y0+14, M+14, y0+HDR-52], fill=colr)
    d.text((M+34, y0), title, font=F(70, True), fill=colr)
    d.text((M+34, y0+88), sub, font=F(34), fill=DIM)
    for i, tid in enumerate(ids):
        m = meta[tid]; r, c = divmod(i, COLS)
        x = M + c*(TS+GAP); y = y0 + HDR + r*(TS+CAP+GAP)
        im = Image.open(os.path.join(T, tid + ".jpg")).convert("RGB").resize((TS, TS), Image.LANCZOS)
        img.paste(im, (x, y))
        # overlay: id badge, north arrow, scale bar
        ov = Image.new("RGBA", (TS, TS), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
        od.rectangle([0, 0, 118, 76], fill=(0, 0, 0, 175)); od.text((14, 8), tid, font=F(52, True), fill=colr + (255,))
        od.rectangle([TS-210, TS-76, TS-12, TS-12], fill=(0, 0, 0, 160))
        km = TS/5.0
        bx0 = TS-190; by = TS-30
        od.rectangle([bx0, by-8, bx0+km, by+2], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
        od.text((bx0, TS-70), "1 km", font=F(26, True), fill=(255, 255, 255, 255))
        od.text((TS-60, 8), "N", font=F(34, True), fill=(255, 255, 255, 255)); od.polygon([(TS-44, 52), (TS-52, 74), (TS-36, 74)], fill=(255, 255, 255, 255))
        img.paste(Image.alpha_composite(img.crop((x, y, x+TS, y+TS)).convert("RGBA"), ov).convert("RGB"), (x, y))
        # caption
        cy = y + TS + 10
        d.text((x, cy), m["place"], font=F(33, True), fill=FG)
        d.text((x, cy+44), m["step"], font=F(29), fill=colr)
        dt = datetime.datetime.fromtimestamp(m["footprints"][0]["acquisition_date"]/1000, datetime.timezone.utc).strftime("%Y-%m-%d") if m.get("footprints") and m["footprints"][0].get("acquisition_date") else "2017"
        veg = stats(tid)
        d.text((x, cy+88), f"centre elev {elev[tid]} m   |   green cover {veg*100:.0f}%   |   NAIP {dt}", font=F(25), fill=DIM)
        # swatches
        sw = swatches(tid); STATS[tid] = dict(place=m['place'], elev_m=elev[tid], green_cover=round(veg,3), date=dt, swatches=[hexs(c) for c in sw])
        for j, col in enumerate(sw):
            sx = x + j*168
            d.rectangle([sx, cy+132, sx+158, cy+170], fill=col, outline=(90, 90, 90))
            d.text((sx+6, cy+137), hexs(col), font=F(21, True), fill=(255, 255, 255) if sum(col) < 330 else (0, 0, 0))

y = M
section(y, "MOVING EAST  \u2192", "Puget lowland (wet cedar/fir) \u2192 Cascade crest \u2192 rain-shadow dry pine \u2192 Columbia Basin sagebrush and scabland", EAST, ["E1","E2","E3","E4","E5","E6","E7","E8"])
y += SEC_H + 50
section(y, "MOVING NORTH  \u2192", "Puget delta farmland and wetlands \u2192 coastal forested hills and bays \u2192 glaciated North Cascades", NORTH, ["N1","N2","N3","N4","N5","N6","N7","N8"])
y += SEC_H + 30
d.line([M, y, W-M, y], fill=(70, 74, 70), width=2)
lines = [
 "Imagery: USGS The National Map, NAIP imagery service (USDA Farm Service Agency). Public domain (U.S. Government work). Frames flown 16 Jul - 16 Oct 2017.",
 "Each tile is 5 km x 5 km, north up, about 2.8 m per pixel. Late-season frames (E3-E5, N5-N8, Oct) have low sun, long shadows, and some autumn colour. E6-E8 are July.",
 "Green cover = share of pixels with NDVI > 0.3 from NAIP's near-infrared band (approximate, NAIP NIR is not radiometrically calibrated). Swatches = 3 median-cut colours of the tile.",
 "Elevations from USGS 3DEP point query. Compiled by Graphy 2, Dec 9 2026, for White Hat, Black Tricks (reference only; not game art).",
 "Source URLs and tile coordinates: PNW_AERIALS_PZ42_43_UE5_DEC9.md  |  tiles/meta.json  |  fetch_tiles.py",
]
for i, t in enumerate(lines): d.text((M, y+20+i*44), t, font=F(27), fill=DIM if i else FG)
out = os.path.join(HERE, "pnw_east_north_aerial_sheet.png"); img.save(out, optimize=True); print(out, img.size)
img.resize((W//2, H//2), Image.LANCZOS).save(os.path.join(HERE, "pnw_east_north_aerial_sheet_preview.jpg"), quality=90)
json.dump(STATS, open(os.path.join(T, "sheet_stats.json"), "w"), indent=1)
