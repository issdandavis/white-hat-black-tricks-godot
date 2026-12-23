import sys; sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark')
from sklib import *
src = load(348321)
a = int(round(1.5654649*SR))
# v1 chain reproduction
def chain(x, fout):
    x = trim_onset(x, -30, 0.002)
    x = trim_tail(x, -58, post=0.02)
    x = fade(x, 0.0015, fout)
    x = hp(x, 40)
    return normalize_lufs(x, -18.0, -1.8)
v1rep = chain(src[int(1.55*SR):int(1.71*SR)].copy(), 0.025)
w,_ = sf.read('work/skate_ollie_pop_03.wav')
print('v1 repro len', len(v1rep)/SR, len(w)/SR, np.corrcoef(v1rep.mean(1), w.mean(1))[0,1] if len(v1rep)==len(w) else 'len mismatch')
# v2: extend to 1.985 s (before the next event at ~2.01 s), 60 ms fade-out
x = src[a:int(round(1.985*SR))].copy()
x = trim_onset(x, -30, 0.002)
x = fade(x, 0.0015, 0.06)
x = hp(x, 40)
x = normalize_lufs(x, -18.0, -1.8)
sf.write('v2/ollie3_v2.wav', x, SR, subtype='FLOAT')
print('v2 len', len(x)/SR, 'lufs', lufs(x))
