"""Read sounds straight out of the Kenney CC0 zips kept in ../third_party/kenney (so tools can be re-run)."""
import io, os, zipfile
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from synthlib import SR

KDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "third_party", "kenney")
_zips = {}
PACKS = {"impact": "kenney-impact-sounds.zip", "rpg": "kenney-rpg-audio.zip", "casino": "kenney-casino-audio.zip",
         "interface": "kenney-interface-sounds.zip", "scifi": "kenney-sci-fi-sounds.zip", "digital": "kenney-digital-audio.zip", "ui": "kenney-ui-audio.zip"}


def kload(pack, name):
    """-> (n,2) float array at 44.1 kHz."""
    z = _zips.setdefault(pack, zipfile.ZipFile(os.path.join(KDIR, PACKS[pack])))
    path = [n for n in z.namelist() if n.endswith("/" + name + ".ogg") or n == name + ".ogg"][0]
    x, sr = sf.read(io.BytesIO(z.read(path)))
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    if sr != SR:
        g = np.gcd(sr, SR)
        x = resample_poly(x, SR // g, sr // g, axis=0)
    return x


def trim(x, db=-45.0, tail=0.03, head_db=-60.0):
    a = np.max(np.abs(x), axis=1)
    pk = a.max()
    idx = np.where(a > pk * 10 ** (db / 20))[0]
    s = max(np.where(a > pk * 10 ** (head_db / 20))[0][0] - int(0.002 * SR), 0)
    return x[s: min(len(x), idx[-1] + int(tail * SR))]
