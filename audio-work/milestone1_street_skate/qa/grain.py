import sys; sys.path.insert(0,'.')
from m1lib import *
from scipy.signal import find_peaks, welch
def stats(name, x):
    m = mono(x)
    h = bp(x, 1200, 9000).mean(1)
    e = np.sqrt(np.convolve(h**2, np.ones(88)/88, 'same'))
    ed = 20*np.log10(e/np.median(e)+1e-9)
    pk,_ = find_peaks(ed, prominence=6, distance=int(0.03*SR))
    rate = len(pk)/(len(m)/SR)
    # low rumble ratio 40-250 vs 250-2000
    f,P = welch(m, SR, nperseg=4096)
    lo = P[(f>40)&(f<250)].sum(); mid=P[(f>=250)&(f<2000)].sum(); hi=P[(f>=2000)&(f<9000)].sum()
    print(f"{name:28s} grain_events/s {rate:5.1f}  hf_env_p95-med {np.percentile(ed,95):4.1f} dB  low/mid {10*np.log10(lo/mid):5.1f}  hi/mid {10*np.log10(hi/mid):5.1f}")
stats('concrete loop', read_any('../skatepark/out/skate_roll_concrete_loop.ogg'))
stats('wood loop', read_any('../skatepark/out/skate_roll_wood_loop.ogg'))
for n in sys.argv[1:]:
    stats(n, read_any(n) if n.endswith(('.wav','.ogg')) else None)
