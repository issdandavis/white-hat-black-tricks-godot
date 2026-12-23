import sys; sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark'); sys.path.insert(0,'/workspace/college-hacker-game/audio-work/skatepark/v2')
from sklib import *
from fast import fast_flatten
src = fast_flatten(sys.modules['sklib'], hp(load(845524), 60), 0.3, 0.7, 6)
def build(s, e, X):
    a = int(round((s-X)*SR)); L = int(round((e-s)*SR)); Xs = int(round(X*SR))
    x = src[a:a+L+Xs+20]
    return xloop(x, L, Xs)
cands = {'A': (5.36, 7.12, 0.20), 'B': (5.38, 7.50, 0.20), 'C': (4.52, 7.52, 0.20), 'D': (4.00, 6.42, 0.20), 'E': (4.24, 7.47, 0.30), 'F': (3.91, 7.53, 0.20)}
for k,(s,e,X) in cands.items():
    y = build(s,e,X); y = normalize_lufs(y, -19.0)
    sf.write(f'v2/metal_cand_{k}.wav', y, SR, subtype='FLOAT')
    print(k, s, e, X, round(len(y)/SR,3))
