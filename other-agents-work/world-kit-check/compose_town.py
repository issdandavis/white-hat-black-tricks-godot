"""Compose the Dec 10 town proof images (scratch, not shipped)."""
from PIL import Image, ImageDraw, ImageFont
import os, sys
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
out_dirs = sys.argv[1:]
def tile(path, cap, sub, w=640, h=360, crop=None):
    im = Image.open(path).convert("RGB")
    if crop: im = im.crop(crop)
    im = im.resize((w, int(w * im.height / im.width))).crop((0, 0, w, h)) if crop is None else im.resize((w, h))
    t = Image.new("RGB", (w, h + 46), (24, 26, 30)); t.paste(im, (0, 0)); d = ImageDraw.Draw(t)
    d.text((10, h + 4), cap, font=ImageFont.truetype(F, 17), fill=(240, 236, 226))
    d.text((10, h + 26), sub, font=ImageFont.truetype(FR, 13), fill=(190, 190, 186)); return t
def sheet(tiles, cols, title, name):
    w, h = tiles[0].size; rows = (len(tiles) + cols - 1) // cols
    S = Image.new("RGB", (cols * w + (cols + 1) * 8, rows * h + (rows + 1) * 8 + 40), (14, 15, 18)); d = ImageDraw.Draw(S)
    d.text((10, 10), title, font=ImageFont.truetype(F, 19), fill=(255, 204, 64))
    for i, t in enumerate(tiles): S.paste(t, (8 + (i % cols) * (w + 8), 48 + (i // cols) * (h + 8)))
    for o in out_dirs: S.save(os.path.join(o, name))
    print("wrote", name, S.size)
# 1 main street golden (single, full size + caption)
t = tile("/tmp/j_tw_main_1.png", "Harbor End Main St, golden hour (Godot 4.7.2 Forward+)", "40 original PBR shells: brick storefronts, clapboard corner shops, walk-ups; sign rows + awnings vary per instance", 1200, 675)
sheet([t], 1, "Graphy 2 World Graphics Kit - Main St town upgrade (Dec 10)", "godot_town_main_street_golden.png")
# 2 alley + night
a = tile("/tmp/h_tw_alley_2.png", "Marquee Alley at sodium night", "asphalt lane + gutter, utility cabinets, dumpsters, 2 alley lamps")
b = tile("/tmp/j_tw_main_2.png", "Main St at sodium night", "windows glow by mood (lit, blind, dark, TV cells) + shop lights")
sheet([a, b], 2, "Alley + night (windows driven by world_lighting mood)", "godot_town_alley_and_night.png")
# 3 micro-paths 2x2 (tile 4 split: sidewalk end | creek cut-through)
s1 = tile("/tmp/i_tw_stairs_1.png", "1  Bench Street Stairs", "street-end public stairway up the campus bench, 9 flights, 19.4 m (Seattle Galer / Howe St)")
s2 = tile("/tmp/j_tw_alley_1.png", "2  Marquee Alley", "mid-block alley between Main St storefronts (Port Angeles alley grid)")
s3 = tile("/tmp/i_tw_deadend_1.png", "3  Ravine Street dead end", "stub + chevron barrier + DEAD END; dirt desire path drops into the creek gully (PA E 3rd St)")
L = Image.open("/tmp/i_tw_sidewalk_1.png").convert("RGB").crop((150, 60, 750, 735)).resize((316, 360))
R2 = Image.open("/tmp/i_tw_creek_steps_1.png").convert("RGB").crop((300, 0, 900, 675)).resize((316, 360))
c = Image.new("RGB", (640, 360), (14, 15, 18)); c.paste(L, (0, 0)); c.paste(R2, (324, 0)); c.save("/tmp/split4.png")
s4 = tile("/tmp/split4.png", "4  Sidewalk that ends  |  5  Creek Cut-Through", "curb ramp + gravel shoulder on Flats Rd  |  path between buildings, timber steps to footbridge", crop=(0, 0, 640, 360))
sheet([s1, s2, s3, s4], 2, "Five PNW micro-paths (Port Angeles + Seattle study, OSM reference only) - golden hour", "godot_town_micropaths_sheet.png")
