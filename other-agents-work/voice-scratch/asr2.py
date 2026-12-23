import sys, json, soundfile as sf, numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
name=sys.argv[1]; m=WhisperModel(name, device="cpu", compute_type="int8")
for f in sys.argv[2:]:
    x,sr=sf.read(f); x=x.mean(1) if x.ndim==2 else x
    y=resample_poly(x,160,441).astype(np.float32)
    segs,_=m.transcribe(y,language="en",beam_size=5,condition_on_previous_text=False)
    print(f.split('/')[-1], '|', ' '.join(s.text.strip() for s in segs))
