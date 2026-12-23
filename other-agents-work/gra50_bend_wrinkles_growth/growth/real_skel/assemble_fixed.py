"""Assemble normal | disuse growth sequence frames into an mp4 with age labels.
usage: python assemble_fixed.py SEQDIR OUT.mp4 [--fit] [--inset]
--fit : each panel is cropped to the skeleton and scaled to fill the panel (readable babies)
--inset: add a small one-scale strip at the bottom showing true relative size
"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
seq, out = sys.argv[1], sys.argv[2]
FIT = '--fit' in sys.argv
INSET = '--inset' in sys.argv
def font(sz, b=False):
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf' % ('-Bold' if b else ''), sz)
F, FB, FS = font(26, True), font(30, True), font(20)
ages = np.linspace(-0.55, 19.0, 80)
N = np.load('../out_normal/growth_history.npz'); D = np.load('../out_disuse/growth_history.npz')
def sim_at(data, age): return int(np.argmin(abs(data['age'] - age)))
def age_label(a):
    # fetal age: -0.55 y from birth ~ 9 - 0.55*12 = 2.4? Use gestational months: birth = 9 months gestation.
    if a < -0.04:
        return 'fetus, %.1f years before birth' % (-a)
    if a < 0.08: return 'newborn'
    if a < 1.0: return '%d months' % round(a * 12)
    return '%.1f years' % a

def mask(im):
    A = np.asarray(im.convert('RGB')).astype(int); bg = A[3, 3]
    return np.abs(A - bg).sum(2) > 22

def panel(path, W, H, fit):
    im = Image.open(path).convert('RGB')
    if not fit:
        return im.resize((W, H), Image.LANCZOS)
    m = mask(im); ys, xs = np.nonzero(m)
    c = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    s = min((W * 0.86) / c.width, (H * 0.86) / c.height)
    c = c.resize((max(1, int(c.width * s)), max(1, int(c.height * s))), Image.LANCZOS)
    P = Image.new('RGB', (W, H), im.getpixel((3, 3)))
    P.paste(c, ((W - c.width) // 2, H - int(H * 0.06) - c.height))
    return P

PW, PH = 440, 800
TOP = 96
BOT = 64
os.makedirs('/tmp/gra50_fixed_frames', exist_ok=True)
n = 0
for f in range(80):
    pn = os.path.join(seq, 'normal_%03d.png' % f); pd = os.path.join(seq, 'disuse_%03d.png' % f)
    if not (os.path.exists(pn) and os.path.exists(pd)): print('missing', f); continue
    S = Image.new('RGB', (PW * 2 + 30, TOP + PH + BOT), (24, 26, 30)); d = ImageDraw.Draw(S)
    S.paste(panel(pn, PW, PH, FIT), (10, TOP)); S.paste(panel(pd, PW, PH, FIT), (PW + 20, TOP))
    d.text((PW * 2 // 2 + 15 - 0, 14), age_label(ages[f]), font=FB, fill=(240, 240, 235), anchor='ma')
    d.text((10 + PW // 2, 56), 'normal activity', font=F, fill=(220, 220, 215), anchor='ma')
    d.text((PW + 20 + PW // 2, 56), 'disuse after birth', font=F, fill=(220, 220, 215), anchor='ma')
    k = sim_at(N, ages[f]); kd = sim_at(D, ages[f])
    hn = 1.7065 * float(N['stature_frac'][k]); hd = 1.7065 * float(D['stature_frac'][kd])
    hs = 'height %.2f m' % hn if abs(hn - hd) < 0.005 else 'height %.2f m normal / %.2f m disuse' % (hn, hd)
    note = '   (each skeleton scaled to fill its panel; see the one-scale comparison sheet for true relative size)' if FIT else '   (one scale for the whole clip)'
    d.text((PW + 15, TOP + PH + 8), hs + note, font=FS, fill=(205, 205, 200), anchor='ma')
    d.text((14, TOP + PH + BOT - 30), 'BodyParts3D, (c) The Database Center for Life Science, CC BY 4.0', font=FS, fill=(170, 170, 170))
    S.save('/tmp/gra50_fixed_frames/f_%03d.png' % n); n += 1
print('frames', n)
