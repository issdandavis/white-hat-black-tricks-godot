"""Comparison sheet: real skeletal-development references vs our growth simulation on the real skeleton shape."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
IMG = '../real_refs/images'; R = 'renders'
def font(sz, bold=False):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if bold else ''), '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p, sz)
    return ImageFont.load_default()
F, FB, FS = font(22), font(30, True), font(17)

def crop_bg(im, tol=25, pad=8):
    A = np.asarray(im.convert('RGB')).astype(int); bg = A[3, 3]
    m = np.abs(A - bg).sum(2) > tol
    ys, xs = np.nonzero(m)
    return im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height)))

def fit_h(im, h):
    return im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS)

def fit_box(im, w, h):
    s = min(w / im.width, h / im.height)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

W = 2400
sheet = Image.new('RGB', (W, 2010), (245, 243, 238)); dr = ImageDraw.Draw(sheet)
dr.text((30, 20), 'Real skeletal growth references vs our growth simulation on a real skeleton shape', font=FB, fill=(20, 20, 20))
dr.text((30, 62), 'Top: real references (Wikimedia Commons; credits and licences below). Bottom: BodyParts3D adult skeleton (CC BY 4.0) scaled, re-proportioned by age and thickened by the simulation\'s loading results. Blue = cartilage at open growth plates.', font=FS, fill=(50, 50, 50))

# ---- real references row
refs = [
    ('nmhm_fetal_4_5_7_months.jpg', 'Fetal skeletons, 4-7 months\nNMHM, photo Joe Loong, CC BY-SA 2.0', None),
    ('hunterian_fetus_6_months.jpg', 'Fetus ~6 months (267 mm)\nHunterian Museum, photo Em\u0151ke D\u00e9nes, CC BY-SA 4.0', None),
    ('nmhm_infant_at_birth.jpg', 'Infant at birth\nNMHM, photo Joe Loong, CC BY-SA 2.0', None),
    ('servier_newborn_skeleton_1.png', 'Newborn skeleton\nServier Medical Art, CC BY-SA 3.0', 'alpha'),
    ('servier_child_skeleton_1.png', 'Child skeleton\nServier Medical Art, CC BY-SA 3.0', 'alpha'),
    ('baku_children_skeletons.jpg', 'Children\'s skeletons, Baku museum\nS. Kozlovskiy, CC BY-SA 4.0', None),
    ('child_full_body_radiograph.jpg', 'Child full-body radiograph\nWhiley et al., CC BY 3.0', None),
]
y0 = 100; H = 560; x = 20; cw = (W - 40) // len(refs)
for fn, lab, mode in refs:
    im = Image.open(os.path.join(IMG, fn))
    if mode == 'alpha' and im.mode == 'RGBA':
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert('RGB')
    t = fit_box(im, cw - 16, H)
    sheet.paste(t, (x + (cw - t.width) // 2, y0 + (H - t.height) // 2))
    for i, line in enumerate(lab.split('\n')):
        dr.text((x + 6, y0 + H + 8 + i * 22), line, font=FS, fill=(30, 30, 30))
    x += cw

# ---- simulation rows on real skeleton (same scale for all stages; content cropped, bottom-aligned)
ages = [(-0.5, 'fetus ~5 mo'), (0.0, 'newborn'), (0.75, 'crawling ~9 mo'), (1.5, 'walking toddler'), (4.0, '4 y'), (8.0, '8 y'), (13.0, '13 y'), (18.0, '18 y adult')]
yt = 800; Hs = 520
dr.text((30, yt - 40), 'Our simulation on the real skeleton: normal activity (top row) and disuse after birth (bottom row). All stages share one scale; each tile is cropped to the figure.', font=F, fill=(20, 20, 20))
cw2 = (W - 60) // len(ages)
PXM = Hs / 1.78   # pixels per metre, from the 1.95 m render frame (900 px tall)
for j, cond in enumerate(['normal', 'disuse']):
    base_y = yt + j * (Hs + 34) + Hs
    for i, (a, lab) in enumerate(ages):
        im = Image.open(os.path.join(R, 'real_%s_%+.2f.png' % (cond, a))).convert('RGB')
        A = np.asarray(im).astype(int); bg = A[3, 3]
        m = np.abs(A - bg).sum(2) > 22
        ys, xs = np.nonzero(m)
        c = im.crop((max(xs.min() - 6, 0), max(ys.min() - 6, 0), xs.max() + 6, ys.max() + 6))
        s_ = PXM / (im.height / 1.95)
        c = c.resize((max(1, int(c.width * s_)), max(1, int(c.height * s_))), Image.LANCZOS)
        px = 30 + i * cw2 + (cw2 - c.width) // 2
        sheet.paste(c, (px, base_y - c.height))
    dr.text((36, yt + j * (Hs + 34) + 4), 'normal activity' if cond == 'normal' else 'disuse after birth', font=FS, fill=(225, 225, 225))
for i, (a, lab) in enumerate(ages):
    dr.text((30 + i * cw2 + 8, yt + 2 * (Hs + 34) - 28), lab, font=FS, fill=(30, 30, 30))
dr.text((30, 1975), 'Credits: BodyParts3D, (c) The Database Center for Life Science, CC BY 4.0. Reference photos: see labels (Wikimedia Commons). Real fetal/child 3D skeletons on Sketchfab (CC BY) need a login to download, so photos are used for those ages.', font=FS, fill=(60, 60, 60))
sheet.save('../renders/real_refs_vs_simulation.png')
print('saved')
