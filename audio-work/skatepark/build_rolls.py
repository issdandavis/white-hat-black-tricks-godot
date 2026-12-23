from sklib import *
import soundfile as sf
man = {}
# --- concrete: real skateboard rolling down a concrete ramp (Bruno_Garcez, CC0), pass 18.0-21.0 s
c = seg(243765, 17.9, 21.05)
c = hp(c, 45)
c = flatten(c, win=0.35, amount=0.85, max_db=10)
L = int(6.0*SR); X = int(0.30*SR)
# extend by crossfading the pass with itself (slightly different offsets) until long enough
parts = [c, c[int(0.21*SR):], c[int(0.07*SR):]]
cc = xfade_concat(parts, int(0.25*SR))
loop_c = xloop(cc, L, X)
# --- wood: real skateboard rolling down a wooden bridge (Bruno_Garcez, CC0), steady stretch 46.0-53.0 s
w = seg(243762, 45.8, 53.0)
w = hp(w, 40)
w = flatten(w, win=0.6, amount=0.6, max_db=6)
loop_w = xloop(w, L, X)
for name, y in [('skate_roll_concrete_loop', loop_c), ('skate_roll_wood_loop', loop_w)]:
    y = normalize_lufs(y, -19.0)
    sf.write(f'work/{name}.wav', y, SR, subtype='FLOAT')
    print(name, len(y)/SR, 'lufs %.1f' % lufs(y))
