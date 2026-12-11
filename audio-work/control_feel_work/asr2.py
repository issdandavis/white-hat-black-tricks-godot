import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("small.en",device="cpu",compute_type="int8")
for p in sys.argv[1:]:
    out=subprocess.run(["ffmpeg","-v","error","-i",p,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(out,dtype=np.float32).copy()
    x=x/(np.abs(x).max()+1e-9)*0.7
    segs,_=m.transcribe(x,language="en",word_timestamps=True)
    r=[]
    for s in segs:
        r.append(f"[{s.start:.1f}-{s.end:.1f}] '{s.text.strip()}' nsp={s.no_speech_prob:.2f} lp={s.avg_logprob:.2f}")
    print(p.split('/')[-1]," ".join(r), flush=True)
