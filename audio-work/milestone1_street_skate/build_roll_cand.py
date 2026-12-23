import sys; sys.path.insert(0,'.')
from m1lib import *
import soundfile as sf
L = int(5.5*SR); X = int(0.35*SR)
def st(x):
    return x if x.ndim==2 else np.stack([x,x],1)
def prep(i,a,b):
    x = seg(i,a,b); x = hp(x,45)
    return flatten(x, win=0.35, amount=0.8, max_db=9)
def mk(parts, name):
    cc = parts[0] if len(parts)==1 else xfade_concat(parts, int(0.25*SR))
    # ensure length
    while len(cc) < L+X+10: cc = xfade_concat([cc, parts[0][int(0.1*SR):]], int(0.25*SR))
    y = xloop(cc, L, X)
    sf.write(f'work/{name}.wav', y, SR, subtype='FLOAT'); print(name, len(cc)/SR)
a = prep(398883, 11.0, 17.6)
mk([a], 'cand_asph_A_398883')
b = prep(478165, 40.0, 46.2)
mk([b], 'cand_asph_B_478165')
c = prep(845526, 6.2, 13.6)
mk([c], 'cand_asph_C_845526')
# mix: street rumble body + gritty ride texture
n = min(len(a), len(b))
m = rel_b = b[:n]/np.sqrt(np.mean(b[:n]**2)) + 0.8*a[:n]/np.sqrt(np.mean(a[:n]**2))
mk([m], 'cand_asph_D_mix')
