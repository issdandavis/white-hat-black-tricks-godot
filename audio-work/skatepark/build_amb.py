from sklib import *
import soundfile as sf, json
SRC = json.load(open('work/sfx_sources.json'))
L = int(26.0*SR); X = int(2.0*SR)
def bed(i, t0, lo=None, hi=None, flatten_amt=0.0):
    x = seg(i, t0, t0 + 28.0)
    if len(x) < int(28.0*SR):   # source shorter than needed: extend with a crossfaded copy
        x = xfade_concat([x, x], int(1.0*SR))[:int(28.0*SR)]
    x = hp(x, 35)
    if flatten_amt: x = flatten(x, 1.0, flatten_amt, 6)
    return rel_(x)
def rel_(x): return x / (np.sqrt(np.mean(x**2)) + 1e-12)
def mono2st(x, pan=0.0):
    m = x.mean(1)
    return np.stack([m*np.cos((pan+1)*np.pi/4)*1.414, m*np.sin((pan+1)*np.pi/4)*1.414], 1)
def spot(buf, i, t0, t1, at, g_db, pan=0.0):
    s = seg(i, t0, t1); s = mono2st(s, pan) if np.corrcoef(s[:,0], s[:,1])[0,1] > 0.999 else s
    s = fade(s, 0.05, 0.3)
    s = s / (np.abs(s).max() + 1e-12)
    return place(buf, s, at, g_db)
def loopify(x):
    return xloop(x, L, X)

# MORNING: crisp breeze + gentle surf + songbirds + distant gulls
m = gain_db(bed(659004, 5.0), 0) * 1.0
m = m + gain_db(bed(659002, 20.0, flatten_amt=0.5), -5)
m = m + gain_db(hp(bed(732190, 0.0), 300), -9)
m = spot(m, 207131, 2.0, 6.0, 8.0, -16, -0.5)
m = spot(m, 207131, 9.0, 12.5, 19.0, -18, 0.5)
m = shelf(m, 6000, 1.5, 'high')
# AFTERNOON: warm breeze + gentle surf + distant skatepark life + faint clacks
a = gain_db(lp(bed(659004, 34.0), 9000), -1)
a = gain_db(a, 0) + gain_db(bed(827530, 60.0, flatten_amt=0.5), -6)
a = a + gain_db(hp(bed(717728, 12.0), 120), -10)
a = a + gain_db(hp(bed(478147, 100.0), 150), -13)
# DUSK: mellow surf, softer wind, crickets
d = gain_db(lp(bed(659004, 15.0), 5000), -4)
d = d + gain_db(bed(659002, 40.0, flatten_amt=0.5), -3)
d = d + gain_db(hp(bed(746366, 8.0), 1500), -11)
d = shelf(d, 4000, -2.0, 'high')
out = {}
for name, x, src in [('amb_harbor_skatepark_morning', m, [659004, 659002, 732190, 207131]),
                    ('amb_harbor_skatepark_afternoon', a, [659004, 827530, 717728, 478147]),
                    ('amb_harbor_skatepark_dusk', d, [659004, 659002, 746366])]:
    y = loopify(x[:L+X])
    y = y - y.mean(0)
    y = normalize_lufs(y, -25.0, -2.0)
    sf.write(f'work/{name}.wav', y, SR, subtype='FLOAT'); SRC[name] = src
    print(name, '%.2f'%(len(y)/SR), '%.1f'%lufs(y), 'corr %.2f'%np.corrcoef(y[:,0], y[:,1])[0,1])
json.dump(SRC, open('work/sfx_sources.json','w'), indent=1)
