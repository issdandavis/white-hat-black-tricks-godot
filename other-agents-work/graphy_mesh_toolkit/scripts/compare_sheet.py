#!/usr/bin/env python3
"""Side-by-side comparison sheets: current hand renders next to Issac's reference.

Uses Graphy's own preview renders (read-only; they are copied into inputs/previews first)
or any PNGs you pass. Writes only into renders/.

Run:
  python3 scripts/compare_sheet.py --set v8          # Jules v8 + Mara v8 vs reference
  python3 scripts/compare_sheet.py --set v9          # Jules v9a vs v8 vs reference
  python3 scripts/compare_sheet.py --images a.png b.png --labels A B --out renders/custom.png

The reference image is copyrighted (J.K. Torres 2013). These sheets are for judging only:
never copy them or the reference into game files or the public repo.
"""
import os, sys, argparse, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = '/workspace/graphy_mesh_toolkit'
REF = os.path.join(ROOT, 'reference_mesh', 'issac_hand_reference_DO_NOT_SHIP.jpg')
SRC = '/workspace/jules-mara-hands-sculpt/preview'
CACHE = os.path.join(ROOT, 'inputs', 'previews')

def cached(rel):
    """Copy a preview out of the sculpt folder (read-only) into the toolkit cache."""
    os.makedirs(CACHE, exist_ok=True)
    src = os.path.join(SRC, rel)
    dst = os.path.join(CACHE, rel.replace('/', '__'))
    if os.path.exists(src):
        shutil.copy2(src, dst)
    return dst

def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

def panel(path, label, w, h, crop=None):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    im.thumbnail((w, h - 34))
    canvas = Image.new('RGB', (w, h), (245, 245, 245))
    canvas.paste(im, ((w - im.width) // 2, 34 + (h - 34 - im.height) // 2))
    d = ImageDraw.Draw(canvas)
    d.rectangle([0, 0, w, 32], fill=(30, 30, 30))
    d.text((8, 6), label, fill='white', font=font(18))
    return canvas

def sheet(items, out, cols=None, w=640, h=520, title=None):
    cols = cols or len(items)
    rows = (len(items) + cols - 1) // cols
    top = 40 if title else 0
    S = Image.new('RGB', (cols * w, rows * h + top), 'white')
    if title:
        ImageDraw.Draw(S).text((10, 8), title, fill='black', font=font(22))
    for i, (p, lab, crop) in enumerate(items):
        S.paste(panel(p, lab, w, h, crop), ((i % cols) * w, top + (i // cols) * h))
    S.save(out)
    print('WROTE', out)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--set', choices=['v8', 'v9'])
    ap.add_argument('--images', nargs='*')
    ap.add_argument('--labels', nargs='*')
    ap.add_argument('--out')
    a = ap.parse_args()
    ref_note = 'Issac reference (copyright, judging only)'
    if a.images:
        labs = a.labels or [os.path.basename(p) for p in a.images]
        sheet([(p, l, None) for p, l in zip(a.images, labs)], a.out or os.path.join(ROOT, 'renders', 'custom_compare.png'))
        return
    if a.set == 'v8':
        items = [(REF, ref_note, None),
                 (cached('v8/jules_v8_dorsal.png'), 'Jules v8 - back of hand', None),
                 (cached('v8/jules_v8_palm.png'), 'Jules v8 - palm', None),
                 (cached('v8/jules_v8_side.png'), 'Jules v8 - side', None),
                 (cached('v8/mara_v8_dorsal.png'), 'Mara v8 - back of hand', None),
                 (cached('v8/mara_v8_palm.png'), 'Mara v8 - palm', None),
                 (cached('v8/jules_v8_curl.png'), 'Jules v8 - curled', None),
                 (os.path.join(ROOT, 'renders', 'mpfb_base_B.png'), 'MPFB/MakeHuman base hand (CC0)', None)]
        sheet(items, os.path.join(ROOT, 'renders', 'compare_v8_vs_reference.png'), cols=4,
              title='Jules / Mara v8 hands vs Issac reference')
        items = [(REF, ref_note, (640, 0, 1300, 800)),
                 (cached('v8/jules_v8_palm.png'), 'Jules v8 palm - fingertips', (380, 250, 900, 700)),
                 (cached('v8/jules_v8_dorsal.png'), 'Jules v8 back - knuckles and nails', (380, 200, 900, 700))]
        sheet(items, os.path.join(ROOT, 'renders', 'compare_v8_closeups_vs_reference.png'), cols=3)
    if a.set == 'v9':
        items = [(REF, ref_note, None),
                 (cached('v8/jules_v8_dorsal.png'), 'Jules v8 - back', None),
                 (cached('v9/jules_v9a_dorsal.png'), 'Jules v9a - back', None),
                 (cached('v8/jules_v8_palm.png'), 'Jules v8 - palm', None),
                 (cached('v9/jules_v9a_palm.png'), 'Jules v9a - palm', None),
                 (cached('v9/jules_v9a_side.png'), 'Jules v9a - side', None),
                 (cached('v9/jules_v9a_curl.png'), 'Jules v9a - curled', None),
                 (cached('v8/jules_v8_side.png'), 'Jules v8 - side', None)]
        sheet(items, os.path.join(ROOT, 'renders', 'compare_v9a_vs_v8_vs_reference.png'), cols=4,
              title='Jules v9a (in progress) vs v8 vs Issac reference')

if __name__ == '__main__':
    main()
