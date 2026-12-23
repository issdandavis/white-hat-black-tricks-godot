import numpy as np
from scipy.signal import fftconvolve
def fast_flatten(sl, x, win=0.4, amount=0.8, max_db=9):
    m = sl.mono(x)**2; w = int(win*sl.SR)
    e = np.sqrt(fftconvolve(m, np.ones(w)/w, 'same')) + 1e-9
    g = (np.median(e) / e) ** amount
    g = np.clip(g, 10**(-max_db/20), 10**(max_db/20))
    return x * g[:, None]
