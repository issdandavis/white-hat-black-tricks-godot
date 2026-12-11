import os, sys, glob
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
M = WhisperModel(os.environ.get("M", "small.en"), device="cpu", compute_type="float32")
for f in sys.argv[1:]:
    x, sr = sf.read(f); x = x.mean(1) if x.ndim == 2 else x; x = x / (np.abs(x).max() + 1e-9) * 0.8
    segs, _ = M.transcribe(resample_poly(x, 160, 441).astype(np.float32) if sr == 44100 else x.astype(np.float32), language="en", beam_size=5)
    print(os.path.basename(f), "|", " ".join(s.text.strip() for s in segs), flush=True)
