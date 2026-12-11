import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small.en",device="cpu",compute_type="int8")
for p in sys.argv[1:]:
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(out,dtype=np.float32).copy()
    x=x/(np.abs(x).max()+1e-9)*0.7
    segs,_=m.transcribe(x,language="en")
    print(p.split('/')[-1],"|"," ".join(s.text for s in segs).strip()[:150], flush=True)
