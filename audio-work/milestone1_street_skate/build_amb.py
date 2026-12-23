"""Cafe Row / Front St ambience loop (26 s, -25 LUFS) + campus class bell. Real CC0 recordings."""
import sys; sys.path.insert(0,'.')
from m1lib import *
import soundfile as sf, json
L = int(26.0*SR); X = int(2.0*SR)
def rel(x): return x / (np.sqrt(np.mean(x**2)) + 1e-12)
need = L + X
# coastal breeze: same wind bed family as the Harbor End skatepark beds (continuity), softened top
breeze = seg(659004, 30.0, 30.0 + need/SR)
breeze = hp(breeze, 40); breeze = lp(breeze, 7000)
breeze = flatten(breeze, 1.5, 0.5, 4)
# cafe murmur: real outdoor street-cafe seating recording, band-limited source; gentle presence lift
cafe = seg(534479, 2.0, 2.0 + need/SR)
cafe = hp(cafe, 120)
cafe = peak_eq(cafe, 1800, 2.0, 0.8)
cafe = flatten(cafe, 1.0, 0.4, 4)
# distant town: small-city birds + distant vehicles, kept low; tame low rumble
town = seg(640600, 8.0, 8.0 + need/SR)
town = hp(town, 70)
town = flatten(town, 1.5, 0.6, 5)
mix = gain_db(rel(breeze), 0.0) + gain_db(rel(cafe), -3.0) + gain_db(rel(town), -9.0)
mix = mix - mix.mean(0)
y = xloop(mix, L, X)
y = normalize_lufs(y, -25.0, -2.0)
sf.write('work/amb_cafe_row_front_st_loop.wav', y, SR, subtype='FLOAT')
print('amb', len(y)/SR, lufs(y), 'corr %.2f' % np.corrcoef(y[:,0], y[:,1])[0,1])
for nm, s in [('breeze', breeze), ('cafe', cafe), ('town', town)]:
    print(nm, '%.1f LUFS' % lufs(s))

# campus bell: real university bell tower (fs253104, NC State Bell Tower, tithe, CC0), one strike + warm ring
b = seg(253104, 23.12, 27.25)
b = hp(b, 150)                 # remove distant low rumble/traffic under the tower
b = lp(b, 9000)
b = shelf(b, 5000, -2.5, 'high')  # warm, not clangy
b = trim_onset(b, -28, 0.002)
b = fade(b, 0.002, 0.6)
b = normalize_lufs(b, -19.0, -1.8)
sf.write('work/sfx_campus_class_bell.wav', b, SR, subtype='FLOAT')
print('bell', len(b)/SR, lufs(b))
json.dump({'amb_cafe_row_front_st_loop': [659004, 534479, 640600], 'sfx_campus_class_bell': [253104]}, open('work/amb_sources.json','w'))
