import sys; sys.path.insert(0,'.')
from m1lib import *
import soundfile as sf, json
L = int(5.5*SR); X = int(0.35*SR)
rng = np.random.default_rng(7)
a = seg(398883, 11.0, 17.6)
a = hp(a, 50)
a = flatten(a, win=0.35, amount=0.8, max_db=9)
# tame the harshest crackle a touch, keep grit
a = shelf(a, 7000, -2.0, 'high')
a = peak_eq(a, 140, 2.5, 0.9)     # a bit more street rumble body
base = xloop(a, L, X)
# sidewalk-seam ticks: real small wheel-over-seam clicks from street recording fs845526
tick_src = [(845526, 18.16), (845526, 19.61), (845526, 21.38), (845526, 22.44), (845526, 23.28)]
ticks = []
for i,t in tick_src:
    s = seg(i, t-0.012, t+0.075)
    s = hp(s, 90)
    s = fade(s, 0.003, 0.035)
    s = s / (np.abs(s).max()+1e-12)
    ticks.append(s)
layer = np.zeros_like(base)
period = 0.55   # ~ sidewalk slab seams at cruising speed
k = 0; t = 0.18
while t < 5.5 - 0.02:
    tk = ticks[k % len(ticks)]
    g = rng.uniform(-1.5, 1.0)
    # wrap-safe placement (circular) so ticks near the seam stay continuous
    s = int(t*SR); idx = (np.arange(len(tk)) + s) % L
    layer[idx] += gain_db(tk, g)
    k += 1; t += period * rng.uniform(0.94, 1.06)
# set tick layer level: peaks ~ +7 dB over local base peaks in HF? use rms relation
lb = np.sqrt(np.mean(bp(base, 300, 6000)**2))
lt = np.sqrt(np.mean(layer**2)) + 1e-12
layer = layer * (lb / lt) * 10**(-7.0/20)
y = base + layer
y = y - y.mean(0)
y = normalize_lufs(y, -18.5, -1.8)
sf.write('work/skate_roll_asphalt_loop.wav', y, SR, subtype='FLOAT')
sf.write('work/asph_base_noseam.wav', normalize_lufs(base, -18.5), SR, subtype='FLOAT')
print('asphalt', len(y)/SR, lufs(y), 'ticks', k)
