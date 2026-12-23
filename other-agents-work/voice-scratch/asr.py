from faster_whisper import WhisperModel
import glob, soundfile as sf, numpy as np
from scipy.signal import resample_poly
m=WhisperModel("tiny.en",compute_type="int8")
for f in sorted(glob.glob('/workspace/college-hacker-game/audio-work/ambience/amb_crowd*.ogg')):
    x,sr=sf.read(f);x=resample_poly(x.mean(1),160,441).astype(np.float32);x=x/np.abs(x).max()*0.8
    segs=list(m.transcribe(x,language="en",beam_size=1,condition_on_previous_text=False)[0])
    print(f.split('/')[-1],len(segs),"segments",[s.text.strip() for s in segs])
