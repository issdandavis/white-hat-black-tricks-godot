"""Real-skeleton growth stages and normal-vs-disuse comparison (replaces the flat block-figure pictures)."""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def font(sz, b=False): return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), sz)
FB, F, FS = font(32, True), font(22), font(17)
ages = [(-0.5, 'fetus ~5 mo'), (0.0, 'newborn'), (0.75, 'crawling ~9 mo'), (1.5, 'walking toddler'), (4.0, '4 y'), (8.0, '8 y'), (13.0, '13 y'), (18.0, '18 y adult')]
info = json.load(open('renders/real_stages_info.json'))

def content(path):
    im = Image.open(path).convert('RGB'); A = np.asarray(im).astype(int)
    m = np.abs(A - A[3, 3]).sum(2) > 22
    return im, m

def row(sheet, cond, ages, top, Hs, x0, cw, pxm):
    base_y = top + Hs
    for i, (a, lab) in enumerate(ages):
        im, m = content('renders/real_%s_%+.2f.png' % (cond, a))
        ys, xs = np.nonzero(m)
        c = im.crop((max(xs.min() - 6, 0), max(ys.min() - 6, 0), xs.max() + 6, ys.max() + 6))
        s = pxm / (im.height / 1.95)
        c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.LANCZOS)
        sheet.paste(c, (x0 + i * cw + (cw - c.width) // 2, base_y - c.height))
    return base_y

CREDIT = 'Skeleton: BodyParts3D, (c) The Database Center for Life Science licensed under CC Attribution 4.0 International. Growth, proportion and thickness driven by our Frost-mechanostat simulation.'

# 1) stages, normal
W = 2400; Hs = 560; cw = (W - 60) // 8
S = Image.new('RGB', (W, Hs + 230), (245, 243, 238)); d = ImageDraw.Draw(S)
d.text((30, 20), 'Growth stages on a real skeleton shape: normal activity', font=FB, fill=(20, 20, 20))
d.text((30, 66), 'All stages at one scale. Blue = cartilage at open growth plates (ossifies with age). Size follows simulated stature; proportions follow age-typical head and leg fractions.', font=FS, fill=(50, 50, 50))
by = row(S, 'normal', ages, 110, Hs, 30, cw, Hs / 1.78)
for i, (a, lab) in enumerate(ages):
    d.text((30 + i * cw + 10, by + 12), lab, font=F, fill=(30, 30, 30))
    d.text((30 + i * cw + 10, by + 42), 'height %.2f m' % info['normal_%s' % a]['height_m'], font=FS, fill=(70, 70, 70))
d.text((30, by + 80), CREDIT, font=FS, fill=(70, 70, 70))
S.save('../renders/growth_stages_real_skeleton.png')

# 2) normal vs disuse
Hs = 500
S = Image.new('RGB', (W, 2 * (Hs + 40) + 250), (245, 243, 238)); d = ImageDraw.Draw(S)
d.text((30, 20), 'Normal activity vs disuse after birth, on a real skeleton shape', font=FB, fill=(20, 20, 20))
d.text((30, 66), 'Top: normal loading. Bottom: disuse (little mechanical loading after birth). Bone thickness comes from the simulation\'s loading-driven radius; blue = cartilage at open growth plates. One scale for all.', font=FS, fill=(50, 50, 50))
for j, cond in enumerate(['normal', 'disuse']):
    top = 120 + j * (Hs + 40)
    by = row(S, cond, ages, top, Hs, 30, cw, Hs / 1.78)
    d.text((40, top + 4), 'normal activity' if cond == 'normal' else 'disuse after birth', font=F, fill=(230, 230, 230))
by = 120 + 2 * (Hs + 40) - 40
for i, (a, lab) in enumerate(ages):
    d.text((30 + i * cw + 10, by + 14), lab, font=F, fill=(30, 30, 30))
    n = info['normal_%s' % a]['height_m']; dd = info['disuse_%s' % a]['height_m']
    d.text((30 + i * cw + 10, by + 44), 'height %.2f / %.2f m' % (n, dd), font=FS, fill=(70, 70, 70))
d.text((30, by + 80), CREDIT, font=FS, fill=(70, 70, 70))
S.save('../renders/growth_normal_vs_disuse_real_skeleton.png')
print('ok')
